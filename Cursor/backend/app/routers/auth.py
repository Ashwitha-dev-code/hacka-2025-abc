"""
Authentication Endpoints
OTP-based email authentication and JWT management
"""

from fastapi import APIRouter, Depends, Response, Cookie, HTTPException, status
from typing import Optional
import logging

from app.models.otp import OTPRequest, OTPVerifyRequest, OTPResponse, OTPVerifyResponse
from app.models.password import (
    PasswordSetRequest, PasswordSetResponse,
    PasswordLoginRequest, PasswordLoginResponse
)
from app.agents import get_authentication_agent, get_vendor_intake_agent
from app.core.security import verify_token
from app.core.exceptions import (
    AuthenticationError,
    RateLimitExceeded,
    OTPExpiredError,
    OTPInvalidError,
    TokenExpiredError
)

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/send-otp",
    response_model=OTPResponse,
    summary="Send OTP to email",
    description="Generate and send 6-digit OTP for email verification. Rate limited to 5 requests per hour per email."
)
async def send_otp(request: OTPRequest):
    """
    Send OTP to email (vendor onboarding or procurement login)
    
    Workflow:
    1. Verify onboarding token (if provided) - gracefully handle invalid/expired tokens
    2. Check rate limits
    3. Generate OTP
    4. Send via email
    
    Note: If onboarding_token is provided but invalid/expired, we still allow OTP
    sending for procurement users (without vendor_id). This allows procurement
    portal login to work even if a token is accidentally present in the URL.
    """
    try:
        from app.core.config import is_admin_email
        
        # Check admin whitelist FIRST - admins never use vendor tokens
        is_admin = is_admin_email(request.email)
        
        # Verify onboarding token if provided (only for non-admin users)
        vendor_id = None
        
        if request.onboarding_token and not is_admin:
            try:
                intake_agent = get_vendor_intake_agent()
                token_result = await intake_agent.verify_onboarding_token(request.onboarding_token)
                
                if token_result.get("valid"):
                    token_valid = True
                    vendor_id = token_result.get("vendor_id")
                    
                    # Ensure email matches vendor email
                    if token_result.get("vendor_email") != request.email:
                        logger.warning(
                            f"Email mismatch for token: expected {token_result.get('vendor_email')}, "
                            f"got {request.email}. Continuing without vendor_id for procurement login."
                        )
                        vendor_id = None  # Don't associate with vendor if email doesn't match
                else:
                    logger.warning(
                        f"Onboarding token is invalid/expired for email {request.email}. "
                        f"Continuing without vendor_id for procurement login."
                    )
            except Exception as token_error:
                # Token verification failed - log warning but continue for procurement users
                logger.warning(
                    f"Failed to verify onboarding token for {request.email}: {str(token_error)}. "
                    f"Continuing without vendor_id for procurement login."
                )
        elif request.onboarding_token and is_admin:
            # Admin user with token - ignore token, they should use dashboard
            logger.info(f"Admin user {request.email} attempted to use vendor token - ignoring token")
            vendor_id = None
        
        # Generate and send OTP (works for both vendor onboarding and procurement login)
        auth_agent = get_authentication_agent()
        result = await auth_agent.generate_and_send_otp(
            email=request.email,
            vendor_id=vendor_id
        )
        
        return OTPResponse(**result)
        
    except RateLimitExceeded:
        raise
    except Exception as e:
        logger.error(f"Send OTP failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to send OTP: {str(e)}"
        )


@router.post(
    "/verify-otp",
    response_model=OTPVerifyResponse,
    summary="Verify OTP and get JWT tokens",
    description="Verify 6-digit OTP and receive JWT access and refresh tokens"
)
async def verify_otp(request: OTPVerifyRequest, response: Response):
    """
    Verify OTP and issue JWT tokens
    
    Workflow:
    1. Verify onboarding token (if provided)
    2. Validate OTP
    3. Generate JWT tokens
    4. Set secure HttpOnly cookies
    """
    try:
        from app.core.config import is_admin_email
        
        # Check admin whitelist FIRST - admins never use vendor tokens
        is_admin = is_admin_email(request.email)
        
        # Verify onboarding token if provided (only for non-admin users)
        vendor_id = None
        if request.onboarding_token and not is_admin:
            intake_agent = get_vendor_intake_agent()
            token_result = await intake_agent.verify_onboarding_token(request.onboarding_token)
            
            if not token_result.get("valid"):
                raise TokenExpiredError()
            
            vendor_id = token_result.get("vendor_id")
        elif request.onboarding_token and is_admin:
            # Admin user with token - ignore token, they should use dashboard
            logger.info(f"Admin user {request.email} attempted to use vendor token - ignoring token")
            vendor_id = None
        
        # Verify OTP and generate tokens
        auth_agent = get_authentication_agent()
        result = await auth_agent.verify_otp_and_generate_tokens(
            email=request.email,
            otp_plain=request.otp,
            vendor_id=vendor_id
        )
        
        # Set JWT tokens in HttpOnly cookies
        # In development, secure=False for localhost (HTTP)
        # In production, secure=True for HTTPS with cross-site support
        is_production = settings.ENVIRONMENT == "production"
        
        # For cross-origin scenarios (frontend on Vercel, backend on Render),
        # we need samesite="none" with secure=True in production
        response.set_cookie(
            key="access_token",
            value=result["access_token"],
            httponly=True,
            secure=is_production,  # HTTPS only in production
            samesite="none" if is_production else "lax",  # None for cross-origin in production
            max_age=result["expires_in"],
            path="/"  # Ensure cookie is accessible across entire site
        )
        
        response.set_cookie(
            key="refresh_token",
            value=result["refresh_token"],
            httponly=True,
            secure=is_production,
            samesite="none" if is_production else "lax",  # None for cross-origin in production
            max_age=7 * 24 * 3600,  # 7 days
            path="/"  # Ensure cookie is accessible across entire site
        )
        
        # Send thank-you email with invitation link for vendors
        if result.get("user_type") == "vendor" and result.get("vendor_id"):
            try:
                from app.services.email_service import get_email_service
                from app.services.cosmos_service import get_cosmos_service
                
                # Get vendor info to retrieve name and onboarding token
                cosmos = await get_cosmos_service()
                vendor_info = await cosmos.read_item(
                    container_name=settings.COSMOS_CONTAINER_Vendordetails,
                    item_id=result["vendor_id"]
                )
                
                vendor_name = vendor_info.get("vendor_name", "Vendor")
                onboarding_token = vendor_info.get("onboarding_token")
                
                if onboarding_token:
                    onboarding_link = f"{settings.FRONTEND_URL}/vendor/onboard/{onboarding_token}"
                    
                    email_service = await get_email_service()
                    await email_service.send_vendor_thank_you_email(
                        vendor_email=request.email,
                        vendor_name=vendor_name,
                        onboarding_link=onboarding_link
                    )
                    
                    logger.info(f"Thank-you email sent to vendor {request.email} with onboarding link")
            except Exception as email_error:
                # Log error but don't fail authentication
                logger.error(f"Failed to send vendor thank-you email: {str(email_error)}")
        
        return OTPVerifyResponse(**result)
        
    except (OTPExpiredError, OTPInvalidError, TokenExpiredError, AuthenticationError):
        raise
    except Exception as e:
        logger.error(f"OTP verification failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Authentication failed: {str(e)}"
        )


@router.post("/refresh-token", summary="Refresh JWT access token")
async def refresh_access_token(
    response: Response,
    refresh_token: Optional[str] = Cookie(None)
):
    """
    Refresh JWT access token using refresh token
    """
    if not refresh_token:
        raise AuthenticationError("Refresh token not found")
    
    # Verify refresh token
    payload = verify_token(refresh_token, token_type="refresh")
    
    if not payload:
        raise AuthenticationError("Invalid or expired refresh token")
    
    # Generate new access token
    from app.core.security import create_access_token
    new_access_token = create_access_token({"sub": payload["sub"], "email": payload["email"]})
    
    # Set new access token cookie
    # In development, secure=False for localhost (HTTP)
    is_production = settings.ENVIRONMENT == "production"
    
    response.set_cookie(
        key="access_token",
        value=new_access_token,
        httponly=True,
        secure=is_production,
        samesite="lax" if not is_production else "strict",
        max_age=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )
    
    return {
        "success": True,
        "message": "Access token refreshed"
    }


@router.post("/logout", summary="Logout and clear tokens")
async def logout(response: Response):
    """
    Logout user by clearing JWT cookies
    """
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    
    return {
        "success": True,
        "message": "Logged out successfully"
    }


@router.post(
    "/set-password",
    response_model=PasswordSetResponse,
    summary="Set password during onboarding",
    description="Set a password for vendor account during onboarding. Requires valid onboarding token."
)
async def set_password(request: PasswordSetRequest):
    """
    Set password for vendor during onboarding
    
    Workflow:
    1. Verify onboarding token
    2. Hash password
    3. Store password hash in vendor document
    """
    try:
        auth_agent = get_authentication_agent()
        result = await auth_agent.set_password(
            email=request.email,
            password=request.password,
            onboarding_token=request.onboarding_token
        )
        
        return PasswordSetResponse(**result)
        
    except (TokenExpiredError, AuthenticationError):
        raise
    except Exception as e:
        logger.error(f"Set password failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to set password: {str(e)}"
        )


@router.post(
    "/login-password",
    response_model=PasswordLoginResponse,
    summary="Login with password",
    description="Authenticate using email and password. Alternative to OTP authentication."
)
async def login_with_password(request: PasswordLoginRequest, response: Response):
    """
    Login with password and get JWT tokens
    
    Workflow:
    1. Verify onboarding token (if provided)
    2. Verify password
    3. Generate JWT tokens
    4. Set secure HttpOnly cookies
    """
    try:
        from app.core.config import is_admin_email
        
        # Check admin whitelist FIRST - admins never use vendor tokens
        is_admin = is_admin_email(request.email)
        
        # Verify onboarding token if provided (only for non-admin users)
        vendor_id = None
        if request.onboarding_token and not is_admin:
            intake_agent = get_vendor_intake_agent()
            token_result = await intake_agent.verify_onboarding_token(request.onboarding_token)
            
            if not token_result.get("valid"):
                raise TokenExpiredError()
            
            vendor_id = token_result.get("vendor_id")
            
            # Ensure email matches vendor email
            if token_result.get("vendor_email") != request.email:
                raise AuthenticationError("Email does not match onboarding invitation")
        elif request.onboarding_token and is_admin:
            # Admin user with token - ignore token, they should use dashboard
            logger.info(f"Admin user {request.email} attempted to use vendor token - ignoring token")
            vendor_id = None
        
        # Verify password and generate tokens
        auth_agent = get_authentication_agent()
        result = await auth_agent.verify_password_and_generate_tokens(
            email=request.email,
            password=request.password,
            vendor_id=vendor_id
        )
        
        # Set JWT tokens in HttpOnly cookies
        # In development, secure=False for localhost (HTTP)
        # In production, secure=True for HTTPS with cross-site support
        is_production = settings.ENVIRONMENT == "production"
        
        # For cross-origin scenarios (frontend on Vercel, backend on Render),
        # we need samesite="none" with secure=True in production
        response.set_cookie(
            key="access_token",
            value=result["access_token"],
            httponly=True,
            secure=is_production,
            samesite="none" if is_production else "lax",  # None for cross-origin in production
            max_age=result["expires_in"],
            path="/"  # Ensure cookie is accessible across entire site
        )
        
        response.set_cookie(
            key="refresh_token",
            value=result["refresh_token"],
            httponly=True,
            secure=is_production,
            samesite="none" if is_production else "lax",  # None for cross-origin in production
            max_age=7 * 24 * 3600,  # 7 days
            path="/"  # Ensure cookie is accessible across entire site
        )
        
        return PasswordLoginResponse(**result)
        
    except (TokenExpiredError, AuthenticationError):
        raise
    except Exception as e:
        logger.error(f"Password login failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Authentication failed: {str(e)}"
        )


from app.core.config import settings


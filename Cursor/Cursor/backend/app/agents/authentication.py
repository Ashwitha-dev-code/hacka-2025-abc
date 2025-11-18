"""
Authentication Agent
OTP generation, verification, JWT management
"""

from agno.agent import Agent
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import logging

from app.core.config import settings
from app.core.security import (
    generate_otp, hash_otp, verify_otp, 
    create_access_token, create_refresh_token,
    hash_password, verify_password
)
from app.core.exceptions import (
    RateLimitExceeded,
    OTPExpiredError,
    OTPInvalidError,
    AuthenticationError,
    TokenExpiredError
)

logger = logging.getLogger(__name__)


class AuthenticationAgent(Agent):
    """
    Authentication Agent
    Manages OTP lifecycle and JWT token generation
    """
    
    def __init__(
        self,
        db=None,
        enable_user_memories=False,
        tool_call_limit=None
    ):
        super().__init__(
            name="AuthenticationAgent",
            role="Security & Authentication Manager",
            description="Manages authentication, OTP, and JWT tokens",
            instructions=[
                "You are responsible for secure authentication and access control.",
                "Generate time-limited OTP codes (6 digits, 10-minute expiry) for email verification.",
                "Implement rate limiting to prevent brute force attacks (max 5 attempts per email per hour).",
                "Create secure JWT tokens with appropriate expiration times (8 hours default).",
                "Validate onboarding tokens and ensure they haven't expired.",
                "Track authentication attempts and flag suspicious activity patterns.",
                "Never log or expose sensitive authentication credentials.",
                "Remember vendor authentication preferences and trusted devices using user memories."
            ],
            expected_output="JSON object with authentication status, token/OTP details, and security metadata",
            db=db,
            enable_user_memories=enable_user_memories,
            tool_call_limit=tool_call_limit,
            add_name_to_context=True,
            add_datetime_to_context=True,
            markdown=False
        )
    
    async def generate_and_send_otp(
        self,
        email: str,
        vendor_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate OTP, hash it, store in Cosmos, and send via email
        
        Args:
            email: Email address
            vendor_id: Optional vendor ID
        
        Returns:
            Success status
        """
        try:
            from app.services.cosmos_service import get_cosmos_service
            from app.services.email_service import get_email_service
            
            cosmos = await get_cosmos_service()
            
            # Step 1: Check rate limiting
            await self._check_rate_limit(email, cosmos)
            
            # Step 2: Generate OTP
            otp_plain = generate_otp(settings.OTP_LENGTH)
            otp_hashed = hash_otp(otp_plain)
            
            logger.info(f"OTP generated for: {email}")
            
            # Step 3: Store in Cosmos with TTL
            await cosmos.create_otp_with_ttl(
                email=email,
                otp_hash=otp_hashed,
                ttl_minutes=settings.OTP_EXPIRY_MINUTES,
                vendor_id=vendor_id
            )
            
            # Step 4: Send OTP via email
            email_service = await get_email_service()
            await email_service.send_otp_email(email=email, otp=otp_plain)
            
            logger.info(f"OTP sent successfully to: {email}")
            
            return {
                "success": True,
                "message": "OTP sent successfully to your email",
                "email": email,
                "expires_in_seconds": settings.OTP_EXPIRY_MINUTES * 60
            }
            
        except RateLimitExceeded:
            raise
        except Exception as e:
            logger.error(f"OTP generation failed: {str(e)}")
            raise AuthenticationError(f"Failed to send OTP: {str(e)}")
    
    async def verify_otp_and_generate_tokens(
        self,
        email: str,
        otp_plain: str,
        vendor_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Verify OTP and generate JWT tokens
        
        Args:
            email: Email address
            otp_plain: Plain text OTP from user
            vendor_id: Optional vendor ID
        
        Returns:
            JWT tokens and user info
        """
        try:
            from app.services.cosmos_service import get_cosmos_service
            cosmos = await get_cosmos_service()
            
            # Step 1: Retrieve OTP from Cosmos
            try:
                otp_doc = await cosmos.read_item(
                    container_name=settings.COSMOS_CONTAINER_OTPs,
                    item_id=email
                )
            except:
                raise OTPInvalidError()
            
            # Step 2: Check if already used
            if otp_doc.get("used", False):
                raise OTPInvalidError()
            
            # Step 3: Check expiry
            expires_at = datetime.fromisoformat(otp_doc["expires_at"].replace("Z", "+00:00"))
            if datetime.utcnow() > expires_at.replace(tzinfo=None):
                raise OTPExpiredError()
            
            # Step 4: Check max attempts
            attempts = otp_doc.get("attempts", 0)
            if attempts >= otp_doc.get("max_attempts", 3):
                raise AuthenticationError("Maximum OTP attempts exceeded")
            
            # Step 5: Verify OTP
            if not verify_otp(otp_plain, otp_doc["otp_hash"]):
                # Increment attempts
                otp_doc["attempts"] = attempts + 1
                await cosmos.upsert_item(
                    container_name=settings.COSMOS_CONTAINER_OTPs,
                    item=otp_doc
                )
                raise OTPInvalidError()
            
            logger.info(f"OTP verified successfully for: {email}")
            
            # Step 6: Mark OTP as used
            otp_doc["used"] = True
            await cosmos.upsert_item(
                container_name=settings.COSMOS_CONTAINER_OTPs,
                item=otp_doc
            )
            
            # Step 7: Determine user type - check admin whitelist FIRST
            from app.core.config import is_admin_email
            
            # Check admin whitelist FIRST before vendor lookup
            is_admin = is_admin_email(email)
            
            vendor_info = None
            if is_admin:
                # Admin users never have vendor_id
                vendor_id = None
                user_type = "procurement"
            else:
                # Check vendor records only if not admin
                if not vendor_id:
                    # Look up vendor by email
                    query = """
                    SELECT * FROM c
                    WHERE c.vendor_email = @email
                    ORDER BY c.created_at DESC
                    """
                    params = [{"name": "@email", "value": email}]
                    results = await cosmos.query_items(
                        container_name=settings.COSMOS_CONTAINER_Vendordetails,
                        query=query,
                        parameters=params
                    )
                    if results:
                        vendor_id = results[0]["id"]
                        vendor_info = results[0]
                else:
                    vendor_info = await cosmos.read_item(
                        container_name=settings.COSMOS_CONTAINER_Vendordetails,
                        item_id=vendor_id
                    )
                
                # Determine user type based on vendor_id presence
                user_type = "vendor" if vendor_id else "procurement"
            
            # Step 8: Generate JWT tokens
            
            token_data = {
                "sub": email,
                "email": email,
                "vendor_id": vendor_id,
                "user_type": user_type
            }
            
            access_token = create_access_token(token_data)
            refresh_token = create_refresh_token(token_data)
            
            return {
                "success": True,
                "message": "Authentication successful",
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "bearer",
                "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
                "vendor_id": vendor_id,
                "vendor_email": email,
                "vendor_status": vendor_info["status"] if vendor_info else None,
                "user_type": user_type
            }
            
        except (OTPExpiredError, OTPInvalidError, AuthenticationError):
            raise
        except Exception as e:
            logger.error(f"OTP verification failed: {str(e)}")
            raise AuthenticationError(f"Authentication failed: {str(e)}")
    
    async def _check_rate_limit(
        self,
        email: str,
        cosmos
    ) -> None:
        """
        Check if email has exceeded rate limit for OTP requests
        
        Args:
            email: Email address
            cosmos: Cosmos service instance
        
        Raises:
            RateLimitExceeded: If rate limit exceeded
        """
        # Query OTP attempts in last hour
        time_window = datetime.utcnow() - timedelta(hours=settings.OTP_RATE_LIMIT_WINDOW_HOURS)
        
        query = """
        SELECT VALUE COUNT(1)
        FROM c
        WHERE c.email = @email
        AND c.created_at >= @time_window
        """
        
        params = [
            {"name": "@email", "value": email},
            {"name": "@time_window", "value": time_window.isoformat()}
        ]
        
        try:
            results = await cosmos.query_items(
                container_name=settings.COSMOS_CONTAINER_OTPs,
                query=query,
                parameters=params
            )
            
            count = results[0] if results else 0
            
            if count >= settings.OTP_RATE_LIMIT_PER_EMAIL:
                logger.warning(f"Rate limit exceeded for email: {email}")
                raise RateLimitExceeded(
                    f"Too many OTP requests. Please try again in {settings.OTP_RATE_LIMIT_WINDOW_HOURS} hour(s)."
                )
        
        except RateLimitExceeded:
            raise
        except Exception as e:
            logger.warning(f"Rate limit check failed: {str(e)}")
            # Don't block on rate limit check failure
    
    async def set_password(
        self,
        email: str,
        password: str,
        onboarding_token: str
    ) -> Dict[str, Any]:
        """
        Set password for vendor during onboarding
        
        Args:
            email: Email address
            password: Plain text password
            onboarding_token: Onboarding token from invitation
        
        Returns:
            Success status
        """
        try:
            from app.services.cosmos_service import get_cosmos_service
            from app.agents import get_vendor_intake_agent
            
            cosmos = await get_cosmos_service()
            
            # Step 1: Verify onboarding token
            intake_agent = get_vendor_intake_agent()
            token_result = await intake_agent.verify_onboarding_token(onboarding_token)
            
            if not token_result.get("valid"):
                raise TokenExpiredError()
            
            vendor_id = token_result.get("vendor_id")
            
            # Ensure email matches vendor email
            if token_result.get("vendor_email") != email:
                raise AuthenticationError("Email does not match onboarding invitation")
            
            # Step 2: Hash password
            password_hash = hash_password(password)
            
            # Step 3: Update vendor document with password hash
            vendor_doc = await cosmos.read_item(
                container_name=settings.COSMOS_CONTAINER_Vendordetails,
                item_id=vendor_id
            )
            
            vendor_doc["password_hash"] = password_hash
            vendor_doc["password_set_at"] = datetime.utcnow().isoformat()
            vendor_doc["updated_at"] = datetime.utcnow().isoformat()
            
            await cosmos.upsert_item(
                container_name=settings.COSMOS_CONTAINER_Vendordetails,
                item=vendor_doc
            )
            
            logger.info(f"Password set successfully for vendor: {vendor_id}")
            
            return {
                "success": True,
                "message": "Password set successfully",
                "email": email
            }
            
        except (TokenExpiredError, AuthenticationError):
            raise
        except Exception as e:
            logger.error(f"Password set failed: {str(e)}")
            raise AuthenticationError(f"Failed to set password: {str(e)}")
    
    async def verify_password_and_generate_tokens(
        self,
        email: str,
        password: str,
        vendor_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Verify password and generate JWT tokens
        
        Args:
            email: Email address
            password: Plain text password
            vendor_id: Optional vendor ID
        
        Returns:
            JWT tokens and vendor info
        """
        try:
            from app.services.cosmos_service import get_cosmos_service
            from app.core.config import is_admin_email
            
            cosmos = await get_cosmos_service()
            
            # Step 1: Check admin whitelist FIRST
            is_admin = is_admin_email(email)
            
            vendor_doc = None
            if is_admin:
                # Admin users - password login not yet supported for admins
                # Admins should use OTP authentication
                raise AuthenticationError("Password login not available for admin users. Please use OTP authentication.")
            else:
                # Step 2: Find vendor by email or vendor_id
                if vendor_id:
                    vendor_doc = await cosmos.read_item(
                        container_name=settings.COSMOS_CONTAINER_Vendordetails,
                        item_id=vendor_id
                    )
                else:
                    # Query by email
                    query = """
                    SELECT * FROM c
                    WHERE c.vendor_email = @email
                    ORDER BY c.created_at DESC
                    """
                    params = [{"name": "@email", "value": email}]
                    results = await cosmos.query_items(
                        container_name=settings.COSMOS_CONTAINER_Vendordetails,
                        query=query,
                        parameters=params
                    )
                    
                    if not results:
                        raise AuthenticationError("Invalid email or password")
                    
                    vendor_doc = results[0]
                    vendor_id = vendor_doc["id"]
                
                # Step 3: Check if password is set
                if "password_hash" not in vendor_doc or not vendor_doc.get("password_hash"):
                    raise AuthenticationError("Password not set. Please use OTP authentication or set a password first.")
                
                # Step 4: Verify password
                stored_hash = vendor_doc["password_hash"]
                if not verify_password(password, stored_hash):
                    logger.warning(f"Invalid password attempt for: {email}")
                    raise AuthenticationError("Invalid email or password")
                
                logger.info(f"Password verified successfully for: {email}")
            
            # Step 5: Generate JWT tokens
            # Determine user type - admin already handled above
            user_type = "vendor" if vendor_id else "procurement"
            
            token_data = {
                "sub": email,
                "email": email,
                "vendor_id": vendor_id,
                "user_type": user_type
            }
            
            access_token = create_access_token(token_data)
            refresh_token = create_refresh_token(token_data)
            
            return {
                "success": True,
                "message": "Authentication successful",
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "bearer",
                "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
                "vendor_id": vendor_id,
                "vendor_email": email,
                "vendor_status": vendor_doc.get("status"),
                "user_type": user_type
            }
            
        except AuthenticationError:
            raise
        except Exception as e:
            logger.error(f"Password verification failed: {str(e)}")
            raise AuthenticationError(f"Authentication failed: {str(e)}")


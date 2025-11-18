"""
Custom Exceptions
Application-specific error types
"""

from fastapi import HTTPException, status


class VendorOnboardingException(HTTPException):
    """Base exception for vendor onboarding errors"""
    pass


class AuthenticationError(VendorOnboardingException):
    """Authentication failed"""
    def __init__(self, detail: str = "Authentication failed"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"}
        )


class RateLimitExceeded(VendorOnboardingException):
    """Rate limit exceeded"""
    def __init__(self, detail: str = "Rate limit exceeded"):
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=detail
        )


class DocumentParsingError(VendorOnboardingException):
    """Document parsing failed"""
    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Document parsing failed: {detail}"
        )


class ValidationError(VendorOnboardingException):
    """Data validation failed"""
    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail
        )


class ResourceNotFoundError(VendorOnboardingException):
    """Resource not found"""
    def __init__(self, resource: str):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{resource} not found"
        )


class LLMGuardrailViolation(VendorOnboardingException):
    """LLM output failed safety checks"""
    def __init__(self, detail: str = "LLM output violates guardrails"):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail
        )


class OTPExpiredError(VendorOnboardingException):
    """OTP has expired"""
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP has expired. Please request a new one."
        )


class OTPInvalidError(VendorOnboardingException):
    """OTP is invalid"""
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid OTP. Please check and try again."
        )


class TokenExpiredError(VendorOnboardingException):
    """Onboarding token expired"""
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Onboarding link has expired. Please contact procurement team."
        )


class UnauthorizedError(VendorOnboardingException):
    """Unauthorized access"""
    def __init__(self, detail: str = "Unauthorized access"):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail
        )


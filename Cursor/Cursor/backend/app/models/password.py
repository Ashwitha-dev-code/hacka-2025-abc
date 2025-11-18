"""
Password Authentication Models
Password-based authentication as alternative to OTP
"""

from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional
import re


class PasswordSetRequest(BaseModel):
    """
    Request to set password during onboarding
    """
    email: EmailStr = Field(..., description="Email address")
    password: str = Field(
        ...,
        min_length=8,
        max_length=72,
        description="Password (8-72 characters)"
    )
    onboarding_token: str = Field(..., description="Onboarding token from invitation email")
    
    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v):
        """Validate password strength"""
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")
        
        if len(v) > 72:
            raise ValueError("Password cannot exceed 72 characters")
        
        # Check for at least one letter and one number
        has_letter = bool(re.search(r'[a-zA-Z]', v))
        has_number = bool(re.search(r'\d', v))
        
        if not (has_letter and has_number):
            raise ValueError("Password must contain at least one letter and one number")
        
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "vendor@example.com",
                "password": "SecurePass123",
                "onboarding_token": "abc123def456"
            }
        }


class PasswordLoginRequest(BaseModel):
    """
    Request to login with password
    """
    email: EmailStr = Field(..., description="Email address")
    password: str = Field(..., description="Password")
    onboarding_token: Optional[str] = Field(
        None,
        description="Onboarding token (for vendor onboarding flow)"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "vendor@example.com",
                "password": "SecurePass123",
                "onboarding_token": "abc123def456"
            }
        }


class PasswordSetResponse(BaseModel):
    """
    Response after setting password
    """
    success: bool
    message: str
    email: EmailStr
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Password set successfully",
                "email": "vendor@example.com"
            }
        }


class PasswordLoginResponse(BaseModel):
    """
    Response after password login (same as OTPVerifyResponse)
    """
    success: bool
    message: str
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = Field(..., description="Token expiry in seconds")
    
    # Vendor info
    vendor_id: Optional[str] = None
    vendor_email: str
    vendor_status: Optional[str] = None
    user_type: str = Field(..., description="User type: 'vendor' or 'procurement'")


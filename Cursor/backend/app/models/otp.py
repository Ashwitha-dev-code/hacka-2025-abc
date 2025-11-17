"""
OTP (One-Time Password) Models
Email-based authentication
"""

from pydantic import BaseModel, EmailStr, Field, field_validator
from datetime import datetime
from typing import Optional


class OTP(BaseModel):
    """
    OTP entity stored in Cosmos DB
    """
    id: str = Field(..., description="OTP ID (email as ID)")
    email: EmailStr = Field(..., description="Email address")
    otp_hash: str = Field(..., description="Hashed OTP value")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: datetime = Field(..., description="OTP expiry timestamp")
    attempts: int = Field(default=0, description="Number of verification attempts")
    max_attempts: int = Field(default=3, description="Maximum allowed attempts")
    used: bool = Field(default=False, description="Whether OTP has been used")
    vendor_id: Optional[str] = Field(None, description="Associated vendor ID")
    
    # TTL for automatic deletion from Cosmos DB
    ttl: int = Field(default=300, description="Time to live in seconds (5 minutes)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "vendor@example.com",
                "email": "vendor@example.com",
                "otp_hash": "$2b$12$...",
                "created_at": "2025-11-15T10:30:00Z",
                "expires_at": "2025-11-15T10:35:00Z",
                "attempts": 0,
                "used": False
            }
        }


class OTPRequest(BaseModel):
    """
    Request to send OTP
    """
    email: EmailStr = Field(..., description="Email address to send OTP to")
    onboarding_token: Optional[str] = Field(
        None,
        description="Onboarding token from invitation email (for vendor login)"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "vendor@example.com",
                "onboarding_token": "abc123def456"
            }
        }


class OTPVerifyRequest(BaseModel):
    """
    Request to verify OTP
    """
    email: EmailStr = Field(..., description="Email address")
    otp: str = Field(
        ...,
        min_length=6,
        max_length=6,
        description="6-digit OTP code"
    )
    onboarding_token: Optional[str] = Field(
        None,
        description="Onboarding token (for vendor)"
    )
    
    @field_validator("otp")
    @classmethod
    def validate_otp_digits(cls, v):
        """Ensure OTP is 6 digits"""
        if not v.isdigit():
            raise ValueError("OTP must contain only digits")
        
        if len(v) != 6:
            raise ValueError("OTP must be exactly 6 digits")
        
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "vendor@example.com",
                "otp": "123456",
                "onboarding_token": "abc123def456"
            }
        }


class OTPResponse(BaseModel):
    """
    Response after OTP operation
    """
    success: bool
    message: str
    email: EmailStr
    expires_in_seconds: Optional[int] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "OTP sent successfully to your email",
                "email": "vendor@example.com",
                "expires_in_seconds": 300
            }
        }


class OTPVerifyResponse(BaseModel):
    """
    Response after successful OTP verification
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


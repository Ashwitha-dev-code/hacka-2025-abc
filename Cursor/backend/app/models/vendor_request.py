"""
Vendor Request Models
Initial vendor onboarding request from procurement team
From Requirements.md - Vendor Details Request Form
"""

from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional
import re


class VendorRequest(BaseModel):
    """
    Vendor Details Request Form
    Submitted by procurement team to initiate vendor onboarding
    """
    vendor_name: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Registered company or supplier name",
        json_schema_extra={"example": "ABC Technologies Pvt. Ltd."}
    )
    
    vendor_email: EmailStr = Field(
        ...,
        description="Email ID to send the onboarding link",
        json_schema_extra={"example": "vendor@abc.com"}
    )
    
    contact_person: Optional[str] = Field(
        None,
        max_length=100,
        description="Primary contact at the vendor",
        json_schema_extra={"example": "John Doe"}
    )
    
    contact_number: Optional[str] = Field(
        None,
        description="Phone number of the contact person",
        json_schema_extra={"example": "+91 9876543210"}
    )
    
    vendor_category: Optional[str] = Field(
        None,
        description="Category/type of vendor (e.g., IT, logistics, office supplies)",
        json_schema_extra={"example": "IT Supplier"}
    )
    
    remarks: Optional[str] = Field(
        None,
        max_length=500,
        description="Additional notes from procurement",
        json_schema_extra={"example": "Urgent onboarding required"}
    )
    
    @field_validator("contact_number")
    @classmethod
    def validate_phone_number(cls, v):
        """Validate phone number format"""
        if v is None:
            return v
        
        # Remove spaces, hyphens, parentheses
        cleaned = re.sub(r'[\s\-\(\)]', '', v)
        
        # Check if it contains only digits and optional + prefix
        if not re.match(r'^\+?\d{10,15}$', cleaned):
            raise ValueError("Invalid phone number format. Must be 10-15 digits.")
        
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "vendor_name": "ABC Technologies Pvt. Ltd.",
                "vendor_email": "vendor@abc.com",
                "contact_person": "John Doe",
                "contact_number": "+91 9876543210",
                "vendor_category": "IT Supplier",
                "remarks": "Urgent onboarding required"
            }
        }


class VendorRequestResponse(BaseModel):
    """
    Response after creating vendor request
    """
    vendor_id: str = Field(..., description="Unique vendor ID")
    status: str = Field(..., description="Current vendor status")
    message: str = Field(..., description="Success message")
    onboarding_link_sent: bool = Field(..., description="Whether invitation email was sent")
    onboarding_link: Optional[str] = Field(None, description="Onboarding link (included if email failed)")
    email_message_id: Optional[str] = Field(None, description="Email message ID if sent successfully")
    email_error: Optional[str] = Field(None, description="Email error message if sending failed")
    
    class Config:
        json_schema_extra = {
            "example": {
                "vendor_id": "vendor-123e4567-e89b-12d3-a456-426614174000",
                "status": "invitation_sent",
                "message": "Vendor request created and invitation email sent successfully",
                "onboarding_link_sent": True,
                "onboarding_link": None,
                "email_message_id": "msg-123",
                "email_error": None
            }
        }


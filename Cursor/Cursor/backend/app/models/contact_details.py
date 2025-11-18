"""
Contact Details Model
From Requirements.md - Contact Details Form
"""

from pydantic import BaseModel, EmailStr, Field, HttpUrl, field_validator
from typing import Optional, Dict, Any
import re


class ContactDetails(BaseModel):
    """
    Contact Details Form
    Section 2 of vendor onboarding
    """
    primary_contact_name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Full name of main person responsible for vendor relationship",
        json_schema_extra={"example": "John Smith"}
    )
    
    job_title: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Role/position of primary contact within organization",
        json_schema_extra={"example": "Chief Operating Officer"}
    )
    
    email_address: EmailStr = Field(
        ...,
        description="Primary business email for official correspondence",
        json_schema_extra={"example": "john.smith@abc.com"}
    )
    
    phone_number: str = Field(
        ...,
        description="Direct business phone number",
        json_schema_extra={"example": "+91 9876543210"}
    )
    
    secondary_contact_name: Optional[str] = Field(
        None,
        max_length=100,
        description="Backup contact person",
        json_schema_extra={"example": "Jane Doe"}
    )
    
    secondary_contact_email: Optional[EmailStr] = Field(
        None,
        description="Email address of alternate contact",
        json_schema_extra={"example": "jane.doe@abc.com"}
    )
    
    website: Optional[HttpUrl] = Field(
        None,
        description="Company website URL",
        json_schema_extra={"example": "https://www.abc.com"}
    )
    
    @field_validator("primary_contact_name", "secondary_contact_name")
    @classmethod
    def validate_name_alphabets(cls, v):
        """Validate name contains only alphabets and spaces"""
        if v is None:
            return v
        
        if not re.match(r'^[a-zA-Z\s\.]+$', v):
            raise ValueError("Name must contain only alphabets, spaces, and periods")
        
        return v.strip()
    
    @field_validator("phone_number")
    @classmethod
    def validate_phone_format(cls, v):
        """Validate phone number format"""
        cleaned = re.sub(r'[\s\-\(\)]', '', v)
        
        if not re.match(r'^\+?\d{10,15}$', cleaned):
            raise ValueError("Invalid phone number. Must be 10-15 digits with optional + prefix")
        
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "primary_contact_name": "John Smith",
                "job_title": "Chief Operating Officer",
                "email_address": "john.smith@abc.com",
                "phone_number": "+91 9876543210",
                "secondary_contact_name": "Jane Doe",
                "secondary_contact_email": "jane.doe@abc.com",
                "website": "https://www.abc.com"
            }
        }


class ContactDetailsResponse(BaseModel):
    """
    Response after submitting contact details
    """
    vendor_id: str
    section: str = "contact_details"
    status: str
    message: str
    
    # Validation results
    validation_completed: bool
    confidence_score: Optional[float] = None
    matching_fields: list[str] = Field(default_factory=list)
    mismatches: list[Dict[str, Any]] = Field(default_factory=list)
    
    # Document info
    document_uploaded: bool
    document_url: Optional[str] = None

"""
Vendor Model
Main vendor entity with all onboarding data
"""

from enum import Enum
from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class VendorStatus(str, Enum):
    """
    Vendor onboarding status lifecycle
    From Requirements.md - Vendor Dashboard Key Functionalities
    """
    REQUESTED = "requested"  # Email sent, vendor hasn't opened the link
    INVITATION_SENT = "invitation_sent"  # Email sent
    WAITING_FOR_VENDOR_RESPONSE = "waiting_for_vendor_response"  # Opened link, not submitted
    WAITING_FOR_MISSING_DATA = "waiting_for_missing_data"  # Partial/incorrect info
    WAITING_FOR_VALIDATION = "waiting_for_validation"  # Awaiting procurement review
    VALIDATED = "validated"  # Approved by procurement
    DENIED = "denied"  # Rejected by procurement
    DELETED = "deleted"  # Removed (soft/hard delete)


class Vendor(BaseModel):
    """
    Complete vendor entity
    Combines all form submissions and metadata
    """
    # Identifiers
    id: str = Field(..., description="Unique vendor ID (UUID)")
    onboarding_token: Optional[str] = Field(None, description="Secure onboarding token")
    token_expires_at: Optional[datetime] = Field(None, description="Token expiry timestamp")
    
    # Status and metadata
    status: VendorStatus = Field(default=VendorStatus.REQUESTED)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: Optional[str] = Field(None, description="Procurement user who created request")
    
    # Vendor Details Request Form (from procurement)
    vendor_name: str = Field(..., description="Registered company name")
    vendor_email: str = Field(..., description="Vendor email for invitation")
    contact_person: Optional[str] = Field(None, description="Primary contact at vendor")
    contact_number: Optional[str] = Field(None, description="Contact phone number")
    vendor_category: Optional[str] = Field(None, description="Vendor category/type")
    remarks: Optional[str] = Field(None, description="Additional notes from procurement")
    
    # Form completion tracking
    business_details_completed: bool = Field(default=False)
    contact_details_completed: bool = Field(default=False)
    banking_details_completed: bool = Field(default=False)
    compliance_completed: bool = Field(default=False)
    
    # Form data (populated as vendor completes forms)
    business_details: Optional[Dict[str, Any]] = None
    contact_details: Optional[Dict[str, Any]] = None
    banking_details: Optional[Dict[str, Any]] = None
    compliance_details: Optional[Dict[str, Any]] = None
    
    # Validation results
    validation_results: Optional[Dict[str, Any]] = None
    overall_confidence_score: Optional[float] = None
    
    # Communication tracking
    invitation_sent_at: Optional[datetime] = None
    last_activity_at: Optional[datetime] = None
    follow_ups_count: int = 0
    
    # Procurement actions
    validated_at: Optional[datetime] = None
    validated_by: Optional[str] = None
    denied_at: Optional[datetime] = None
    denied_by: Optional[str] = None
    denial_reason: Optional[str] = None
    deleted_at: Optional[datetime] = None
    is_soft_delete: bool = False
    
    class Config:
        use_enum_values = True
        json_schema_extra = {
            "example": {
                "id": "vendor-123e4567-e89b-12d3-a456-426614174000",
                "vendor_name": "ABC Technologies Pvt. Ltd.",
                "vendor_email": "vendor@abc.com",
                "status": "waiting_for_validation",
                "created_at": "2025-11-15T10:30:00Z"
            }
        }


class VendorResponse(BaseModel):
    """
    API response for vendor data
    """
    id: str
    vendor_name: str
    vendor_email: str
    status: VendorStatus
    created_at: datetime
    updated_at: datetime
    
    # Progress indicators
    business_details_completed: bool
    contact_details_completed: bool
    banking_details_completed: bool
    compliance_completed: bool
    progress_percentage: int = Field(..., description="Overall completion percentage")
    
    # Optional fields
    contact_person: Optional[str] = None
    vendor_category: Optional[str] = None
    overall_confidence_score: Optional[float] = None
    
    class Config:
        use_enum_values = True


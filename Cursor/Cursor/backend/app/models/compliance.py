"""
Compliance & Certifications Model
From Requirements.md - Compliance & Certifications Form
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, Dict, Any
from datetime import date, datetime
import re


class ComplianceDetails(BaseModel):
    """
    Compliance & Certifications Form
    Section 4 of vendor onboarding
    """
    tax_identification_number: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Official tax ID, VAT number, or EIN",
        json_schema_extra={"example": "AAACT1234A"}
    )
    
    business_license_number: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Valid license number proving legal authorization",
        json_schema_extra={"example": "BL-2020-MH-123456"}
    )
    
    license_expiry_date: date = Field(
        ...,
        description="Expiration date of business operating license",
        json_schema_extra={"example": "2026-12-31"}
    )
    
    insurance_provider: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Name of company providing liability or business insurance",
        json_schema_extra={"example": "ICICI Lombard General Insurance"}
    )
    
    insurance_policy_number: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Unique identifier for insurance policy",
        json_schema_extra={"example": "POL-2025-ABC-123456"}
    )
    
    insurance_expiry_date: date = Field(
        ...,
        description="Date when current insurance coverage expires",
        json_schema_extra={"example": "2026-11-30"}
    )
    
    industry_certifications: Optional[str] = Field(
        None,
        max_length=500,
        description="Relevant quality or industry-specific certifications (ISO 9001, SOC 2, etc.)",
        json_schema_extra={"example": "ISO 9001:2015, ISO 27001:2013"}
    )
    
    @field_validator("license_expiry_date", "insurance_expiry_date")
    @classmethod
    def validate_future_date(cls, v):
        """Validate that expiry dates are today or in the future (not expired)"""
        today = datetime.now().date()
        if v < today:
            raise ValueError(f"Date must be today or in the future. Provided date {v} is in the past.")
        
        return v
    
    @field_validator("tax_identification_number")
    @classmethod
    def validate_tax_id_format(cls, v):
        """Validate tax ID has valid format"""
        cleaned = v.strip().upper()
        
        # Allow various formats (PAN, EIN, VAT, etc.)
        if not re.match(r'^[A-Z0-9\-]+$', cleaned):
            raise ValueError("Tax ID must contain only alphanumeric characters and hyphens")
        
        return cleaned
    
    class Config:
        json_schema_extra = {
            "example": {
                "tax_identification_number": "AAACT1234A",
                "business_license_number": "BL-2020-MH-123456",
                "license_expiry_date": "2026-12-31",
                "insurance_provider": "ICICI Lombard General Insurance",
                "insurance_policy_number": "POL-2025-ABC-123456",
                "insurance_expiry_date": "2026-11-30",
                "industry_certifications": "ISO 9001:2015, ISO 27001:2013"
            }
        }


class ComplianceDetailsResponse(BaseModel):
    """
    Response after submitting compliance details
    """
    vendor_id: str
    section: str = "compliance"
    status: str
    message: str
    
    # Validation results
    validation_completed: bool
    confidence_score: Optional[float] = None
    matching_fields: list[str] = Field(default_factory=list)
    mismatches: list[Dict[str, Any]] = Field(default_factory=list)
    
    # Compliance checks
    license_valid: bool = Field(..., description="License expiry date is valid")
    insurance_valid: bool = Field(..., description="Insurance expiry date is valid")
    
    # Document info
    document_uploaded: bool
    document_url: Optional[str] = None
    
    # Overall onboarding completion
    onboarding_complete: bool = Field(..., description="All 4 forms completed")


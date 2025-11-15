"""
Business Details Model
From Requirements.md - Business Details Form
"""

from pydantic import BaseModel, Field, field_validator
import re
from typing import Optional, Literal, Dict, Any
from datetime import datetime
from fastapi import UploadFile


class BusinessDetails(BaseModel):
    """
    Business Details Form
    Section 1 of vendor onboarding
    """
    legal_business_name: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Official registered company name as it appears on legal documents",
        json_schema_extra={"example": "ABC Technologies Private Limited"}
    )
    
    business_registration_number: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Unique company registration or tax identification number",
        json_schema_extra={"example": "U74999MH2020PTC123456"}
    )
    
    business_type: Literal[
        "Sole Proprietorship",
        "LLC",
        "Corporation",
        "Partnership"
    ] = Field(
        ...,
        description="Legal structure of the business entity"
    )
    
    year_established: int = Field(
        ...,
        ge=1800,
        le=datetime.now().year,
        description="Year when company was officially registered",
        json_schema_extra={"example": 2020}
    )
    
    business_address: str = Field(
        ...,
        min_length=10,
        max_length=500,
        description="Complete physical address of primary business location",
        json_schema_extra={
            "example": "123 Tech Park, Electronic City, Bangalore, Karnataka, India - 560100"
        }
    )
    
    number_of_employees: Optional[int] = Field(
        None,
        ge=1,
        description="Total workforce size to assess company capacity",
        json_schema_extra={"example": 150}
    )
    
    industry_sector: str = Field(
        ...,
        description="Primary business sector or industry category",
        json_schema_extra={"example": "Information Technology"}
    )
    
    # File upload will be handled separately in the API endpoint
    # This model is for form data only
    
    @field_validator("legal_business_name")
    @classmethod
    def validate_business_name(cls, v):
        """Validate business name is alphanumeric with spaces"""
        if not re.match(r'^[a-zA-Z0-9\s\.,\-&()]+$', v):
            raise ValueError(
                "Legal business name must contain only alphanumeric characters, spaces, and basic punctuation"
            )
        return v.strip()
    
    @field_validator("business_registration_number")
    @classmethod
    def validate_registration_number(cls, v):
        """Ensure registration number is not empty"""
        if not v or not v.strip():
            raise ValueError("Business registration number cannot be empty")
        return v.strip().upper()
    
    class Config:
        json_schema_extra = {
            "example": {
                "legal_business_name": "ABC Technologies Private Limited",
                "business_registration_number": "U74999MH2020PTC123456",
                "business_type": "Corporation",
                "year_established": 2020,
                "business_address": "123 Tech Park, Electronic City, Bangalore, Karnataka, India - 560100",
                "number_of_employees": 150,
                "industry_sector": "Information Technology"
            }
        }


class BusinessDetailsResponse(BaseModel):
    """
    Response after submitting business details
    """
    vendor_id: str
    section: str = "business_details"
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
    
    class Config:
        json_schema_extra = {
            "example": {
                "vendor_id": "vendor-123",
                "section": "business_details",
                "status": "validation_completed",
                "message": "Business details submitted and validated successfully",
                "validation_completed": True,
                "confidence_score": 0.94,
                "matching_fields": ["legal_business_name", "business_registration_number"],
                "mismatches": [],
                "document_uploaded": True
            }
        }

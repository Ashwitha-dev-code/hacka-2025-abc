"""
Banking & Payment Model
From Requirements.md - Banking & Payment Form
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, Literal, Dict, Any
import re


class BankingDetails(BaseModel):
    """
    Banking & Payment Form
    Section 3 of vendor onboarding
    """
    bank_name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Name of financial institution",
        json_schema_extra={"example": "HDFC Bank"}
    )
    
    account_holder_name: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Legal name on bank account (must match business name)",
        json_schema_extra={"example": "ABC Technologies Private Limited"}
    )
    
    account_number: str = Field(
        ...,
        min_length=8,
        max_length=18,
        description="Unique bank account number",
        json_schema_extra={"example": "12345678901234"}
    )
    
    account_type: Literal["Checking", "Savings", "Business"] = Field(
        ...,
        description="Type of bank account"
    )
    
    routing_swift_code: str = Field(
        ...,
        min_length=8,
        max_length=11,
        description="Bank routing number (domestic) or SWIFT code (international)",
        json_schema_extra={"example": "HDFCINBBXXX"}
    )
    
    iban: Optional[str] = Field(
        None,
        description="International Bank Account Number (if applicable)",
        json_schema_extra={"example": "GB82WEST12345698765432"}
    )
    
    payment_terms: str = Field(
        ...,
        description="Preferred payment schedule",
        json_schema_extra={"example": "Net 30"}
    )
    
    currency: str = Field(
        ...,
        min_length=3,
        max_length=3,
        description="Preferred currency for transactions",
        json_schema_extra={"example": "USD"}
    )
    
    @field_validator("account_number")
    @classmethod
    def validate_account_number(cls, v):
        """Validate account number is numeric and within range - allows spaces/dashes"""
        # Remove spaces and dashes for validation
        cleaned = re.sub(r'[\s\-]', '', v)
        
        if not cleaned.isdigit():
            raise ValueError("Account number must contain only digits (spaces and dashes allowed)")
        
        if len(cleaned) < 8 or len(cleaned) > 18:
            raise ValueError(f"Account number must be 8-18 digits (got {len(cleaned)} digits)")
        
        # Return cleaned version (no spaces/dashes)
        return cleaned
    
    @field_validator("routing_swift_code")
    @classmethod
    def validate_swift_code(cls, v):
        """Validate SWIFT code format - accepts alphanumeric with optional dashes/spaces"""
        # Remove dashes and spaces for validation
        cleaned = re.sub(r'[\s\-]', '', v.upper())
        
        # SWIFT codes are 8 or 11 alphanumeric characters
        if not re.match(r'^[A-Z]{4}[A-Z]{2}[A-Z0-9]{2}([A-Z0-9]{3})?$', cleaned):
            # If not strict SWIFT, check it's alphanumeric and reasonable length
            if not re.match(r'^[A-Z0-9]{6,15}$', cleaned):
                raise ValueError("Invalid routing/SWIFT code format. Must be 6-15 alphanumeric characters (dashes/spaces allowed)")
        
        # Return cleaned version (no dashes/spaces)
        return cleaned
    
    @field_validator("iban")
    @classmethod
    def validate_iban_format(cls, v):
        """Validate IBAN format if provided - more lenient for optional field"""
        if v is None or v.strip() == "":
            return None
        
        # Basic IBAN validation (country code + check digits + account)
        # Remove spaces and dashes
        cleaned = re.sub(r'[\s\-]', '', v.upper())
        
        # More lenient: allow if it looks like an IBAN (starts with 2 letters + 2 digits)
        # or if it's a reasonable length alphanumeric string (might be account number)
        if len(cleaned) < 4:
            raise ValueError("IBAN must be at least 4 characters")
        
        # If it starts with country code pattern, validate strictly
        if re.match(r'^[A-Z]{2}\d{2}', cleaned):
            if not re.match(r'^[A-Z]{2}\d{2}[A-Z0-9]{1,30}$', cleaned):
                raise ValueError("Invalid IBAN format. Expected format: CC12XXXXXXXXX (country code + check digits + account)")
        else:
            # More lenient: just check it's alphanumeric and reasonable length
            if not re.match(r'^[A-Z0-9]{4,34}$', cleaned):
                raise ValueError("IBAN must be 4-34 alphanumeric characters")
        
        return cleaned
    
    @field_validator("currency")
    @classmethod
    def validate_currency_code(cls, v):
        """Validate currency is 3-letter ISO code"""
        if not re.match(r'^[A-Z]{3}$', v.upper()):
            raise ValueError("Currency must be a 3-letter ISO code (e.g., USD, EUR, INR)")
        
        return v.upper()
    
    class Config:
        json_schema_extra = {
            "example": {
                "bank_name": "HDFC Bank",
                "account_holder_name": "ABC Technologies Private Limited",
                "account_number": "12345678901234",
                "account_type": "Business",
                "routing_swift_code": "HDFCINBBXXX",
                "iban": "GB82WEST12345698765432",
                "payment_terms": "Net 30",
                "currency": "USD"
            }
        }


class BankingDetailsResponse(BaseModel):
    """
    Response after submitting banking details
    """
    vendor_id: str
    section: str = "banking_details"
    status: str
    message: str
    
    # Validation results
    validation_completed: bool
    confidence_score: Optional[float] = None
    matching_fields: list[str] = Field(default_factory=list)
    mismatches: list[Dict[str, Any]] = Field(default_factory=list)
    
    # Special validation
    account_holder_matches_business_name: bool = Field(
        ...,
        description="Whether account holder name matches business name"
    )
    
    # Document info
    document_uploaded: bool
    document_url: Optional[str] = None


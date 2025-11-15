"""
Vendor Submission Data Models
Response models for complete vendor submission data retrieval
"""

from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
from datetime import datetime


class FormSectionData(BaseModel):
    """
    Individual form section data structure
    """
    section_name: str = Field(..., description="Name of the form section")
    form_data: Dict[str, Any] = Field(..., description="Form field values")
    validation_results: Optional[Dict[str, Any]] = Field(None, description="Validation results for this section")
    document_url: Optional[str] = Field(None, description="URL of uploaded document")
    completed_at: Optional[str] = Field(None, description="ISO timestamp when section was completed")
    confidence_score: Optional[float] = Field(None, description="Overall confidence score for this section")


class ComprehensiveValidationIssue(BaseModel):
    """
    Individual validation issue
    """
    issue_type: str = Field(..., description="Type of issue: cross_form, business_rule, completeness, quality")
    field: Optional[str] = Field(None, description="Field name if applicable")
    message: str = Field(..., description="Human-readable issue description")
    severity: str = Field(..., description="Severity: error, warning, info")
    suggested_fix: Optional[str] = Field(None, description="Suggested correction")


class ComprehensiveValidationResponse(BaseModel):
    """
    Results from comprehensive validation agent
    """
    validation_passed: bool = Field(..., description="Whether overall validation passed")
    overall_confidence: float = Field(..., description="Overall confidence score (0.0 to 1.0)")
    
    # Issue breakdowns
    cross_form_issues: List[ComprehensiveValidationIssue] = Field(default_factory=list)
    business_rule_issues: List[ComprehensiveValidationIssue] = Field(default_factory=list)
    completeness_issues: List[ComprehensiveValidationIssue] = Field(default_factory=list)
    quality_issues: List[ComprehensiveValidationIssue] = Field(default_factory=list)
    
    # Summary counts
    total_issues: int = Field(..., description="Total number of issues found")
    critical_issues: int = Field(..., description="Number of critical errors")
    warnings: int = Field(..., description="Number of warnings")
    
    # Detailed checks
    checks_performed: Dict[str, bool] = Field(default_factory=dict, description="Results of individual checks")
    
    validated_at: str = Field(..., description="ISO timestamp when validation was performed")


class VendorSubmissionDataResponse(BaseModel):
    """
    Complete submission data with all forms
    """
    vendor_id: str = Field(..., description="Vendor ID")
    vendor_name: str = Field(..., description="Vendor company name")
    vendor_email: str = Field(..., description="Vendor email address")
    status: str = Field(..., description="Current vendor status")
    
    # Form sections
    business_details: Optional[FormSectionData] = Field(None, description="Business details form data")
    contact_details: Optional[FormSectionData] = Field(None, description="Contact details form data")
    banking_details: Optional[FormSectionData] = Field(None, description="Banking details form data")
    compliance_details: Optional[FormSectionData] = Field(None, description="Compliance details form data")
    
    # Overall validation
    comprehensive_validation: Optional[ComprehensiveValidationResponse] = Field(
        None,
        description="Comprehensive validation results across all forms"
    )
    
    # Metadata
    onboarding_started_at: Optional[str] = Field(None, description="When onboarding started")
    onboarding_completed_at: Optional[str] = Field(None, description="When onboarding was completed")
    created_at: str = Field(..., description="When vendor record was created")
    updated_at: str = Field(..., description="Last update timestamp")
    
    # Completion status
    all_forms_completed: bool = Field(..., description="Whether all 4 forms are completed")
    progress_percentage: int = Field(..., description="Completion percentage (0-100)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "vendor_id": "vendor-123",
                "vendor_name": "ABC Technologies",
                "vendor_email": "vendor@example.com",
                "status": "onboarding_complete",
                "business_details": {
                    "section_name": "business_details",
                    "form_data": {"legal_business_name": "ABC Technologies"},
                    "confidence_score": 0.95
                },
                "all_forms_completed": True,
                "progress_percentage": 100
            }
        }


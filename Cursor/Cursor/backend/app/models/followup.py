"""
Follow-up Models
Automated and manual vendor communication
"""

from enum import Enum
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, Any


class FollowUpType(str, Enum):
    """
    Follow-up trigger types
    From Requirements.md - Vendor Follow-up Management Functionalities
    """
    MISSING_DATA = "missing_data"  # Form incomplete
    INCORRECT_DATA = "incorrect_data"  # Validation failed
    INCORRECT_FILE = "incorrect_file"  # Document parsing failed
    DELAYED_RESPONSE = "delayed_response"  # No action after time period
    PENDING_RESPONSE = "pending_response"  # Awaiting vendor reply
    MANUAL_CLARIFICATION = "manual_clarification"  # Manual procurement follow-up


class FollowUpStatus(str, Enum):
    """Follow-up status"""
    DRAFT_PENDING_REVIEW = "draft_pending_review"  # LLM generated, awaiting approval
    SENT = "sent"  # Email sent to vendor
    DELIVERED = "delivered"  # Email delivered
    OPENED = "opened"  # Vendor opened email
    RESPONDED = "responded"  # Vendor responded
    FAILED = "failed"  # Email failed to send


class FollowUpDraft(BaseModel):
    """
    LLM-generated follow-up email draft
    """
    subject: str = Field(..., max_length=200, description="Email subject line")
    body: str = Field(..., max_length=2000, description="Email body content")
    confidence_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="LLM confidence in generated content"
    )
    requires_review: bool = Field(
        ...,
        description="Whether draft needs human review before sending"
    )
    
    # Guardrail flags
    hallucination_detected: bool = Field(default=False)
    forbidden_patterns_found: list[str] = Field(default_factory=list)
    
    class Config:
        json_schema_extra = {
            "example": {
                "subject": "Action Required: Complete Your Business Details",
                "body": "Dear ABC Technologies team,\n\nWe noticed your business details form...",
                "confidence_score": 0.92,
                "requires_review": False,
                "hallucination_detected": False,
                "forbidden_patterns_found": []
            }
        }


class FollowUp(BaseModel):
    """
    Follow-up communication record
    """
    id: str = Field(..., description="Follow-up ID")
    vendor_id: str = Field(..., description="Associated vendor ID")
    
    # Follow-up metadata
    type: FollowUpType
    status: FollowUpStatus = Field(default=FollowUpStatus.DRAFT_PENDING_REVIEW)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    sent_at: Optional[datetime] = None
    
    # Content
    subject: str
    body: str
    confidence_score: Optional[float] = None
    
    # LLM tracking
    generated_by_llm: bool = Field(default=False)
    llm_model: Optional[str] = None
    llm_token_usage: Optional[Dict[str, int]] = None
    requires_review: bool = Field(default=False)
    
    # Approval workflow
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    rejected_by: Optional[str] = None
    rejected_at: Optional[datetime] = None
    
    # Context that triggered follow-up
    trigger_context: Optional[Dict[str, Any]] = None
    validation_issues: Optional[list[str]] = Field(default_factory=list)
    
    class Config:
        use_enum_values = True
        json_schema_extra = {
            "example": {
                "id": "followup-123",
                "vendor_id": "vendor-456",
                "type": "missing_data",
                "status": "sent",
                "subject": "Complete Your Business Details",
                "body": "Dear vendor, please complete...",
                "confidence_score": 0.94,
                "generated_by_llm": True
            }
        }


class FollowUpResponse(BaseModel):
    """
    Response after follow-up operation
    """
    followup_id: str
    vendor_id: str
    status: FollowUpStatus
    message: str
    auto_sent: bool = Field(..., description="Whether email was auto-sent or needs approval")
    
    class Config:
        use_enum_values = True


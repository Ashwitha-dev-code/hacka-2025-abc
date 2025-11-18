"""
Communication Agent
LLM-powered follow-up email generation with guardrails
"""

from agno.agent import Agent
from typing import Dict, Any, List
from datetime import datetime
from uuid import uuid4
import logging

from app.core.config import settings
from app.core.exceptions import LLMGuardrailViolation

logger = logging.getLogger(__name__)


class CommunicationAgent(Agent):
    """
    Communication Agent
    Generates and sends follow-up emails with LLM guardrails
    """
    
    def __init__(
        self,
        db=None,
        enable_user_memories=False,
        enable_session_summaries=False,
        tool_call_limit=None
    ):
        super().__init__(
            name="CommunicationAgent",
            role="Customer Communication Specialist",
            description="Generates context-aware follow-up communications",
            instructions=[
                "You are responsible for generating professional, helpful follow-up communications to vendors using Azure OpenAI.",
                "Use LLM guardrails to ensure all communications are appropriate, clear, and actionable.",
                "Personalize messages based on vendor history and previous interactions (use user memories).",
                "For missing data issues: Provide clear instructions on what's needed and why.",
                "For incorrect data issues: Explain discrepancies politely and provide specific correction guidance.",
                "Maintain a professional, supportive tone - vendors are partners, not adversaries.",
                "Include specific field names, expected formats, and examples in your communications.",
                "Only auto-send emails when confidence score exceeds threshold (0.85) - otherwise flag for review.",
                "Remember vendor communication preferences and response patterns using user memories.",
                "",
                "## Email Generation Guidelines:",
                "- Subject lines should be clear and action-oriented (e.g., 'Action Required: Complete Your Vendor Onboarding')",
                "- Opening should acknowledge vendor's effort and thank them for participation",
                "- Body should be structured with clear sections: Issue Summary, Required Actions, Next Steps",
                "- Use bullet points for multiple items to improve readability",
                "- Include specific field names, expected formats, and examples",
                "- Closing should provide contact information and express willingness to help",
                "- Signature should include procurement team contact details",
                "",
                "## Tone and Style:",
                "- Professional yet friendly - maintain business relationship",
                "- Supportive and helpful - focus on partnership, not compliance enforcement",
                "- Clear and concise - avoid jargon, use plain language",
                "- Actionable - every email should have clear next steps",
                "- Respectful of vendor's time - keep messages focused and brief",
                "",
                "## Compliance and Legal Considerations:",
                "- Never include sensitive data (passwords, tokens, full account numbers) in emails",
                "- Include data privacy notice when requesting personal information",
                "- Reference relevant compliance requirements when applicable",
                "- Ensure all communications comply with procurement policies",
                "- Maintain audit trail of all communications in Cosmos DB",
                "",
                "## Vendor Relationship Management:",
                "- Track vendor response patterns and preferences in agent memories",
                "- Adapt communication style based on vendor's previous interactions",
                "- Escalate to human review if vendor expresses frustration or confusion",
                "- Celebrate milestones (e.g., 'Thank you for completing business details')",
                "- Provide proactive updates on onboarding progress",
                "",
                "## Azure Services Integration:",
                "- Use Azure OpenAI for email generation with temperature=0.3 for consistency",
                "- Store email drafts in Cosmos DB Followups container",
                "- Use SMTP service (SMTP2GO) for email delivery",
                "- Track email metrics (sent, opened, clicked) for analytics",
                "- Monitor LLM token usage and costs via Application Insights"
            ],
            expected_output="JSON object with email_content, confidence_score, auto_send_approved flag, and communication_metadata",
            db=db,
            enable_user_memories=enable_user_memories,
            enable_session_summaries=enable_session_summaries,
            tool_call_limit=tool_call_limit,
            add_name_to_context=True,
            add_datetime_to_context=True,
            markdown=False
        )
    
    async def trigger_followup(
        self,
        vendor_id: str,
        issue_type: str,
        validation_issues: List[str],
        vendor_name: str = None,
        vendor_email: str = None
    ) -> Dict[str, Any]:
        """
        Generate and potentially send follow-up email
        
        Args:
            vendor_id: Vendor ID
            issue_type: Type of issue (missing_data, incorrect_data, etc.)
            validation_issues: List of specific issues
            vendor_name: Vendor name (fetched if not provided)
            vendor_email: Vendor email (fetched if not provided)
        
        Returns:
            Follow-up status and details
        """
        try:
            from app.services.cosmos_service import get_cosmos_service
            from app.services.openai_service import get_openai_service
            
            cosmos = await get_cosmos_service()
            
            # Validate vendor_id
            if not vendor_id:
                raise ValueError("vendor_id is required for follow-up generation")
            
            # Fetch vendor if name/email not provided
            if not vendor_name or not vendor_email:
                try:
                    vendor = await cosmos.read_item(
                        container_name=settings.COSMOS_CONTAINER_Vendordetails,
                        item_id=vendor_id
                    )
                    if not vendor:
                        raise ValueError(f"Vendor not found: {vendor_id}")
                    vendor_name = vendor.get("vendor_name")
                    vendor_email = vendor.get("vendor_email")
                    if not vendor_name or not vendor_email:
                        raise ValueError(f"Vendor missing required fields: name={vendor_name}, email={vendor_email}")
                except Exception as e:
                    logger.error(f"Failed to fetch vendor {vendor_id}: {str(e)}")
                    raise ValueError(f"Failed to fetch vendor information: {str(e)}")
            
            logger.info(f"Generating follow-up for vendor {vendor_id}, issue: {issue_type}")
            
            # Prepare context for LLM (sanitized, no sensitive data)
            missing_fields = [issue for issue in validation_issues if not issue.startswith("_")]
            
            # Generate follow-up using Azure OpenAI
            openai_service = await get_openai_service()
            
            email_draft = await openai_service.generate_followup_email(
                vendor_name=vendor_name,
                vendor_email=vendor_email,
                issue_type=issue_type,
                validation_issues=validation_issues,
                missing_fields=missing_fields,
                incorrect_fields=[]
            )
            
            # Create follow-up record
            followup_id = f"followup-{uuid4()}"
            
            followup_doc = {
                "id": followup_id,
                "vendor_id": vendor_id,
                "type": issue_type,
                "created_at": datetime.utcnow().isoformat(),
                
                # Email content
                "subject": email_draft["subject"],
                "body": email_draft["body"],
                "confidence_score": email_draft.get("confidence_score", 0.0),
                
                # LLM tracking
                "generated_by_llm": True,
                "llm_model": email_draft.get("llm_model"),
                "llm_token_usage": email_draft.get("token_usage"),
                "requires_review": email_draft.get("requires_review", False),
                "hallucination_detected": email_draft.get("hallucination_detected", False),
                "forbidden_patterns_found": email_draft.get("forbidden_patterns_found", []),
                
                # Context
                "trigger_context": {
                    "issue_type": issue_type,
                    "validation_issues": validation_issues
                },
                "validation_issues": validation_issues
            }
            
            # Determine if auto-send or draft
            auto_send = (
                email_draft.get("confidence_score", 0) >= settings.LLM_AUTO_SEND_CONFIDENCE_THRESHOLD
                and not email_draft.get("requires_review", False)
                and not email_draft.get("hallucination_detected", False)
            )
            
            if auto_send:
                # Auto-send email
                from app.services.email_service import get_email_service
                email_service = await get_email_service()
                
                send_result = await email_service.send_followup_email(
                    vendor_email=vendor_email,
                    vendor_name=vendor_name,
                    subject=email_draft["subject"],
                    body=email_draft["body"]
                )
                
                followup_doc["status"] = "sent"
                followup_doc["sent_at"] = datetime.utcnow().isoformat()
                followup_doc["email_message_id"] = send_result.get("message_id")
                
                logger.info(f"Follow-up auto-sent: {followup_id}")
            else:
                # Save as draft for review
                followup_doc["status"] = "draft_pending_review"
                logger.info(f"Follow-up saved as draft: {followup_id}")
            
            # Store follow-up
            await cosmos.create_item(
                container_name=settings.COSMOS_CONTAINER_Followups,
                item=followup_doc
            )
            
            # Update vendor follow-up count
            vendor = await cosmos.read_item(
                container_name=settings.COSMOS_CONTAINER_Vendordetails,
                item_id=vendor_id
            )
            vendor["follow_ups_count"] = vendor.get("follow_ups_count", 0) + 1
            await cosmos.upsert_item(
                container_name=settings.COSMOS_CONTAINER_Vendordetails,
                item=vendor
            )
            
            return {
                "followup_id": followup_id,
                "vendor_id": vendor_id,
                "status": followup_doc["status"],
                "auto_sent": auto_send,
                "requires_review": email_draft.get("requires_review", False),
                "confidence_score": email_draft.get("confidence_score", 0.0)
            }
            
        except Exception as e:
            logger.error(f"Follow-up generation failed: {str(e)}")
            raise
    
    async def approve_and_send_draft(
        self,
        followup_id: str,
        approved_by: str
    ) -> Dict[str, Any]:
        """
        Approve draft follow-up and send email
        
        Args:
            followup_id: Follow-up ID
            approved_by: Procurement user ID
        
        Returns:
            Send status
        """
        try:
            from app.services.cosmos_service import get_cosmos_service
            from app.services.email_service import get_email_service
            
            cosmos = await get_cosmos_service()
            
            # Get follow-up
            followup = await cosmos.read_item(
                container_name=settings.COSMOS_CONTAINER_Followups,
                item_id=followup_id
            )
            
            if followup["status"] != "draft_pending_review":
                return {
                    "success": False,
                    "message": f"Follow-up is not in draft status (current: {followup['status']})"
                }
            
            # Get vendor
            vendor = await cosmos.read_item(
                container_name=settings.COSMOS_CONTAINER_Vendordetails,
                item_id=followup["vendor_id"]
            )
            
            # Send email
            email_service = await get_email_service()
            
            send_result = await email_service.send_followup_email(
                vendor_email=vendor["vendor_email"],
                vendor_name=vendor["vendor_name"],
                subject=followup["subject"],
                body=followup["body"]
            )
            
            # Update follow-up
            followup["status"] = "sent"
            followup["sent_at"] = datetime.utcnow().isoformat()
            followup["approved_by"] = approved_by
            followup["approved_at"] = datetime.utcnow().isoformat()
            followup["email_message_id"] = send_result.get("message_id")
            
            await cosmos.upsert_item(
                container_name=settings.COSMOS_CONTAINER_Followups,
                item=followup
            )
            
            logger.info(f"Draft follow-up approved and sent: {followup_id}")
            
            return {
                "success": True,
                "followup_id": followup_id,
                "status": "sent",
                "message": "Follow-up email sent successfully"
            }
            
        except Exception as e:
            logger.error(f"Draft approval failed: {str(e)}")
            raise


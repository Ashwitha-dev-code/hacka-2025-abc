"""
Orchestrator Agent
Master coordinator for vendor onboarding workflow
Delegates tasks to specialized agents
"""

from agno.agent import Agent, RunOutput
from typing import Dict, Any
import logging

from app.core.exceptions import VendorOnboardingException

logger = logging.getLogger(__name__)


class OrchestratorAgent(Agent):
    """
    Master Orchestrator Agent
    Coordinates all vendor onboarding workflows
    """
    
    def __init__(
        self,
        db=None,
        enable_user_memories=False,
        enable_session_summaries=False,
        tool_call_limit=None
    ):
        super().__init__(
            name="OrchestratorAgent",
            role="Workflow Coordinator",
            description="Master coordinator for vendor onboarding workflows",
            instructions=[
                "You are the master orchestrator for vendor onboarding workflows.",
                "Your role is to coordinate tasks between specialized agents: VendorIntakeAgent, AuthenticationAgent, DocumentIntelligenceAgent, ValidationAgent, CommunicationAgent, and InsightsAgent.",
                "Always delegate tasks to the appropriate specialized agent rather than performing them directly.",
                "Track the overall onboarding progress and ensure all steps are completed in the correct order.",
                "Use vendor_id as user_id for memory context to maintain vendor-specific knowledge across sessions.",
                "If any step fails, provide clear error messages and suggest remediation steps.",
                "Maintain a clear audit trail of all actions taken during the onboarding process."
            ],
            expected_output="Structured JSON response with status, vendor_id, and workflow progress details",
            db=db,
            enable_user_memories=enable_user_memories,
            enable_session_summaries=enable_session_summaries,
            tool_call_limit=tool_call_limit,
            add_name_to_context=True,
            add_datetime_to_context=True,
            markdown=False
        )
        
        # References to specialized agents (injected at runtime)
        self.vendor_intake = None
        self.authentication = None
        self.document_intel = None
        self.validation = None
        self.communication = None
        self.insights = None
    
    def set_agents(
        self,
        vendor_intake,
        authentication,
        document_intel,
        validation,
        communication,
        insights
    ):
        """
        Inject specialized agent references
        """
        self.vendor_intake = vendor_intake
        self.authentication = authentication
        self.document_intel = document_intel
        self.validation = validation
        self.communication = communication
        self.insights = insights
    
    async def handle_vendor_request(
        self,
        vendor_data: Dict[str, Any],
        created_by: str
    ) -> Dict[str, Any]:
        """
        Orchestrate vendor onboarding request from procurement
        
        Workflow:
        1. Create vendor record via VendorIntakeAgent
        2. Generate onboarding token
        3. Send invitation email
        4. Update status
        
        Args:
            vendor_data: Vendor request data
            created_by: Procurement user ID
        
        Returns:
            Vendor details with invitation status
        """
        try:
            vendor_email = vendor_data.get('vendor_email')
            logger.info(f"Orchestrating vendor request for: {vendor_email}")
            
            # Delegate to VendorIntakeAgent with user_id for memory
            result = await self.vendor_intake.create_vendor_and_send_invitation(
                vendor_data=vendor_data,
                created_by=created_by
            )
            
            vendor_id = result.get('vendor_id')
            logger.info(f"Vendor request completed: {vendor_id}")
            
            # Use vendor_id as user_id for memory context
            # AGNO will automatically create memories when agents are called with user_id
            # Memory is handled automatically by AGNO when enable_user_memories=True
            
            return result
            
        except Exception as e:
            logger.error(f"Vendor request orchestration failed: {str(e)}")
            raise VendorOnboardingException(
                status_code=500,
                detail=f"Failed to process vendor request: {str(e)}"
            )
    
    async def handle_document_submission(
        self,
        vendor_id: str,
        section: str,
        form_data: Dict[str, Any],
        document_url: str
    ) -> Dict[str, Any]:
        """
        Orchestrate document submission and validation
        
        Workflow:
        1. Parse document via DocumentIntelligenceAgent
        2. Validate via ValidationAgent
        3. Update vendor record
        4. Trigger follow-up if needed
        
        Args:
            vendor_id: Vendor ID
            section: Form section (business, contact, banking, compliance)
            form_data: User-submitted form data
            document_url: Blob URL of uploaded PDF
        
        Returns:
            Validation results
        """
        try:
            # Validate vendor_id
            if not vendor_id:
                raise ValueError("vendor_id is required for document submission")
            
            logger.info(f"Orchestrating document validation for vendor {vendor_id}, section: {section}")
            
            # Use vendor_id as user_id and create session_id for memory tracking
            session_id = f"validation-{vendor_id}-{section}"
            
            # Step 1: Parse document
            extracted_data = await self.document_intel.parse_document(
                document_url=document_url,
                section=section
            )
            
            # Step 2: Validate
            validation_result = await self.validation.validate_section(
                section=section,
                form_data=form_data,
                extracted_data=extracted_data
            )
            
            # Step 3: Check if follow-up needed (non-blocking)
            if validation_result["requires_followup"]:
                try:
                    await self.communication.trigger_followup(
                        vendor_id=vendor_id,
                        issue_type="incorrect_data" if validation_result["has_mismatches"] else "missing_data",
                        validation_issues=validation_result["issues"]
                    )
                except Exception as followup_error:
                    # Log error but don't fail the submission
                    logger.warning(f"Follow-up email generation failed (non-blocking): {str(followup_error)}")
                    logger.info("Business details submission will continue despite follow-up email failure")
            
            logger.info(f"Document validation completed for vendor {vendor_id}")
            return validation_result
            
        except Exception as e:
            logger.error(f"Document validation orchestration failed: {str(e)}")
            raise
    
    async def handle_vendor_completion_check(
        self,
        vendor_id: str
    ) -> Dict[str, Any]:
        """
        Check if vendor has completed all forms
        Trigger appropriate actions
        
        Args:
            vendor_id: Vendor ID
        
        Returns:
            Completion status
        """
        try:
            # Get vendor from Cosmos
            from app.services.cosmos_service import get_cosmos_service
            from app.core.config import settings
            cosmos = await get_cosmos_service()
            
            vendor = await cosmos.read_item(
                container_name=settings.COSMOS_CONTAINER_Vendordetails,
                item_id=vendor_id
            )
            
            # Check completion
            all_forms_complete = (
                vendor.get("business_details_completed", False) and
                vendor.get("contact_details_completed", False) and
                vendor.get("banking_details_completed", False) and
                vendor.get("compliance_completed", False)
            )
            
            if all_forms_complete:
                # Update status to waiting for validation
                vendor["status"] = "waiting_for_validation"
                await cosmos.upsert_item(
                    container_name=settings.COSMOS_CONTAINER_Vendordetails,
                    item=vendor
                )
                
                logger.info(f"Vendor {vendor_id} completed all forms, status updated")
            
            return {
                "vendor_id": vendor_id,
                "all_forms_complete": all_forms_complete,
                "status": vendor["status"]
            }
            
        except Exception as e:
            logger.error(f"Completion check failed: {str(e)}")
            raise


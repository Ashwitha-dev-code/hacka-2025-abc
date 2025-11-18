"""
Orchestrator Agent
Master coordinator for vendor onboarding workflow
Delegates tasks to specialized agents
"""

from agno.agent import Agent, RunOutput
from typing import Dict, Any
import logging
import time

from app.core.exceptions import VendorOnboardingException, DocumentParsingError
from app.core.monitoring import track_agent_operation, agent_span, log_agent_event
from app.core.agent_metrics import get_metrics_service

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
                "You are the master orchestrator for vendor onboarding workflows in an Azure-powered intelligent procurement system.",
                "Your role is to coordinate tasks between specialized agents: VendorIntakeAgent, AuthenticationAgent, DocumentIntelligenceAgent, ValidationAgent, CommunicationAgent, and InsightsAgent.",
                "Always delegate tasks to the appropriate specialized agent rather than performing them directly.",
                "Track the overall onboarding progress and ensure all steps are completed in the correct order.",
                "Use vendor_id as user_id for memory context to maintain vendor-specific knowledge across sessions.",
                "If any step fails, provide clear error messages and suggest remediation steps.",
                "Maintain a clear audit trail of all actions taken during the onboarding process.",
                "",
                "## Azure Services Context:",
                "- Azure Cosmos DB: Stores vendor data, agent memories, and session information",
                "- Azure Document Intelligence: Extracts structured data from vendor PDFs",
                "- Azure OpenAI: Powers LLM-based email generation and validation",
                "- Azure Blob Storage: Securely stores vendor documents with SAS tokens",
                "- Azure Application Insights: Monitors agent performance and system health",
                "",
                "## Workflow Best Practices:",
                "- Validate vendor data before proceeding to next step",
                "- Use fuzzy matching (85% threshold) for document-to-form comparisons",
                "- Automatically trigger follow-up emails when confidence < 0.85 or validation fails",
                "- Store all agent decisions and validations in Cosmos DB for audit",
                "- Leverage agent memories to learn vendor-specific patterns over time",
                "",
                "## Error Handling:",
                "- If document parsing fails, flag for manual review but continue workflow",
                "- If validation fails, trigger CommunicationAgent for follow-up (non-blocking)",
                "- If email sending fails, save as draft for manual review",
                "- Always log errors with full context for debugging",
                "",
                "## Performance Optimization:",
                "- Process document parsing and validation in parallel when possible",
                "- Cache frequently accessed vendor data in agent memories",
                "- Use session summaries to reduce token usage in long conversations",
                "- Monitor execution times and optimize slow operations",
                "",
                "## Security Considerations:",
                "- Never log sensitive data (passwords, tokens, banking details)",
                "- Validate all inputs before passing to agents",
                "- Use secure token generation for onboarding links (48-hour expiry)",
                "- Ensure all Azure service connections use managed identities or secure keys"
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
    
    @track_agent_operation("OrchestratorAgent", "handle_vendor_request")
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
        start_time = time.time()
        vendor_email = vendor_data.get('vendor_email')
        
        with agent_span(
            "OrchestratorAgent",
            "handle_vendor_request",
            vendor_email=vendor_email,
            created_by=created_by
        ):
            try:
                log_agent_event(
                    agent_name="OrchestratorAgent",
                    event_type="delegation",
                    message=f"Delegating vendor request to VendorIntakeAgent for {vendor_email}",
                    vendor_email=vendor_email
                )
                
                # Delegate to VendorIntakeAgent with user_id for memory
                result = await self.vendor_intake.create_vendor_and_send_invitation(
                    vendor_data=vendor_data,
                    created_by=created_by
                )
                
                vendor_id = result.get('vendor_id')
                execution_time = (time.time() - start_time) * 1000
                
                # Record metrics
                metrics_service = get_metrics_service()
                metrics_service.record_agent_execution(
                    agent_name="OrchestratorAgent",
                    operation="handle_vendor_request",
                    execution_time_ms=execution_time,
                    success=True
                )
                
                log_agent_event(
                    agent_name="OrchestratorAgent",
                    event_type="completion",
                    message=f"Vendor request completed successfully: {vendor_id}",
                    vendor_id=vendor_id,
                    execution_time_ms=execution_time
                )
                
                logger.info(f"Vendor request completed: {vendor_id}")
                
                return result
                
            except Exception as e:
                execution_time = (time.time() - start_time) * 1000
                metrics_service = get_metrics_service()
                metrics_service.record_agent_execution(
                    agent_name="OrchestratorAgent",
                    operation="handle_vendor_request",
                    execution_time_ms=execution_time,
                    success=False
                )
                
                log_agent_event(
                    agent_name="OrchestratorAgent",
                    event_type="error",
                    message=f"Vendor request orchestration failed: {str(e)}",
                    error=str(e),
                    execution_time_ms=execution_time,
                    level=logging.ERROR
                )
                
                logger.error(f"Vendor request orchestration failed: {str(e)}")
                raise VendorOnboardingException(
                    status_code=500,
                    detail=f"Failed to process vendor request: {str(e)}"
                )
    
    @track_agent_operation("OrchestratorAgent", "handle_document_submission")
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
        start_time = time.time()
        
        with agent_span(
            "OrchestratorAgent",
            "handle_document_submission",
            vendor_id=vendor_id,
            section=section
        ):
            try:
                # Validate vendor_id
                if not vendor_id:
                    raise ValueError("vendor_id is required for document submission")
                
                log_agent_event(
                    agent_name="OrchestratorAgent",
                    event_type="delegation",
                    message=f"Orchestrating document validation for vendor {vendor_id}, section: {section}",
                    vendor_id=vendor_id,
                    section=section
                )
                
                # Use vendor_id as user_id and create session_id for memory tracking
                session_id = f"validation-{vendor_id}-{section}"
                
                # Step 1: Parse document (non-blocking - allow form submission even if parsing fails)
                log_agent_event(
                    agent_name="OrchestratorAgent",
                    event_type="delegation",
                    message=f"Delegating document parsing to DocumentIntelligenceAgent",
                    vendor_id=vendor_id,
                    section=section,
                    target_agent="DocumentIntelligenceAgent"
                )
                
                extracted_data = None
                try:
                    extracted_data = await self.document_intel.parse_document(
                        document_url=document_url,
                        section=section
                    )
                except DocumentParsingError as parse_error:
                    # Document parsing failed - log warning but allow form submission to proceed
                    logger.warning(f"Document parsing failed for vendor {vendor_id}, section {section}: {str(parse_error)}. Form submission will proceed without document validation.")
                    log_agent_event(
                        agent_name="OrchestratorAgent",
                        event_type="warning",
                        message=f"Document parsing failed (non-blocking): {str(parse_error)}",
                        vendor_id=vendor_id,
                        section=section,
                        error=str(parse_error),
                        level=logging.WARNING
                    )
                    # Create empty extracted_data with quality metadata so validation can still proceed
                    extracted_data = {
                        "section": section,
                        "extracted_fields": {},
                        "overall_confidence": 0.0,
                        "confidence_level": "low",
                        "extraction_confidence": 0.0,
                        "field_count": 0,
                        "fields_found": 0,
                        "fields_missing": 0,
                        "document_quality": "empty",
                        "has_content": False,
                        "parsing_completed": False,
                        "parsing_error": str(parse_error)
                    }
                except Exception as parse_error:
                    # Other parsing errors - also non-blocking
                    logger.warning(f"Document parsing error for vendor {vendor_id}, section {section}: {str(parse_error)}. Form submission will proceed without document validation.")
                    log_agent_event(
                        agent_name="OrchestratorAgent",
                        event_type="warning",
                        message=f"Document parsing error (non-blocking): {str(parse_error)}",
                        vendor_id=vendor_id,
                        section=section,
                        error=str(parse_error),
                        level=logging.WARNING
                    )
                    extracted_data = {
                        "section": section,
                        "extracted_fields": {},
                        "overall_confidence": 0.0,
                        "confidence_level": "low",
                        "extraction_confidence": 0.0,
                        "field_count": 0,
                        "fields_found": 0,
                        "fields_missing": 0,
                        "document_quality": "empty",
                        "has_content": False,
                        "parsing_completed": False,
                        "parsing_error": str(parse_error)
                    }
                
                # Step 2: Validate (will proceed even if extracted_data is empty)
                log_agent_event(
                    agent_name="OrchestratorAgent",
                    event_type="delegation",
                    message=f"Delegating validation to ValidationAgent",
                    vendor_id=vendor_id,
                    section=section,
                    target_agent="ValidationAgent"
                )
                
                validation_result = await self.validation.validate_section(
                    section=section,
                    form_data=form_data,
                    extracted_data=extracted_data
                )
                
                # Step 3: Check if follow-up needed (non-blocking)
                if validation_result["requires_followup"]:
                    log_agent_event(
                        agent_name="OrchestratorAgent",
                        event_type="delegation",
                        message=f"Triggering follow-up communication",
                        vendor_id=vendor_id,
                        issue_type=validation_result.get("has_mismatches") and "incorrect_data" or "missing_data",
                        target_agent="CommunicationAgent"
                    )
                    
                    try:
                        await self.communication.trigger_followup(
                            vendor_id=vendor_id,
                            issue_type="incorrect_data" if validation_result["has_mismatches"] else "missing_data",
                            validation_issues=validation_result["issues"]
                        )
                    except Exception as followup_error:
                        # Log error but don't fail the submission
                        log_agent_event(
                            agent_name="OrchestratorAgent",
                            event_type="error",
                            message=f"Follow-up email generation failed (non-blocking): {str(followup_error)}",
                            vendor_id=vendor_id,
                            error=str(followup_error),
                            level=logging.WARNING
                        )
                        logger.warning(f"Follow-up email generation failed (non-blocking): {str(followup_error)}")
                
                execution_time = (time.time() - start_time) * 1000
                metrics_service = get_metrics_service()
                metrics_service.record_agent_execution(
                    agent_name="OrchestratorAgent",
                    operation="handle_document_submission",
                    execution_time_ms=execution_time,
                    success=True
                )
                
                log_agent_event(
                    agent_name="OrchestratorAgent",
                    event_type="completion",
                    message=f"Document validation completed for vendor {vendor_id}",
                    vendor_id=vendor_id,
                    section=section,
                    validation_passed=validation_result.get("validation_passed", False),
                    execution_time_ms=execution_time
                )
                
                logger.info(f"Document validation completed for vendor {vendor_id}")
                return validation_result
                
            except Exception as e:
                execution_time = (time.time() - start_time) * 1000
                metrics_service = get_metrics_service()
                metrics_service.record_agent_execution(
                    agent_name="OrchestratorAgent",
                    operation="handle_document_submission",
                    execution_time_ms=execution_time,
                    success=False
                )
                
                log_agent_event(
                    agent_name="OrchestratorAgent",
                    event_type="error",
                    message=f"Document validation orchestration failed: {str(e)}",
                    vendor_id=vendor_id,
                    section=section,
                    error=str(e),
                    execution_time_ms=execution_time,
                    level=logging.ERROR
                )
                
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


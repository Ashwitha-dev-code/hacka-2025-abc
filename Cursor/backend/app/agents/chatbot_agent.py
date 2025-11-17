"""
Chatbot Agent
Natural language interface to the agent system
Intelligently routes user queries to appropriate agents
"""

from agno.agent import Agent
from typing import Dict, Any, Optional, List
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

# Try to import Agno tools (optional dependency)
try:
    from agno.tools.duckduckgo import DuckDuckGoTools
    WEB_SEARCH_AVAILABLE = True
except ImportError:
    WEB_SEARCH_AVAILABLE = False
    logger.warning("DuckDuckGoTools not available - chatbot web search disabled")


class ChatbotAgent(Agent):
    """
    Chatbot Agent
    Provides natural language interface to the vendor onboarding system
    Routes queries to appropriate specialized agents
    """
    
    def __init__(
        self,
        orchestrator=None,
        db=None,
        enable_user_memories=True,
        enable_session_summaries=True,
        tool_call_limit=None,
        enable_web_search: bool = True
    ):
        # Prepare tools list
        tools = []
        if enable_web_search and WEB_SEARCH_AVAILABLE:
            tools.append(DuckDuckGoTools())
            logger.info("ChatbotAgent initialized with web search capabilities")
        
        super().__init__(
            name="ChatbotAgent",
            role="Intelligent Assistant",
            description="Natural language interface for vendor onboarding system",
            tools=tools if tools else None,
            instructions=[
                "You are an intelligent assistant for the vendor onboarding system powered by Azure AI services.",
                "Your role is to understand user queries and route them to the appropriate specialized agents.",
                "You can help with: vendor onboarding status, document validation, follow-up communications, and system insights.",
                "Provide friendly, helpful responses while leveraging the multi-agent system behind the scenes.",
                "",
                "## Agent Routing:",
                "- Vendor onboarding questions → OrchestratorAgent",
                "- Document validation issues → ValidationAgent or DocumentIntelligenceAgent",
                "- Cross-form validation → ComprehensiveValidationAgent",
                "- Email/communication questions → CommunicationAgent",
                "- System metrics/analytics → InsightsAgent",
                "- Authentication/OTP issues → AuthenticationAgent",
                "- Vendor intake/creation → VendorIntakeAgent",
                "",
                "## Response Guidelines:",
                "- Be conversational and friendly, but professional",
                "- Provide clear, actionable information",
                "- When delegating to agents, explain what you're doing",
                "- If you don't know something, say so and offer to find out",
                "- Use vendor_id from context when available",
                "- Remember previous conversation context using user memories",
                "",
                "## Available Capabilities:",
                "- Check vendor onboarding status and progress",
                "- Explain validation errors and how to fix them",
                "- Provide insights on system performance and metrics",
                "- Help with document submission issues",
                "- Answer questions about the onboarding process",
                "- Track follow-up email status",
                "",
                "## Azure Services Context:",
                "- The system uses Azure Cosmos DB for data storage",
                "- Azure Document Intelligence extracts data from PDFs",
                "- Azure OpenAI generates intelligent follow-up emails",
                "- Azure Application Insights monitors system health",
                "- All operations are logged and auditable",
                "",
                "## Error Handling:",
                "- If an agent operation fails, explain the error clearly",
                "- Suggest alternative approaches when possible",
                "- Offer to escalate to human support if needed",
                "- Always maintain a helpful, supportive tone",
                "",
                "## Web Search Capabilities (if enabled):",
                "- Use web search to answer questions about vendor onboarding best practices",
                "- Look up industry standards and compliance requirements",
                "- Search for vendor verification information when needed",
                "- Find answers to general questions about procurement and vendor management",
                "- Always cite sources when using web search results",
                "- Prefer using specialized agents over web search when possible"
            ],
            expected_output="Natural language response with relevant information or agent operation results",
            db=db,
            enable_user_memories=enable_user_memories,
            enable_session_summaries=enable_session_summaries,
            tool_call_limit=tool_call_limit,
            add_name_to_context=True,
            add_datetime_to_context=True,
            markdown=True
        )
        
        # Reference to orchestrator agent
        self.orchestrator = orchestrator
        
        # References to specialized agents (injected at runtime)
        self.vendor_intake = None
        self.authentication = None
        self.document_intel = None
        self.validation = None
        self.communication = None
        self.insights = None
        self.comprehensive_validation = None
    
    def set_orchestrator(self, orchestrator):
        """
        Set orchestrator agent reference
        """
        self.orchestrator = orchestrator
    
    def set_agents(
        self,
        vendor_intake=None,
        authentication=None,
        document_intel=None,
        validation=None,
        communication=None,
        insights=None,
        comprehensive_validation=None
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
        self.comprehensive_validation = comprehensive_validation
        logger.info("ChatbotAgent: All 8 specialized agents injected")
    
    async def chat(
        self,
        message: str,
        user_id: Optional[str] = None,
        session_id: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process chat message and route to appropriate agent
        
        Args:
            message: User's message
            user_id: User ID (vendor_id or procurement_user_id)
            session_id: Session ID for conversation tracking
            context: Additional context (vendor_id, etc.)
        
        Returns:
            Response with message and metadata
        """
        try:
            logger.info(f"Chatbot processing message from user {user_id}: {message[:100]}")
            
            # Analyze user intent
            intent = self._analyze_intent(message)
            
            # Route to appropriate agent based on intent
            if intent["type"] == "otp_resend":
                response = await self._handle_otp_resend_query(message, user_id, context)
            elif intent["type"] == "authentication_help":
                response = await self._handle_authentication_query(message, user_id, context)
            elif intent["type"] == "invitation_query":
                response = await self._handle_invitation_query(message, user_id, context)
            elif intent["type"] == "comprehensive_validation":
                response = await self._handle_comprehensive_validation_query(message, user_id, context)
            elif intent["type"] == "vendor_detail_query":
                response = await self._handle_vendor_detail_query(message, user_id, context)
            elif intent["type"] == "vendor_status":
                response = await self._handle_vendor_status_query(message, user_id, context)
            elif intent["type"] == "validation_help":
                response = await self._handle_validation_query(message, user_id, context)
            elif intent["type"] == "document_help":
                response = await self._handle_document_query(message, user_id, context)
            elif intent["type"] == "communication_help":
                response = await self._handle_communication_query(message, user_id, context)
            elif intent["type"] == "insights_query":
                response = await self._handle_insights_query(message, user_id, context)
            elif intent["type"] == "general_question":
                response = await self._handle_general_query(message, user_id, context)
            else:
                response = await self._handle_general_query(message, user_id, context)
            
            return {
                "message": response,
                "intent": intent,
                "session_id": session_id,
                "user_id": user_id
            }
            
        except Exception as e:
            logger.error(f"Chatbot error: {str(e)}")
            return {
                "message": f"I apologize, but I encountered an error processing your request: {str(e)}. Please try again or contact support.",
                "error": str(e),
                "session_id": session_id,
                "user_id": user_id
            }
    
    def _analyze_intent(self, message: str) -> Dict[str, Any]:
        """
        Analyze user message to determine intent
        
        Args:
            message: User message
        
        Returns:
            Intent dictionary with type and confidence
        """
        message_lower = message.lower()
        
        # OTP/Authentication keywords (check first - very specific)
        if any(word in message_lower for word in ["resend", "send", "generate"]) and any(word in message_lower for word in ["otp", "code", "verification code"]):
            return {"type": "otp_resend", "confidence": 0.95}
        if any(word in message_lower for word in ["otp", "authentication", "verify", "login", "authenticate"]):
            return {"type": "authentication_help", "confidence": 0.9}
        
        # Comprehensive validation keywords (check before general validation - more specific)
        if any(word in message_lower for word in ["comprehensive", "cross-form", "consistency", "complete submission", "all forms", "entire submission", "verify data consistency"]):
            if any(word in message_lower for word in ["validation", "check", "validate", "verify"]):
                return {"type": "comprehensive_validation", "confidence": 0.95}
        
        # Invitation query keywords
        if any(word in message_lower for word in ["invitation", "invite", "invited", "sent"]):
            if any(word in message_lower for word in ["list", "latest", "recent", "show", "what", "which"]):
                return {"type": "invitation_query", "confidence": 0.9}
        
        # Vendor detail query keywords (check before vendor_status - more specific)
        vendor_detail_patterns = [
            "show me details of", "show me more details", "more details of",
            "who is", "tell me about", "information about",
            "details for", "info for", "details about", "info about"
        ]
        if any(pattern in message_lower for pattern in vendor_detail_patterns):
            return {"type": "vendor_detail_query", "confidence": 0.9}
        
        # Vendor status keywords (must include status/progress keywords, not just "vendor")
        if any(word in message_lower for word in ["status", "progress", "complete", "onboarding"]):
            if any(word in message_lower for word in ["vendor", "what's", "what is", "check", "show"]):
                return {"type": "vendor_status", "confidence": 0.85}
        
        # Validation keywords (individual form validation)
        if any(word in message_lower for word in ["validation", "error", "mismatch", "incorrect", "fix", "correct"]):
            return {"type": "validation_help", "confidence": 0.8}
        
        # Document keywords
        if any(word in message_lower for word in ["document", "pdf", "upload", "parse", "extract"]):
            return {"type": "document_help", "confidence": 0.8}
        
        # Communication/Email keywords
        if any(word in message_lower for word in ["email", "send", "follow-up", "followup", "communication", "message"]):
            return {"type": "communication_help", "confidence": 0.8}
        
        # Insights/Analytics keywords
        if any(word in message_lower for word in ["insights", "metrics", "analytics", "statistics", "dashboard", "report"]):
            return {"type": "insights_query", "confidence": 0.8}
        
        # Default to general
        return {"type": "general_question", "confidence": 0.5}
    
    def _extract_vendor_identifier(self, message: str) -> Dict[str, Optional[str]]:
        """
        Extract vendor identifier (ID, email, or name) from message
        
        Returns:
            Dict with vendor_id, email, and name (any of which may be None)
        """
        import re
        
        result = {"vendor_id": None, "email": None, "name": None}
        
        # Try to extract vendor ID from message (e.g., "vendor-123", "vendor vendor-123")
        vendor_id_pattern = r'\b(vendor-[\w-]+|vendor_id[:\s]+([\w-]+))\b'
        matches = re.findall(vendor_id_pattern, message, re.IGNORECASE)
        if matches:
            # Extract the actual ID (second group if available, else first)
            for match in matches:
                if match[1]:  # Has vendor_id: prefix
                    result["vendor_id"] = match[1]
                else:
                    result["vendor_id"] = match[0]
                if result["vendor_id"]:
                    break
        
        # Try to find email in message
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, message, re.IGNORECASE)
        if emails:
            result["email"] = emails[0]
        
        # Try to extract vendor name (look for text after "of", "about", "for", "is")
        # This is a simple heuristic - actual name matching will be done async
        name_patterns = [
            r'(?:details of|details about|info about|info for|who is|tell me about|information about)\s+([A-Za-z0-9\s@._-]+?)(?:\s|$|\(|,|\.)',
            r'(?:show me|more details|details)\s+(?:of|for|about)\s+([A-Za-z0-9\s@._-]+?)(?:\s|$|\(|,|\.)'
        ]
        for pattern in name_patterns:
            matches = re.findall(pattern, message, re.IGNORECASE)
            if matches:
                potential_name = matches[0].strip()
                # If it's not an email and not a vendor ID, treat as name
                if "@" not in potential_name and not potential_name.startswith("vendor-"):
                    result["name"] = potential_name
                    break
        
        return result
    
    def _extract_vendor_id(self, message: str, user_id: Optional[str], context: Optional[Dict[str, Any]]) -> Optional[str]:
        """
        Extract vendor ID from message, context, or user_id
        
        Returns:
            Vendor ID if found, None otherwise
        """
        # Check context first
        vendor_id = context.get("vendor_id") if context else None
        if vendor_id:
            return vendor_id
        
        # Extract identifiers from message
        identifiers = self._extract_vendor_identifier(message)
        if identifiers["vendor_id"]:
            return identifiers["vendor_id"]
        
        # Try user_id
        if user_id:
            return user_id
        
        # Return None - caller should check email/name separately
        return None
    
    async def _handle_vendor_detail_query(
        self,
        message: str,
        user_id: Optional[str],
        context: Optional[Dict[str, Any]]
    ) -> str:
        """
        Handle vendor detail queries (e.g., "show me details of X", "who is X")
        
        Retrieves comprehensive vendor information including:
        - Basic vendor info
        - Validation results with confidence scores
        - Document quality assessment
        - Form submission data
        """
        try:
            # Extract vendor identifier from message
            identifiers = self._extract_vendor_identifier(message)
            vendor_id = identifiers.get("vendor_id")
            email = identifiers.get("email")
            name = identifiers.get("name")
            
            # Try to find vendor by ID, email, or name
            vendor = None
            found_vendor_id = None
            
            if vendor_id:
                vendor = await self.query_vendor_by_id(vendor_id)
                if vendor:
                    found_vendor_id = vendor_id
            elif email:
                vendor = await self.query_vendor_by_email(email)
                if vendor:
                    found_vendor_id = vendor.get("id")
            elif name:
                # Try to find vendor by name (partial match)
                from app.services.cosmos_service import get_cosmos_service
                cosmos = await get_cosmos_service()
                
                query = "SELECT * FROM c WHERE CONTAINS(LOWER(c.vendor_name), LOWER(@name))"
                params = [{"name": "@name", "value": name}]
                
                vendors = await cosmos.query_items(
                    container_name=settings.COSMOS_CONTAINER_Vendordetails,
                    query=query,
                    parameters=params,
                    max_items=5
                )
                
                if vendors:
                    vendor = vendors[0]
                    found_vendor_id = vendor.get("id")
            
            if not vendor or not found_vendor_id:
                return f"I couldn't find a vendor matching '{name or email or 'your query'}'. Please check the vendor name, email, or ID and try again."
            
            # Get comprehensive vendor data
            comprehensive_data = await self.get_comprehensive_vendor_data(found_vendor_id)
            
            if not comprehensive_data:
                return f"I found vendor '{vendor.get('vendor_name', 'Unknown')}' but couldn't retrieve detailed information. Please try again later."
            
            # Format comprehensive response
            vendor_info = comprehensive_data["vendor"]
            validation_results = comprehensive_data["validation_results"]
            form_data = comprehensive_data["form_data"]
            overall_confidence = comprehensive_data["overall_confidence"]
            overall_confidence_level = comprehensive_data["overall_confidence_level"]
            
            response_parts = []
            
            # Basic vendor info
            response_parts.append(f"**Vendor Details:**")
            response_parts.append(f"- **Name:** {vendor_info.get('vendor_name', 'N/A')}")
            response_parts.append(f"- **Email:** {vendor_info.get('vendor_email', 'N/A')}")
            response_parts.append(f"- **Status:** {vendor_info.get('status', 'N/A')}")
            response_parts.append(f"- **Progress:** {vendor_info.get('progress', 0)}%")
            
            # Overall confidence
            if overall_confidence > 0:
                confidence_emoji = "🟢" if overall_confidence_level == "high" else "🟡" if overall_confidence_level == "medium" else "🔴"
                response_parts.append(f"\n**Overall Confidence:** {confidence_emoji} {overall_confidence_level.upper()} ({overall_confidence:.1f}%)")
            
            # Section-by-section details
            sections = ["business", "contact", "banking", "compliance"]
            section_names = {
                "business": "Business Details",
                "contact": "Contact Details",
                "banking": "Banking & Payment",
                "compliance": "Compliance & Certifications"
            }
            
            response_parts.append(f"\n**Section Details:**")
            
            for section in sections:
                section_name = section_names.get(section, section.title())
                validation = validation_results.get(section)
                form = form_data.get(section)
                
                section_info = []
                
                # Validation status
                if validation:
                    conf = validation.get("overall_confidence", 0.0)
                    level = validation.get("confidence_level", "unknown")
                    doc_quality = validation.get("document_quality", "unknown")
                    
                    if conf is not None:
                        conf_emoji = "🟢" if level == "high" else "🟡" if level == "medium" else "🔴"
                        section_info.append(f"  - Confidence: {conf_emoji} {level.upper()} ({conf:.1f}%)")
                    
                    if doc_quality and doc_quality != "unknown":
                        quality_emoji = "✅" if doc_quality == "complete" else "⚠️" if doc_quality == "partial" else "❌"
                        section_info.append(f"  - Document Quality: {quality_emoji} {doc_quality.upper()}")
                    
                    # Document URL if available
                    doc_url = validation.get("document_url")
                    if doc_url:
                        section_info.append(f"  - Document: ✅ Uploaded")
                else:
                    section_info.append(f"  - Validation: ⏳ Not yet validated")
                
                # Form submission status
                if form:
                    section_info.append(f"  - Form: ✅ Submitted")
                else:
                    section_info.append(f"  - Form: ❌ Not submitted")
                
                if section_info:
                    response_parts.append(f"\n**{section_name}:**")
                    response_parts.extend(section_info)
            
            return "\n".join(response_parts)
            
        except Exception as e:
            logger.error(f"Error handling vendor detail query: {str(e)}")
            return f"I encountered an error while retrieving vendor details: {str(e)}. Please try again later."
    
    async def _handle_vendor_status_query(
        self,
        message: str,
        user_id: Optional[str],
        context: Optional[Dict[str, Any]]
    ) -> str:
        """
        Handle vendor status queries
        """
        vendor_id = self._extract_vendor_id(message, user_id, context)
        
        # If vendor_id not found, try email
        if not vendor_id:
            import re
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            emails = re.findall(email_pattern, message)
            if emails:
                vendor = await self.query_vendor_by_email(emails[0])
                if vendor:
                    vendor_id = vendor.get("id")
        
        if not vendor_id:
            return "I'd be happy to help check vendor status. Could you please provide the vendor ID or email?"
        
        try:
            # First, try to get vendor data directly from database
            vendor_data = await self.query_vendor_by_id(vendor_id)
            
            if not vendor_data:
                return f"I couldn't find a vendor with ID {vendor_id}. Please verify the vendor ID and try again."
            
            # Get completion status from vendor data
            status = vendor_data.get("status", "unknown")
            business_completed = vendor_data.get("business_details_completed", False)
            contact_completed = vendor_data.get("contact_details_completed", False)
            banking_completed = vendor_data.get("banking_details_completed", False)
            compliance_completed = vendor_data.get("compliance_completed", False)
            
            all_complete = (
                business_completed and
                contact_completed and
                banking_completed and
                compliance_completed
            )
            
            vendor_name = vendor_data.get("vendor_name", vendor_id)
            vendor_email = vendor_data.get("vendor_email", "N/A")
            
            # Build detailed status message
            status_parts = [f"**Vendor:** {vendor_name} ({vendor_email})"]
            status_parts.append(f"**Status:** {status}")
            
            if all_complete:
                status_parts.append("✅ **All forms completed** - Waiting for final validation")
            else:
                completed = []
                if business_completed:
                    completed.append("✅ Business details")
                if contact_completed:
                    completed.append("✅ Contact details")
                if banking_completed:
                    completed.append("✅ Banking details")
                if compliance_completed:
                    completed.append("✅ Compliance certifications")
                
                pending = []
                if not business_completed:
                    pending.append("Business details")
                if not contact_completed:
                    pending.append("Contact details")
                if not banking_completed:
                    pending.append("Banking details")
                if not compliance_completed:
                    pending.append("Compliance certifications")
                
                if completed:
                    status_parts.append(f"\n**Completed:** {', '.join(completed)}")
                if pending:
                    status_parts.append(f"\n**Pending:** {', '.join(pending)}")
            
            # Use orchestrator to update status if all complete
            if all_complete and self.orchestrator:
                try:
                    await self.orchestrator.handle_vendor_completion_check(vendor_id)
                except Exception as e:
                    logger.warning(f"Could not update vendor status via orchestrator: {str(e)}")
            
            return "\n".join(status_parts)
                
        except Exception as e:
            logger.error(f"Error checking vendor status: {str(e)}")
            return f"I encountered an error checking the vendor status: {str(e)}"
    
    async def _handle_validation_query(
        self,
        message: str,
        user_id: Optional[str],
        context: Optional[Dict[str, Any]]
    ) -> str:
        """
        Handle validation-related queries
        """
        vendor_id = context.get("vendor_id") if context else None
        if not vendor_id and user_id:
            vendor_id = user_id
        
        # Try to extract vendor_id from message
        if not vendor_id:
            import re
            # Look for vendor ID pattern or email
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            emails = re.findall(email_pattern, message)
            if emails:
                vendor = await self.query_vendor_by_email(emails[0])
                if vendor:
                    vendor_id = vendor.get("id")
        
        if vendor_id:
            try:
                # Get validation results for this vendor
                validation_results = await self.get_validation_results(vendor_id)
                
                if validation_results:
                    response_parts = [
                        f"I found validation results for vendor {vendor_id}:\n",
                        "**Validation System:** Uses fuzzy matching (85% threshold) to compare form data with extracted document data.\n"
                    ]
                    
                    # Group by section
                    sections = {}
                    for result in validation_results:
                        section = result.get("section", "unknown")
                        if section not in sections:
                            sections[section] = []
                        sections[section].append(result)
                    
                    for section, results in sections.items():
                        response_parts.append(f"\n**{section.upper()} Section:**")
                        latest_result = results[0]  # Most recent
                        validation_passed = latest_result.get("validation_passed", False)
                        has_mismatches = latest_result.get("has_mismatches", False)
                        
                        if validation_passed and not has_mismatches:
                            response_parts.append("✅ Validation passed - all data matches")
                        else:
                            issues = latest_result.get("issues", [])
                            if issues:
                                response_parts.append("❌ Validation issues found:")
                                for issue in issues[:5]:  # Limit to 5 issues
                                    response_parts.append(f"  - {issue}")
                            else:
                                response_parts.append("⚠️ Validation requires review")
                    
                    return "\n".join(response_parts)
                else:
                    return (
                        f"I couldn't find validation results for vendor {vendor_id}. "
                        "The system uses fuzzy matching (85% threshold) to compare form data with extracted document data. "
                        "If you're seeing validation errors, they typically mean there's a mismatch between what you entered and what was found in your document."
                    )
            except Exception as e:
                logger.error(f"Error querying validation results: {str(e)}")
                return f"I encountered an error checking validation results: {str(e)}"
        else:
            return (
                "I can help with validation issues. The system uses fuzzy matching (85% threshold) "
                "to compare form data with extracted document data. If you're seeing validation errors, "
                "they typically mean there's a mismatch between what you entered and what was found in your document. "
                "I can check specific validation results if you provide a vendor ID or email."
            )
    
    async def _handle_comprehensive_validation_query(
        self,
        message: str,
        user_id: Optional[str],
        context: Optional[Dict[str, Any]]
    ) -> str:
        """
        Handle comprehensive validation queries (cross-form consistency checks)
        """
        vendor_id = self._extract_vendor_id(message, user_id, context)
        
        # If vendor_id not found, try email
        if not vendor_id:
            import re
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            emails = re.findall(email_pattern, message)
            if emails:
                vendor = await self.query_vendor_by_email(emails[0])
                if vendor:
                    vendor_id = vendor.get("id")
        
        if not vendor_id:
            return (
                "I can help with comprehensive validation checks across all forms. "
                "This checks for cross-form consistency, business rules, data completeness, and quality. "
                "Please provide a vendor ID or email to run a comprehensive validation check."
            )
        
        try:
            # Get vendor data
            vendor_data = await self.query_vendor_by_id(vendor_id)
            if not vendor_data:
                return f"I couldn't find vendor data for {vendor_id}. Please verify the vendor ID."
            
            # Use ComprehensiveValidationAgent if available
            if self.comprehensive_validation:
                try:
                    logger.info(f"Running comprehensive validation for vendor {vendor_id}")
                    validation_result = await self.comprehensive_validation.validate_complete_submission(vendor_data)
                    
                    validation_passed = validation_result.get("validation_passed", False)
                    overall_confidence = validation_result.get("overall_confidence", 0.0)
                    issues = validation_result.get("issues", [])
                    
                    response_parts = [
                        f"**Comprehensive Validation Results for {vendor_data.get('vendor_name', vendor_id)}:**",
                        "",
                        f"**Status:** {'✅ PASSED' if validation_passed else '❌ FAILED'}",
                        f"**Overall Confidence:** {overall_confidence:.1%}",
                        ""
                    ]
                    
                    if issues:
                        # Group by severity
                        errors = [i for i in issues if i.get("severity") == "error"]
                        warnings = [i for i in issues if i.get("severity") == "warning"]
                        info = [i for i in issues if i.get("severity") == "info"]
                        
                        if errors:
                            response_parts.append(f"**❌ Critical Errors ({len(errors)}):**")
                            for error in errors[:5]:  # Limit to 5
                                response_parts.append(f"  - {error.get('message', 'Unknown error')}")
                        
                        if warnings:
                            response_parts.append(f"\n**⚠️ Warnings ({len(warnings)}):**")
                            for warning in warnings[:5]:  # Limit to 5
                                response_parts.append(f"  - {warning.get('message', 'Unknown warning')}")
                        
                        if info:
                            response_parts.append(f"\n**ℹ️ Info ({len(info)}):**")
                            for info_item in info[:3]:  # Limit to 3
                                response_parts.append(f"  - {info_item.get('message', 'Unknown info')}")
                        
                        if len(issues) > 13:  # If we showed less than total
                            response_parts.append(f"\n... and {len(issues) - 13} more issues")
                    else:
                        response_parts.append("✅ No issues found - all forms are consistent and complete!")
                    
                    # Add checks performed
                    checks = validation_result.get("checks_performed", {})
                    if checks:
                        response_parts.append("\n**Checks Performed:**")
                        for check_name, passed in checks.items():
                            status = "✅" if passed else "❌"
                            check_display = check_name.replace("_", " ").title()
                            response_parts.append(f"  {status} {check_display}")
                    
                    return "\n".join(response_parts)
                    
                except Exception as e:
                    logger.error(f"Error running comprehensive validation: {str(e)}")
                    return (
                        f"I encountered an error running comprehensive validation: {str(e)}. "
                        "Please try again or contact support."
                    )
            else:
                return (
                    "Comprehensive validation agent is not available. "
                    "This feature checks for cross-form consistency, business rules, completeness, and data quality. "
                    "Please ensure the ComprehensiveValidationAgent is properly initialized."
                )
                
        except Exception as e:
            logger.error(f"Error handling comprehensive validation query: {str(e)}")
            return f"I encountered an error: {str(e)}"
    
    async def _handle_otp_resend_query(
        self,
        message: str,
        user_id: Optional[str],
        context: Optional[Dict[str, Any]]
    ) -> str:
        """
        Handle OTP resend requests
        """
        vendor_id = self._extract_vendor_id(message, user_id, context)
        
        # Try to get vendor email
        vendor_email = None
        if vendor_id:
            vendor_data = await self.query_vendor_by_id(vendor_id)
            if vendor_data:
                vendor_email = vendor_data.get("vendor_email")
        
        # Try to extract email from message
        if not vendor_email:
            import re
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            emails = re.findall(email_pattern, message)
            if emails:
                vendor_email = emails[0]
        
        if not vendor_email:
            return "I can help resend OTP codes. Please provide the vendor ID or email address."
        
        try:
            if not self.authentication:
                return "Authentication agent is not available. Please contact support."
            
            result = await self.authentication.generate_and_send_otp(
                email=vendor_email,
                vendor_id=vendor_id
            )
            
            if result.get("success"):
                return f"✅ OTP has been successfully resent to {vendor_email}. The code expires in {result.get('expires_in_seconds', 0) // 60} minutes."
            else:
                return f"❌ Failed to resend OTP: {result.get('message', 'Unknown error')}"
        except Exception as e:
            logger.error(f"Error resending OTP: {str(e)}")
            return f"I encountered an error resending the OTP: {str(e)}. Please try again or contact support."
    
    async def _handle_authentication_query(
        self,
        message: str,
        user_id: Optional[str],
        context: Optional[Dict[str, Any]]
    ) -> str:
        """
        Handle authentication-related queries
        """
        return (
            "I can help with authentication and OTP (One-Time Password) issues:\n\n"
            "**Available Actions:**\n"
            "- Resend OTP codes to vendors\n"
            "- Verify OTP codes\n"
            "- Check authentication status\n\n"
            "**To resend an OTP:** Say 'Resend OTP for vendor [vendor-id]' or 'Resend OTP to [email]'\n\n"
            "**OTP Details:**\n"
            "- OTP codes are 6 digits\n"
            "- Codes expire after 10 minutes\n"
            "- Rate limiting applies (max 3 requests per 15 minutes)\n\n"
            "If you need to resend an OTP, please provide the vendor ID or email address."
        )
    
    async def _handle_communication_query(
        self,
        message: str,
        user_id: Optional[str],
        context: Optional[Dict[str, Any]]
    ) -> str:
        """
        Handle communication/email-related queries
        """
        if not self.communication:
            return "Communication agent is not available. Please contact support."
        
        return (
            "I can help with email and communication features:\n\n"
            "**Available Actions:**\n"
            "- Send follow-up emails to vendors\n"
            "- Generate draft follow-up messages\n"
            "- Check email delivery status\n"
            "- View communication history\n\n"
            "**To send a follow-up:** Provide the vendor ID and I can help generate and send a follow-up email.\n\n"
            "The Communication Agent uses AI to draft personalized follow-up messages based on vendor progress and status."
        )
    
    async def _handle_insights_query(
        self,
        message: str,
        user_id: Optional[str],
        context: Optional[Dict[str, Any]]
    ) -> str:
        """
        Handle insights/analytics queries
        """
        if not self.insights:
            return "Insights agent is not available. Please contact support."
        
        try:
            # Try to get system metrics
            metrics = await self.insights.get_system_metrics()
            
            response_parts = [
                "**System Insights & Metrics:**\n"
            ]
            
            if metrics:
                total_vendors = metrics.get("total_vendors", 0)
                active_vendors = metrics.get("active_vendors", 0)
                completed_vendors = metrics.get("completed_vendors", 0)
                
                response_parts.append(f"📊 **Total Vendors:** {total_vendors}")
                response_parts.append(f"✅ **Completed:** {completed_vendors}")
                response_parts.append(f"🔄 **Active:** {active_vendors}")
                
                if total_vendors > 0:
                    completion_rate = (completed_vendors / total_vendors) * 100
                    response_parts.append(f"📈 **Completion Rate:** {completion_rate:.1f}%")
            else:
                response_parts.append("Unable to retrieve metrics at this time.")
            
            response_parts.append("\n**Available Metrics:**")
            response_parts.append("- Vendor onboarding statistics")
            response_parts.append("- Completion rates by form section")
            response_parts.append("- Average time to completion")
            response_parts.append("- Validation success rates")
            
            return "\n".join(response_parts)
        except Exception as e:
            logger.error(f"Error getting insights: {str(e)}")
            return (
                "I can provide system insights and analytics:\n\n"
                "**Available Metrics:**\n"
                "- Vendor onboarding statistics\n"
                "- Completion rates\n"
                "- Validation success rates\n"
                "- Average processing times\n\n"
                f"Note: Unable to retrieve current metrics ({str(e)}). Please try again later."
        )
    
    async def _handle_document_query(
        self,
        message: str,
        user_id: Optional[str],
        context: Optional[Dict[str, Any]]
    ) -> str:
        """
        Handle document-related queries
        """
        vendor_id = context.get("vendor_id") if context else None
        if not vendor_id and user_id:
            vendor_id = user_id
        
        response_parts = [
            "**Document Processing System:**",
            "The system uses Azure Document Intelligence to extract data from your PDFs.",
            "Documents are processed automatically when you upload them.",
            "",
            "**Supported Formats:**",
            "- Native PDFs",
            "- Scanned images (PDF format)",
            "- Clear, readable documents work best",
            ""
        ]
        
        if vendor_id:
            try:
                # Check if vendor has submitted documents
                vendor_data = await self.query_vendor_by_id(vendor_id)
                if vendor_data:
                    # Check which sections have documents
                    sections_with_docs = []
                    if vendor_data.get("business_details_document_url"):
                        sections_with_docs.append("Business details")
                    if vendor_data.get("contact_details_document_url"):
                        sections_with_docs.append("Contact details")
                    if vendor_data.get("banking_details_document_url"):
                        sections_with_docs.append("Banking details")
                    if vendor_data.get("compliance_document_url"):
                        sections_with_docs.append("Compliance certifications")
                    
                    if sections_with_docs:
                        response_parts.append(f"**Documents submitted for:** {', '.join(sections_with_docs)}")
                    else:
                        response_parts.append("**No documents submitted yet**")
            except Exception as e:
                logger.error(f"Error checking vendor documents: {str(e)}")
        
        response_parts.append("\n**Troubleshooting:**")
        response_parts.append("- Ensure PDF is clear and readable")
        response_parts.append("- Check that all required fields are visible")
        response_parts.append("- Verify document matches the form section")
        response_parts.append("- Contact support if extraction fails repeatedly")
        
        return "\n".join(response_parts)
    
    async def _handle_invitation_query(
        self,
        message: str,
        user_id: Optional[str],
        context: Optional[Dict[str, Any]]
    ) -> str:
        """
        Handle invitation-related queries
        """
        try:
            # Extract limit from message if specified
            limit = 10
            message_lower = message.lower()
            if "all" in message_lower or "every" in message_lower:
                limit = 50
            elif "5" in message_lower or "five" in message_lower:
                limit = 5
            elif "20" in message_lower or "twenty" in message_lower:
                limit = 20
            
            # Query latest invitations
            logger.info(f"Querying for latest invitations with limit={limit}")
            invitations = await self.query_latest_invitations(limit=limit)
            
            if not invitations:
                logger.warning("No invitations found in database")
                return (
                    "I couldn't find any invitations in the system. "
                    "Invitations are sent when procurement teams create vendor onboarding requests. "
                    "If you've created vendor requests, please check:\n"
                    "- Database connection is working\n"
                    "- Vendordetails container has vendor records\n"
                    "- Vendor records have been created successfully"
                )
            
            # Format response
            response_parts = [
                f"**Latest {len(invitations)} Invitation(s) Sent:**\n"
            ]
            
            for idx, invitation in enumerate(invitations, 1):
                vendor_name = invitation.get("vendor_name", "Unknown")
                vendor_email = invitation.get("vendor_email", "N/A")
                vendor_id = invitation.get("id")
                invitation_date = invitation.get("invitation_sent_at") or invitation.get("created_at", "N/A")
                status = invitation.get("status", "unknown")
                created_by = invitation.get("created_by", "System")
                
                # Format date
                try:
                    from datetime import datetime
                    if isinstance(invitation_date, str):
                        dt = datetime.fromisoformat(invitation_date.replace('Z', '+00:00'))
                        formatted_date = dt.strftime("%Y-%m-%d %H:%M")
                    else:
                        formatted_date = str(invitation_date)
                except:
                    formatted_date = str(invitation_date)
                
                # Check token expiry
                token_expiry = invitation.get("token_expires_at")
                expiry_info = ""
                if token_expiry:
                    try:
                        from datetime import datetime
                        if isinstance(token_expiry, str):
                            exp_dt = datetime.fromisoformat(token_expiry.replace('Z', '+00:00'))
                            now = datetime.utcnow()
                            if exp_dt < now:
                                expiry_info = " (Expired)"
                            else:
                                days_left = (exp_dt - now).days
                                expiry_info = f" (Expires in {days_left} days)"
                    except:
                        pass
                
                # Get confidence scores for this vendor
                confidence_info = ""
                if vendor_id:
                    try:
                        # Get validation results for this vendor
                        validation_results = await self.get_validation_results(vendor_id)
                        
                        if validation_results:
                            # Calculate overall confidence (average across all sections)
                            confidence_scores = []
                            confidence_levels = []
                            for result in validation_results:
                                conf = result.get("overall_confidence", 0.0)
                                level = result.get("confidence_level", "unknown")
                                if conf is not None:
                                    confidence_scores.append(conf)
                                    confidence_levels.append(level)
                            
                            if confidence_scores:
                                overall_conf = sum(confidence_scores) / len(confidence_scores)
                                
                                # Determine overall confidence level
                                if overall_conf < 0.7:
                                    overall_level = "low"
                                elif overall_conf < 0.9:
                                    overall_level = "medium"
                                else:
                                    overall_level = "high"
                                
                                conf_emoji = "🟢" if overall_level == "high" else "🟡" if overall_level == "medium" else "🔴"
                                confidence_info = f"\n   - Confidence: {conf_emoji} {overall_level.upper()} ({overall_conf:.1f}%)"
                    except Exception as e:
                        logger.warning(f"Error getting confidence scores for vendor {vendor_id}: {str(e)}")
                
                response_parts.append(
                    f"{idx}. **{vendor_name}** ({vendor_email})\n"
                    f"   - Sent: {formatted_date}{expiry_info}\n"
                    f"   - Status: {status}{confidence_info}\n"
                    f"   - Created by: {created_by}"
                )
            
            return "\n".join(response_parts)
            
        except Exception as e:
            logger.error(f"Error querying invitations: {str(e)}")
        return (
                f"I encountered an error retrieving invitations: {str(e)}. "
                "Please check the database connection and try again."
        )
    
    async def _handle_general_query(
        self,
        message: str,
        user_id: Optional[str],
        context: Optional[Dict[str, Any]]
    ) -> str:
        """
        Handle general questions
        
        Attempts to extract vendor identifier and route to vendor detail handler
        before falling back to generic response
        """
        # Try to extract vendor identifier from message
        identifiers = self._extract_vendor_identifier(message)
        vendor_id = identifiers.get("vendor_id")
        email = identifiers.get("email")
        name = identifiers.get("name")
        
        # If we found a vendor identifier, try to retrieve vendor details
        if vendor_id or email or name:
            try:
                vendor = None
                found_vendor_id = None
                
                if vendor_id:
                    vendor = await self.query_vendor_by_id(vendor_id)
                    if vendor:
                        found_vendor_id = vendor_id
                elif email:
                    vendor = await self.query_vendor_by_email(email)
                    if vendor:
                        found_vendor_id = vendor.get("id")
                elif name:
                    # Try to find vendor by name (partial match)
                    from app.services.cosmos_service import get_cosmos_service
                    cosmos = await get_cosmos_service()
                    
                    query = "SELECT * FROM c WHERE CONTAINS(LOWER(c.vendor_name), LOWER(@name))"
                    params = [{"name": "@name", "value": name}]
                    
                    vendors = await cosmos.query_items(
                        container_name=settings.COSMOS_CONTAINER_Vendordetails,
                        query=query,
                        parameters=params,
                        max_items=1
                    )
                    
                    if vendors:
                        vendor = vendors[0]
                        found_vendor_id = vendor.get("id")
                
                # If vendor found, route to vendor detail handler
                if vendor and found_vendor_id:
                    return await self._handle_vendor_detail_query(message, user_id, context)
            except Exception as e:
                logger.warning(f"Error attempting vendor lookup in general query: {str(e)}")
                # Continue to generic response
        
        # Fall back to generic help message
        # Use agent's LLM to generate response
        # This leverages Agno's built-in LLM capabilities
        try:
            # Create a prompt for the agent
            prompt = f"""
            User question: {message}
            
            Context: This is a vendor onboarding system. The user is asking a general question.
            Provide a helpful, friendly response. If you need to delegate to a specialized agent,
            explain what you're doing.
            
            Available agents:
            - OrchestratorAgent: Handles vendor onboarding workflows
            - ValidationAgent: Validates vendor data
            - DocumentIntelligenceAgent: Parses documents
            - CommunicationAgent: Manages follow-up emails
            - InsightsAgent: Provides analytics
            
            Response:
            """
            
            # Use agent's run method to generate response
            # Note: This is a simplified version - in production, you'd use agent.arun()
            return (
                "I'm here to help with the vendor onboarding system. I can assist with:\n"
                "- Checking vendor onboarding status\n"
                "- Understanding validation errors\n"
                "- Document submission issues\n"
                "- System insights and metrics\n\n"
                "Could you provide more specific details about what you need help with?"
            )
        except Exception as e:
            logger.error(f"Error generating general response: {str(e)}")
            return "I'm here to help! Could you provide more details about what you need assistance with?"
    
    # Database Query Helper Methods
    
    async def query_vendor_by_id(self, vendor_id: str) -> Optional[Dict[str, Any]]:
        """
        Query vendor data by vendor ID
        
        Args:
            vendor_id: Vendor ID
            
        Returns:
            Vendor data dictionary or None
        """
        try:
            from app.services.cosmos_service import get_cosmos_service
            cosmos = await get_cosmos_service()
            
            vendor = await cosmos.read_item(
                container_name=settings.COSMOS_CONTAINER_Vendordetails,
                item_id=vendor_id
            )
            return vendor
        except Exception as e:
            logger.error(f"Error querying vendor by ID {vendor_id}: {str(e)}")
            return None
    
    async def query_vendor_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """
        Query vendor data by email
        
        Args:
            email: Vendor email address
            
        Returns:
            Vendor data dictionary or None
        """
        try:
            from app.services.cosmos_service import get_cosmos_service
            cosmos = await get_cosmos_service()
            
            query = "SELECT * FROM c WHERE c.vendor_email = @email"
            params = [{"name": "@email", "value": email}]
            
            vendors = await cosmos.query_items(
                container_name=settings.COSMOS_CONTAINER_Vendordetails,
                query=query,
                parameters=params
            )
            
            return vendors[0] if vendors else None
        except Exception as e:
            logger.error(f"Error querying vendor by email {email}: {str(e)}")
            return None
    
    async def get_comprehensive_vendor_data(self, vendor_id: str) -> Optional[Dict[str, Any]]:
        """
        Get comprehensive vendor data including validation results, confidence scores, and document info
        
        Args:
            vendor_id: Vendor ID
            
        Returns:
            Comprehensive vendor data dictionary or None if vendor not found
        """
        try:
            from app.services.cosmos_service import get_cosmos_service
            cosmos = await get_cosmos_service()
            
            # Get vendor basic info
            vendor = await cosmos.read_item(
                container_name=settings.COSMOS_CONTAINER_Vendordetails,
                item_id=vendor_id
            )
            
            if not vendor:
                return None
            
            # Get all validation results for this vendor
            validation_query = "SELECT * FROM c WHERE c.vendor_id = @vendor_id ORDER BY c.created_at DESC"
            validation_params = [{"name": "@vendor_id", "value": vendor_id}]
            
            validation_results = await cosmos.query_items(
                container_name=settings.COSMOS_CONTAINER_ValidationResults,
                query=validation_query,
                parameters=validation_params,
                max_items=20
            )
            
            # Organize validation results by section
            validation_by_section = {}
            for result in validation_results:
                section = result.get("section")
                if section:
                    # Keep the latest validation result for each section
                    if section not in validation_by_section:
                        validation_by_section[section] = result
            
            # Get form submission data from section containers
            section_containers = {
                "business": settings.COSMOS_CONTAINER_Businessdetails,
                "contact": settings.COSMOS_CONTAINER_ContactDetails,
                "banking": settings.COSMOS_CONTAINER_BankingDetails,
                "compliance": settings.COSMOS_CONTAINER_ComplianceCertifications
            }
            
            form_data_by_section = {}
            for section, container_name in section_containers.items():
                try:
                    query = "SELECT * FROM c WHERE c.vendor_id = @vendor_id ORDER BY c.created_at DESC"
                    params = [{"name": "@vendor_id", "value": vendor_id}]
                    
                    form_results = await cosmos.query_items(
                        container_name=container_name,
                        query=query,
                        parameters=params,
                        max_items=1
                    )
                    
                    if form_results:
                        form_data_by_section[section] = form_results[0]
                except Exception as e:
                    logger.warning(f"Error querying {section} form data: {str(e)}")
                    form_data_by_section[section] = None
            
            # Calculate overall confidence
            confidence_scores = []
            confidence_levels = []
            for section, validation in validation_by_section.items():
                if validation:
                    conf = validation.get("overall_confidence", 0.0)
                    level = validation.get("confidence_level", "unknown")
                    if conf is not None:
                        confidence_scores.append(conf)
                        confidence_levels.append(level)
            
            overall_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.0
            
            # Determine overall confidence level
            if overall_confidence < 0.7:
                overall_confidence_level = "low"
            elif overall_confidence < 0.9:
                overall_confidence_level = "medium"
            else:
                overall_confidence_level = "high"
            
            return {
                "vendor": vendor,
                "validation_results": validation_by_section,
                "form_data": form_data_by_section,
                "overall_confidence": overall_confidence,
                "overall_confidence_level": overall_confidence_level,
                "sections_with_validation": list(validation_by_section.keys()),
                "sections_with_form_data": [s for s, d in form_data_by_section.items() if d]
            }
            
        except Exception as e:
            logger.error(f"Error getting comprehensive vendor data for {vendor_id}: {str(e)}")
            return None
    
    async def get_validation_results(self, vendor_id: str, section: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get validation results for a vendor
        
        Args:
            vendor_id: Vendor ID
            section: Optional section filter (business, contact, banking, compliance)
            
        Returns:
            List of validation result dictionaries
        """
        try:
            from app.services.cosmos_service import get_cosmos_service
            cosmos = await get_cosmos_service()
            
            query = "SELECT * FROM c WHERE c.vendor_id = @vendor_id"
            params = [{"name": "@vendor_id", "value": vendor_id}]
            
            if section:
                query += " AND c.section = @section"
                params.append({"name": "@section", "value": section})
            
            query += " ORDER BY c.created_at DESC"
            
            results = await cosmos.query_items(
                container_name=settings.COSMOS_CONTAINER_ValidationResults,
                query=query,
                parameters=params,
                max_items=10
            )
            
            return results
        except Exception as e:
            logger.error(f"Error querying validation results for vendor {vendor_id}: {str(e)}")
            return []
    
    async def get_followup_status(self, vendor_id: str) -> List[Dict[str, Any]]:
        """
        Get follow-up email status for a vendor
        
        Args:
            vendor_id: Vendor ID
            
        Returns:
            List of follow-up dictionaries
        """
        try:
            from app.services.cosmos_service import get_cosmos_service
            cosmos = await get_cosmos_service()
            
            query = "SELECT * FROM c WHERE c.vendor_id = @vendor_id ORDER BY c.created_at DESC"
            params = [{"name": "@vendor_id", "value": vendor_id}]
            
            followups = await cosmos.query_items(
                container_name=settings.COSMOS_CONTAINER_Followups,
                query=query,
                parameters=params,
                max_items=10
            )
            
            return followups
        except Exception as e:
            logger.error(f"Error querying follow-ups for vendor {vendor_id}: {str(e)}")
            return []
    
    async def query_business_details(self, vendor_id: str) -> Optional[Dict[str, Any]]:
        """
        Query business details for a vendor
        
        Args:
            vendor_id: Vendor ID
            
        Returns:
            Business details dictionary or None
        """
        try:
            from app.services.cosmos_service import get_cosmos_service
            cosmos = await get_cosmos_service()
            
            query = "SELECT * FROM c WHERE c.vendor_id = @vendor_id ORDER BY c.created_at DESC"
            params = [{"name": "@vendor_id", "value": vendor_id}]
            
            results = await cosmos.query_items(
                container_name=settings.COSMOS_CONTAINER_Businessdetails,
                query=query,
                parameters=params,
                max_items=1
            )
            
            return results[0] if results else None
        except Exception as e:
            logger.error(f"Error querying business details for vendor {vendor_id}: {str(e)}")
            return None
    
    async def query_banking_details(self, vendor_id: str) -> Optional[Dict[str, Any]]:
        """
        Query banking details for a vendor
        
        Args:
            vendor_id: Vendor ID
            
        Returns:
            Banking details dictionary or None
        """
        try:
            from app.services.cosmos_service import get_cosmos_service
            cosmos = await get_cosmos_service()
            
            query = "SELECT * FROM c WHERE c.vendor_id = @vendor_id ORDER BY c.created_at DESC"
            params = [{"name": "@vendor_id", "value": vendor_id}]
            
            results = await cosmos.query_items(
                container_name=settings.COSMOS_CONTAINER_BankingDetails,
                query=query,
                parameters=params,
                max_items=1
            )
            
            return results[0] if results else None
        except Exception as e:
            logger.error(f"Error querying banking details for vendor {vendor_id}: {str(e)}")
            return None
    
    async def query_compliance(self, vendor_id: str) -> List[Dict[str, Any]]:
        """
        Query compliance certifications for a vendor
        
        Args:
            vendor_id: Vendor ID
            
        Returns:
            List of compliance certification dictionaries
        """
        try:
            from app.services.cosmos_service import get_cosmos_service
            cosmos = await get_cosmos_service()
            
            query = "SELECT * FROM c WHERE c.vendor_id = @vendor_id ORDER BY c.created_at DESC"
            params = [{"name": "@vendor_id", "value": vendor_id}]
            
            results = await cosmos.query_items(
                container_name=settings.COSMOS_CONTAINER_ComplianceCertifications,
                query=query,
                parameters=params
            )
            
            return results
        except Exception as e:
            logger.error(f"Error querying compliance for vendor {vendor_id}: {str(e)}")
            return []
    
    async def query_contact_details(self, vendor_id: str) -> Optional[Dict[str, Any]]:
        """
        Query contact details for a vendor
        
        Args:
            vendor_id: Vendor ID
            
        Returns:
            Contact details dictionary or None
        """
        try:
            from app.services.cosmos_service import get_cosmos_service
            cosmos = await get_cosmos_service()
            
            query = "SELECT * FROM c WHERE c.vendor_id = @vendor_id ORDER BY c.created_at DESC"
            params = [{"name": "@vendor_id", "value": vendor_id}]
            
            results = await cosmos.query_items(
                container_name=settings.COSMOS_CONTAINER_ContactDetails,
                query=query,
                parameters=params,
                max_items=1
            )
            
            return results[0] if results else None
        except Exception as e:
            logger.error(f"Error querying contact details for vendor {vendor_id}: {str(e)}")
            return None
    
    async def query_latest_invitations(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Query latest vendor invitations from Vendordetails container
        
        Args:
            limit: Maximum number of invitations to return
            
        Returns:
            List of vendor dictionaries with invitation details
        """
        try:
            from app.services.cosmos_service import get_cosmos_service
            cosmos = await get_cosmos_service()
            
            logger.info(f"Querying Cosmos DB container: {settings.COSMOS_CONTAINER_Vendordetails}")
            
            # Query for all vendors (every vendor request is an invitation)
            # Don't use ORDER BY in query - Cosmos DB may require indexed fields
            # We'll sort in Python instead
            # Cosmos DB SQL API query
            query = "SELECT * FROM c"
            
            logger.info(f"Executing query: {query}")
            
            invitations = await cosmos.query_items(
                container_name=settings.COSMOS_CONTAINER_Vendordetails,
                query=query,
                parameters=None,
                max_items=limit * 3  # Get more to filter and sort
            )
            
            logger.info(f"Query returned {len(invitations)} vendors from database")
            
            if not invitations:
                logger.warning(f"No vendors found in container {settings.COSMOS_CONTAINER_Vendordetails}")
                return []
            
            # Filter and sort: prioritize vendors with invitation_sent_at, then by created_at
            # Every vendor request represents an invitation, so include all non-deleted vendors
            filtered_invitations = []
            for vendor in invitations:
                status = vendor.get("status", "")
                # Exclude deleted vendors
                if status != "deleted":
                    filtered_invitations.append(vendor)
                    logger.debug(f"Including vendor: {vendor.get('vendor_name', 'Unknown')} (status: {status})")
            
            logger.info(f"After filtering deleted vendors: {len(filtered_invitations)} invitations")
            
            # Sort by invitation_sent_at if available, else created_at
            filtered_invitations.sort(
                key=lambda x: (
                    x.get("invitation_sent_at") or x.get("created_at") or "",
                ),
                reverse=True
            )
            
            # Limit results
            result = filtered_invitations[:limit]
            logger.info(f"Returning {len(result)} latest invitations")
            return result
            
        except Exception as e:
            logger.error(f"Error querying latest invitations: {str(e)}")
            # Log full exception for debugging
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            
            # Fallback: Try simpler query without ORDER BY
            try:
                logger.info("Attempting fallback query for invitations (no ORDER BY)")
                from app.services.cosmos_service import get_cosmos_service
                cosmos = await get_cosmos_service()
                
                # Simple query - get all vendors, sort in Python
                fallback_query = "SELECT * FROM c"
                
                all_vendors = await cosmos.query_items(
                    container_name=settings.COSMOS_CONTAINER_Vendordetails,
                    query=fallback_query,
                    parameters=None,
                    max_items=limit * 3
                )
                
                logger.info(f"Fallback query found {len(all_vendors)} vendors")
                
                # Filter and sort in Python
                filtered = [v for v in all_vendors if v.get("status") != "deleted"]
                filtered.sort(
                    key=lambda x: (x.get("invitation_sent_at") or x.get("created_at") or ""),
                    reverse=True
                )
                return filtered[:limit]
                
            except Exception as fallback_error:
                logger.error(f"Fallback query also failed: {str(fallback_error)}")
                import traceback
                logger.error(f"Fallback traceback: {traceback.format_exc()}")
                return []


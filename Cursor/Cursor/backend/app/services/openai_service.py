"""
Azure OpenAI Service
LLM-powered follow-up email generation with guardrails
"""

from openai import AsyncAzureOpenAI
from typing import Dict, Any, Optional
import json
import logging
import re

from app.core.config import settings
from app.core.exceptions import LLMGuardrailViolation

logger = logging.getLogger(__name__)


class OpenAIService:
    """
    Wrapper for Azure OpenAI with LLM guardrails
    """
    
    def __init__(self):
        self.endpoint = settings.AZURE_OPENAI_ENDPOINT
        self.api_key = settings.AZURE_OPENAI_KEY
        self.deployment = settings.AZURE_OPENAI_DEPLOYMENT_GPT4
        self.api_version = settings.AZURE_OPENAI_API_VERSION
        self.client: Optional[AsyncAzureOpenAI] = None
        
        # Guardrail settings
        self.max_tokens = settings.LLM_MAX_TOKENS
        self.temperature = settings.LLM_TEMPERATURE
        self.confidence_threshold = settings.LLM_AUTO_SEND_CONFIDENCE_THRESHOLD
    
    async def initialize(self):
        """Initialize Azure OpenAI client"""
        if not self.client:
            try:
                # Initialize without proxies to avoid httpx compatibility issues
                self.client = AsyncAzureOpenAI(
                    api_key=self.api_key,
                    api_version=self.api_version,
                    azure_endpoint=self.endpoint,
                    # Explicitly avoid passing proxies to prevent httpx errors
                    http_client=None  # Let OpenAI create its own httpx client
                )
                logger.info("Azure OpenAI client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Azure OpenAI client: {str(e)}")
                # Don't raise - allow service to be used without OpenAI if needed
                logger.warning("OpenAI service will not be available. Follow-up emails will be skipped.")
    
    async def generate_followup_email(
        self,
        vendor_name: str,
        vendor_email: str,
        issue_type: str,
        validation_issues: list[str],
        missing_fields: list[str] = None,
        incorrect_fields: list[str] = None
    ) -> Dict[str, Any]:
        """
        Generate context-aware follow-up email using Azure OpenAI
        With strict guardrails to prevent hallucination
        
        Args:
            vendor_name: Vendor company name
            vendor_email: Vendor email
            issue_type: Type of issue (missing_data, incorrect_data, etc.)
            validation_issues: List of specific issues found
            missing_fields: Fields that are missing
            incorrect_fields: Fields with incorrect data
        
        Returns:
            Dict with subject, body, confidence_score, requires_review
        """
        try:
            if not self.client:
                await self.initialize()
            
            # If client initialization failed, return a default email
            if not self.client:
                logger.warning("OpenAI client not available, returning default follow-up email")
                return {
                    "subject": f"Action Required: Complete Your Vendor Onboarding - {vendor_name}",
                    "body": f"Dear {vendor_name},\n\nWe noticed some missing or incomplete information in your vendor onboarding submission. Please review and complete the following:\n\n" + "\n".join(f"- {issue}" for issue in validation_issues) + "\n\nPlease log in to complete your onboarding.\n\nBest regards,\nProcurement Team",
                    "confidence_score": 0.5,
                    "requires_review": True,
                    "token_usage": {},
                    "hallucination_detected": False,
                    "forbidden_patterns_found": [],
                    "llm_model": "default_template"
                }
            
            # Build sanitized context (NO sensitive data)
            context = {
                "vendor_name": vendor_name,
                "issue_type": issue_type,
                "validation_issues": validation_issues or [],
                "missing_fields": missing_fields or [],
                "incorrect_fields": incorrect_fields or []
            }
            
            # Strict system prompt with guardrails
            system_prompt = """You are a professional procurement assistant. Generate a polite, clear follow-up email to a vendor.

CRITICAL RULES:
- NEVER invent bank account numbers, license numbers, tax IDs, or any sensitive data
- ONLY reference facts from the provided context object
- If you cannot determine a fact, write [NEEDS_HUMAN_REVIEW]
- Do NOT include specific numbers unless they appear in context
- Maintain a professional, friendly tone
- Keep the email under 150 words
- Focus on what the vendor needs to do next

Output must be valid JSON with this exact structure:
{
  "subject": "email subject line",
  "body": "email body as plain text",
  "confidence_score": 0.0 to 1.0,
  "requires_review": true or false
}

If you're uncertain about any information, set requires_review to true and confidence_score below 0.85."""
            
            user_prompt = f"""Generate a follow-up email for the vendor based on this context:

Vendor Name: {vendor_name}
Issue Type: {issue_type}
Validation Issues: {', '.join(validation_issues) if validation_issues else 'None specified'}
Missing Fields: {', '.join(missing_fields) if missing_fields else 'None'}
Incorrect Fields: {', '.join(incorrect_fields) if incorrect_fields else 'None'}

Generate a polite email asking them to address these issues."""
            
            # Call Azure OpenAI
            response = await self.client.chat.completions.create(
                model=self.deployment,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                response_format={"type": "json_object"}
            )
            
            # Parse JSON response
            content = response.choices[0].message.content
            email_draft = json.loads(content)
            
            # Track token usage
            token_usage = {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens
            }
            
            logger.info(f"LLM follow-up generated. Tokens used: {token_usage['total_tokens']}")
            
            # Apply guardrails
            guardrail_result = self._apply_guardrails(email_draft)
            
            email_draft.update({
                "token_usage": token_usage,
                "hallucination_detected": guardrail_result["hallucination_detected"],
                "forbidden_patterns_found": guardrail_result["forbidden_patterns"],
                "llm_model": self.deployment
            })
            
            # Force review if guardrails violated
            if guardrail_result["hallucination_detected"]:
                email_draft["requires_review"] = True
                email_draft["confidence_score"] = min(email_draft.get("confidence_score", 0.5), 0.5)
            
            return email_draft
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {str(e)}")
            raise LLMGuardrailViolation("LLM returned invalid JSON")
        except Exception as e:
            logger.error(f"LLM follow-up generation failed: {str(e)}")
            raise
    
    def _apply_guardrails(self, email_draft: Dict[str, Any]) -> Dict[str, bool]:
        """
        Apply guardrails to detect hallucinated sensitive data
        
        Args:
            email_draft: Generated email content
        
        Returns:
            Dict with hallucination_detected flag and patterns found
        """
        body = email_draft.get("body", "")
        
        # Forbidden patterns that might indicate hallucinated data
        forbidden_patterns = {
            "account_number": r'\b\d{10,18}\b',  # Bank account numbers
            "iban": r'\b[A-Z]{2}\d{2}[A-Z0-9]{1,30}\b',  # IBAN-like
            "swift": r'\b[A-Z]{4}[A-Z]{2}[A-Z0-9]{2}([A-Z0-9]{3})?\b',  # SWIFT codes
            "ssn": r'\b\d{3}-\d{2}-\d{4}\b',  # SSN-like
            "license": r'\b[A-Z]{2}\d{6,}\b',  # License numbers
            "credit_card": r'\b\d{4}[\s\-]?\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b'  # Credit cards
        }
        
        patterns_found = []
        for pattern_name, pattern_regex in forbidden_patterns.items():
            if re.search(pattern_regex, body):
                patterns_found.append(pattern_name)
                logger.warning(f"Potential hallucination detected: {pattern_name}")
        
        return {
            "hallucination_detected": len(patterns_found) > 0,
            "forbidden_patterns": patterns_found
        }
    
    async def send_email(
        self,
        recipient_email: str,
        subject: str,
        body: str
    ) -> Dict[str, Any]:
        """
        Send email using EmailService (SMTP)
        
        Args:
            recipient_email: Recipient email
            subject: Email subject
            body: Email body (HTML)
        
        Returns:
            Email send result
        """
        try:
            from app.services.email_service import get_email_service
            
            email_service = await get_email_service()
            
            # Use EmailService to send the email
            result = await email_service.send_followup_email(
                vendor_email=recipient_email,
                vendor_name="",  # Not needed for follow-up emails
                subject=subject,
                body=body
            )
            
            logger.info(f"Follow-up email sent to {recipient_email}")
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to send follow-up email: {str(e)}")
            raise


# Singleton instance
_openai_service: Optional[OpenAIService] = None


async def get_openai_service() -> OpenAIService:
    """Dependency injection for OpenAI service"""
    global _openai_service
    if _openai_service is None:
        _openai_service = OpenAIService()
        await _openai_service.initialize()
    return _openai_service


from typing import Optional


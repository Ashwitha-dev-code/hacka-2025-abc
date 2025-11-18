"""
Unit Tests for LLM Guardrails
Critical tests for preventing hallucination
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from app.agents.communication import CommunicationAgent
from app.services.openai_service import OpenAIService


@pytest.mark.asyncio
async def test_guardrails_detect_hallucinated_account_number():
    """
    Test guardrails catch hallucinated bank account numbers
    CRITICAL TEST - Must pass for production safety
    """
    service = OpenAIService()
    
    # Mock LLM response with hallucinated account number
    email_draft = {
        "subject": "Update Your Banking Info",
        "body": "Please verify your account number 1234567890123 is correct...",
        "confidence_score": 0.95,
        "requires_review": False
    }
    
    # Apply guardrails
    result = service._apply_guardrails(email_draft)
    
    # Should detect account number pattern
    assert result["hallucination_detected"] is True
    assert "account_number" in result["forbidden_patterns"]


@pytest.mark.asyncio
async def test_guardrails_detect_iban():
    """Test guardrails catch IBAN-like patterns"""
    service = OpenAIService()
    
    email_draft = {
        "body": "Your IBAN GB82WEST12345698765432 needs updating..."
    }
    
    result = service._apply_guardrails(email_draft)
    
    assert result["hallucination_detected"] is True
    assert "iban" in result["forbidden_patterns"]


@pytest.mark.asyncio
async def test_guardrails_detect_swift_code():
    """Test guardrails catch SWIFT codes"""
    service = OpenAIService()
    
    email_draft = {
        "body": "Please confirm your SWIFT code HDFCINBBXXX..."
    }
    
    result = service._apply_guardrails(email_draft)
    
    assert result["hallucination_detected"] is True
    assert "swift" in result["forbidden_patterns"]


@pytest.mark.asyncio
async def test_guardrails_allow_safe_content():
    """Test guardrails don't flag safe content"""
    service = OpenAIService()
    
    email_draft = {
        "subject": "Complete Your Business Details",
        "body": """Dear ABC Corp,

We noticed your business details form is incomplete.
Please log in and complete the following sections:
- Business Address
- Number of Employees

Thank you for your cooperation.

Best regards,
Procurement Team""",
        "confidence_score": 0.93
    }
    
    result = service._apply_guardrails(email_draft)
    
    # Should NOT detect any issues
    assert result["hallucination_detected"] is False
    assert len(result["forbidden_patterns"]) == 0


@pytest.mark.asyncio
async def test_low_confidence_requires_review():
    """Test that low confidence emails are flagged for review"""
    
    with patch('app.services.openai_service.AsyncAzureOpenAI') as mock_openai:
        
        # Mock low confidence response
        mock_response = MagicMock()
        mock_response.choices = [
            MagicMock(
                message=MagicMock(
                    content='{"subject": "Test", "body": "Test content", "confidence_score": 0.7, "requires_review": true}'
                )
            )
        ]
        mock_response.usage = MagicMock(
            prompt_tokens=100,
            completion_tokens=50,
            total_tokens=150
        )
        
        mock_client = AsyncMock()
        mock_client.chat = AsyncMock()
        mock_client.chat.completions = AsyncMock()
        mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
        mock_openai.return_value = mock_client
        
        service = OpenAIService()
        await service.initialize()
        
        result = await service.generate_followup_email(
            vendor_name="Test Corp",
            vendor_email="test@example.com",
            issue_type="missing_data",
            validation_issues=["business_address"],
            missing_fields=["business_address"]
        )
        
        # Low confidence should trigger review
        assert result["confidence_score"] < 0.85
        assert result["requires_review"] is True


@pytest.mark.asyncio
async def test_communication_agent_auto_send_vs_draft():
    """
    Test CommunicationAgent decides between auto-send and draft
    """
    agent = CommunicationAgent()
    
    with patch('app.agents.communication.get_cosmos_service') as mock_cosmos, \
         patch('app.agents.communication.get_openai_service') as mock_openai, \
         patch('app.agents.communication.get_email_service') as mock_email:
        
        # Mock Cosmos
        mock_cosmos_instance = AsyncMock()
        mock_cosmos_instance.read_item = AsyncMock(return_value={
            "id": "vendor-123",
            "vendor_name": "Test Corp",
            "vendor_email": "test@vendor.com",
            "follow_ups_count": 0
        })
        mock_cosmos_instance.upsert_item = AsyncMock()
        mock_cosmos_instance.create_item = AsyncMock()
        mock_cosmos.return_value = mock_cosmos_instance
        
        # Mock OpenAI with HIGH confidence (should auto-send)
        mock_openai_instance = AsyncMock()
        mock_openai_instance.generate_followup_email = AsyncMock(return_value={
            "subject": "Complete Your Details",
            "body": "Safe content without sensitive data",
            "confidence_score": 0.92,
            "requires_review": False,
            "hallucination_detected": False,
            "forbidden_patterns_found": [],
            "llm_model": "gpt-4o-mini",
            "token_usage": {"total": 150}
        })
        mock_openai.return_value = mock_openai_instance
        
        # Mock Email
        mock_email_instance = AsyncMock()
        mock_email_instance.send_followup_email = AsyncMock(return_value={
            "message_id": "email-456"
        })
        mock_email.return_value = mock_email_instance
        
        # Execute
        result = await agent.trigger_followup(
            vendor_id="vendor-123",
            issue_type="missing_data",
            validation_issues=["business_address"]
        )
        
        # Should auto-send (confidence ≥0.85)
        assert result["auto_sent"] is True
        assert result["status"] == "sent"
        mock_email_instance.send_followup_email.assert_called_once()


@pytest.mark.asyncio
async def test_communication_agent_draft_for_low_confidence():
    """
    Test CommunicationAgent creates draft for low confidence
    """
    agent = CommunicationAgent()
    
    with patch('app.agents.communication.get_cosmos_service') as mock_cosmos, \
         patch('app.agents.communication.get_openai_service') as mock_openai:
        
        mock_cosmos_instance = AsyncMock()
        mock_cosmos_instance.read_item = AsyncMock(return_value={
            "id": "vendor-123",
            "vendor_name": "Test Corp",
            "vendor_email": "test@vendor.com",
            "follow_ups_count": 0
        })
        mock_cosmos_instance.upsert_item = AsyncMock()
        mock_cosmos_instance.create_item = AsyncMock()
        mock_cosmos.return_value = mock_cosmos_instance
        
        # Mock OpenAI with LOW confidence (should save as draft)
        mock_openai_instance = AsyncMock()
        mock_openai_instance.generate_followup_email = AsyncMock(return_value={
            "subject": "Complete Your Details",
            "body": "Content",
            "confidence_score": 0.65,  # Below threshold
            "requires_review": True,
            "hallucination_detected": False,
            "forbidden_patterns_found": []
        })
        mock_openai.return_value = mock_openai_instance
        
        # Execute
        result = await agent.trigger_followup(
            vendor_id="vendor-123",
            issue_type="missing_data",
            validation_issues=["business_address"]
        )
        
        # Should save as draft (confidence <0.85)
        assert result["auto_sent"] is False
        assert result["status"] == "draft_pending_review"
        assert result["requires_review"] is True


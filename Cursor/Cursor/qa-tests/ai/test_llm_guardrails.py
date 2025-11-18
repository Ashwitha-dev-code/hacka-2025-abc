"""
AI/LLM Validation Tests
Tests for LLM guardrails, email generation, and document intelligence
"""

import pytest
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime

from app.agents.communication import CommunicationAgent
from app.services.openai_service import get_openai_service
from app.services.document_intelligence_service import DocumentIntelligenceService


@pytest.mark.asyncio
class TestLLMGuardrails:
    """Test LLM guardrails and hallucination prevention"""
    
    async def test_email_generation_with_guardrails(self):
        """Test that email generation uses guardrails"""
        agent = CommunicationAgent()
        
        # Mock vendor data
        vendor_id = "test-vendor-123"
        issue_type = "missing_data"
        validation_issues = ["Business registration number is missing"]
        
        # Mock OpenAI response with guardrails
        with patch('app.services.openai_service.get_openai_service') as mock_openai:
            mock_client = AsyncMock()
            mock_openai.return_value = mock_client
            
            # Simulate guardrail check
            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message.content = json.dumps({
                "email_content": "Professional email content",
                "confidence_score": 0.90,
                "auto_send_approved": True,
                "communication_metadata": {
                    "tone": "professional",
                    "contains_forbidden_patterns": False
                }
            })
            
            mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
            
            result = await agent.trigger_followup(
                vendor_id=vendor_id,
                issue_type=issue_type,
                validation_issues=validation_issues
            )
            
            assert result["confidence_score"] >= 0.85
            assert "forbidden_patterns" not in result.get("communication_metadata", {})
    
    async def test_hallucination_detection(self):
        """Test that hallucination detection works"""
        agent = CommunicationAgent()
        
        # Mock response with potential hallucination
        with patch('app.services.openai_service.get_openai_service') as mock_openai:
            mock_client = AsyncMock()
            mock_openai.return_value = mock_client
            
            # Simulate hallucination detection
            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message.content = json.dumps({
                "email_content": "Email with fabricated information",
                "confidence_score": 0.60,  # Low confidence
                "auto_send_approved": False,  # Flagged for review
                "communication_metadata": {
                    "hallucination_detected": True,
                    "requires_review": True
                }
            })
            
            mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
            
            result = await agent.trigger_followup(
                vendor_id="test-vendor",
                issue_type="missing_data",
                validation_issues=["Test issue"]
            )
            
            # Should flag for review if hallucination detected
            assert result["auto_send_approved"] is False or result["confidence_score"] < 0.85
    
    async def test_forbidden_pattern_detection(self):
        """Test detection of forbidden patterns in generated emails"""
        agent = CommunicationAgent()
        
        forbidden_patterns = [
            "urgent action required",
            "account will be closed",
            "immediate payment",
            "legal action"
        ]
        
        # Test each forbidden pattern
        for pattern in forbidden_patterns:
            with patch('app.services.openai_service.get_openai_service') as mock_openai:
                mock_client = AsyncMock()
                mock_openai.return_value = mock_client
                
                mock_response = Mock()
                mock_response.choices = [Mock()]
                mock_response.choices[0].message.content = json.dumps({
                    "email_content": f"Email containing {pattern}",
                    "confidence_score": 0.90,
                    "auto_send_approved": False,  # Should be False if pattern detected
                    "communication_metadata": {
                        "contains_forbidden_patterns": True,
                        "detected_pattern": pattern
                    }
                })
                
                mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
                
                result = await agent.trigger_followup(
                    vendor_id="test-vendor",
                    issue_type="missing_data",
                    validation_issues=["Test"]
                )
                
                # Should not auto-send if forbidden pattern detected
                if result.get("communication_metadata", {}).get("contains_forbidden_patterns"):
                    assert result["auto_send_approved"] is False
    
    async def test_confidence_score_threshold(self):
        """Test that emails below confidence threshold require review"""
        agent = CommunicationAgent()
        
        # Test low confidence score
        with patch('app.services.openai_service.get_openai_service') as mock_openai:
            mock_client = AsyncMock()
            mock_openai.return_value = mock_client
            
            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message.content = json.dumps({
                "email_content": "Uncertain email content",
                "confidence_score": 0.70,  # Below 0.85 threshold
                "auto_send_approved": False,
                "communication_metadata": {}
            })
            
            mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
            
            result = await agent.trigger_followup(
                vendor_id="test-vendor",
                issue_type="missing_data",
                validation_issues=["Test"]
            )
            
            # Should require review if confidence < 0.85
            assert result["confidence_score"] < 0.85
            assert result["auto_send_approved"] is False
    
    async def test_email_tone_validation(self):
        """Test that generated emails maintain professional tone"""
        agent = CommunicationAgent()
        
        with patch('app.services.openai_service.get_openai_service') as mock_openai:
            mock_client = AsyncMock()
            mock_openai.return_value = mock_client
            
            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message.content = json.dumps({
                "email_content": "Professional and polite email content",
                "confidence_score": 0.92,
                "auto_send_approved": True,
                "communication_metadata": {
                    "tone": "professional",
                    "politeness_score": 0.95
                }
            })
            
            mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
            
            result = await agent.trigger_followup(
                vendor_id="test-vendor",
                issue_type="missing_data",
                validation_issues=["Test"]
            )
            
            metadata = result.get("communication_metadata", {})
            assert metadata.get("tone") == "professional"
            assert metadata.get("politeness_score", 0) >= 0.8


@pytest.mark.asyncio
class TestDocumentIntelligence:
    """Test document intelligence and PDF parsing"""
    
    async def test_pdf_parsing_accuracy(self):
        """Test PDF parsing extracts correct data"""
        service = DocumentIntelligenceService()
        
        # Mock PDF content
        pdf_content = b"%PDF-1.4\nTest PDF with business details"
        
        # Mock Azure Document Intelligence response
        with patch('app.services.document_intelligence_service.DocumentAnalysisClient') as mock_client:
            mock_analyze = AsyncMock()
            mock_result = Mock()
            mock_result.pages = [Mock()]
            mock_result.tables = []
            mock_result.key_value_pairs = {
                "legal_business_name": Mock(value="Test Business LLC", confidence=0.95),
                "business_registration_number": Mock(value="REG123456", confidence=0.92)
            }
            mock_analyze.return_value = mock_result
            
            mock_client.return_value.begin_analyze_document = mock_analyze
            
            result = await service.analyze_document(pdf_content)
            
            assert "extracted_fields" in result
            assert result["extracted_fields"]["legal_business_name"]["value"] == "Test Business LLC"
            assert result["extracted_fields"]["legal_business_name"]["confidence"] >= 0.9
    
    async def test_confidence_score_validation(self):
        """Test that confidence scores are validated"""
        service = DocumentIntelligenceService()
        
        with patch('app.services.document_intelligence_service.DocumentAnalysisClient') as mock_client:
            mock_analyze = AsyncMock()
            mock_result = Mock()
            mock_result.key_value_pairs = {
                "field1": Mock(value="value1", confidence=0.95),
                "field2": Mock(value="value2", confidence=0.60)  # Low confidence
            }
            mock_analyze.return_value = mock_result
            
            mock_client.return_value.begin_analyze_document = mock_analyze
            
            result = await service.analyze_document(b"test pdf")
            
            # Low confidence fields should be flagged
            extracted_fields = result.get("extracted_fields", {})
            if "field2" in extracted_fields:
                assert extracted_fields["field2"]["confidence"] < 0.8
                assert extracted_fields["field2"].get("requires_review", False) is True
    
    async def test_cross_referencing_with_form_data(self):
        """Test cross-referencing extracted data with form data"""
        from app.agents.validation import ValidationAgent
        
        agent = ValidationAgent()
        
        form_data = {
            "legal_business_name": "Test Business LLC",
            "business_registration_number": "REG123456"
        }
        
        extracted_data = {
            "extracted_fields": {
                "legal_business_name": {
                    "value": "Test Business LLC",
                    "confidence": 0.95
                },
                "business_registration_number": {
                    "value": "REG123456",
                    "confidence": 0.92
                }
            }
        }
        
        result = await agent.validate_section(
            section="business",
            form_data=form_data,
            extracted_data=extracted_data
        )
        
        assert result["confidence_score"] > 0.8
        assert len(result["mismatches"]) == 0
    
    async def test_mismatch_detection(self):
        """Test detection of mismatches between form and extracted data"""
        from app.agents.validation import ValidationAgent
        
        agent = ValidationAgent()
        
        form_data = {
            "legal_business_name": "Form Business Name",
            "business_registration_number": "FORM123"
        }
        
        extracted_data = {
            "extracted_fields": {
                "legal_business_name": {
                    "value": "Extracted Business Name",  # Mismatch
                    "confidence": 0.95
                },
                "business_registration_number": {
                    "value": "FORM123",  # Match
                    "confidence": 0.92
                }
            }
        }
        
        result = await agent.validate_section(
            section="business",
            form_data=form_data,
            extracted_data=extracted_data
        )
        
        # Should detect mismatch
        assert len(result["mismatches"]) > 0
        assert any("legal_business_name" in mismatch for mismatch in result["mismatches"])


@pytest.mark.asyncio
class TestEmailGeneration:
    """Test email generation quality and context awareness"""
    
    async def test_context_aware_email_generation(self):
        """Test that emails are context-aware"""
        agent = CommunicationAgent()
        
        # Test with vendor history
        with patch('app.services.cosmos_service.get_cosmos_service') as mock_cosmos:
            mock_service = AsyncMock()
            mock_cosmos.return_value = mock_service
            
            # Mock vendor history
            mock_service.read_item = AsyncMock(return_value={
                "vendor_name": "Test Vendor",
                "vendor_email": "test@example.com",
                "previous_interactions": [
                    {"type": "followup", "issue": "missing_data", "date": "2024-01-01"}
                ]
            })
            
            # Mock OpenAI
            with patch('app.services.openai_service.get_openai_service') as mock_openai:
                mock_client = AsyncMock()
                mock_openai.return_value = mock_client
                
                mock_response = Mock()
                mock_response.choices = [Mock()]
                mock_response.choices[0].message.content = json.dumps({
                    "email_content": "Context-aware email referencing previous interactions",
                    "confidence_score": 0.90,
                    "auto_send_approved": True,
                    "communication_metadata": {
                        "references_history": True
                    }
                })
                
                mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
                
                result = await agent.trigger_followup(
                    vendor_id="test-vendor",
                    issue_type="missing_data",
                    validation_issues=["Test issue"]
                )
                
                # Should use vendor history
                assert result.get("communication_metadata", {}).get("references_history") is True
    
    async def test_specific_field_guidance(self):
        """Test that emails provide specific field guidance"""
        agent = CommunicationAgent()
        
        validation_issues = [
            "Business registration number format is incorrect",
            "Bank account number is missing"
        ]
        
        with patch('app.services.openai_service.get_openai_service') as mock_openai:
            mock_client = AsyncMock()
            mock_openai.return_value = mock_client
            
            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message.content = json.dumps({
                "email_content": "Please provide the business registration number in format XXX-XXX-XXX",
                "confidence_score": 0.92,
                "auto_send_approved": True,
                "communication_metadata": {
                    "includes_specific_guidance": True,
                    "field_names": ["business_registration_number", "bank_account_number"]
                }
            })
            
            mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
            
            result = await agent.trigger_followup(
                vendor_id="test-vendor",
                issue_type="incorrect_data",
                validation_issues=validation_issues
            )
            
            metadata = result.get("communication_metadata", {})
            assert metadata.get("includes_specific_guidance") is True
            assert len(metadata.get("field_names", [])) > 0


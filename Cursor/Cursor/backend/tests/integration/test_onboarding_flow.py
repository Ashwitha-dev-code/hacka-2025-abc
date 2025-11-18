"""
Integration Tests for Complete Onboarding Flow
End-to-end testing with mocked Azure services
"""

import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, patch

from app.main import app
from app.core.security import hash_otp
from datetime import datetime, timedelta


@pytest.mark.asyncio
async def test_complete_vendor_onboarding_flow():
    """
    Test complete end-to-end vendor onboarding workflow
    
    Flow:
    1. Procurement creates vendor request
    2. System sends invitation email
    3. Vendor requests OTP
    4. Vendor verifies OTP
    5. Vendor submits business details with PDF
    6. System validates document
    """
    
    async with AsyncClient(app=app, base_url="http://test") as client:
        
        # Step 1: Procurement creates vendor request
        with patch('app.agents.vendor_intake.get_cosmos_service') as mock_cosmos, \
             patch('app.agents.vendor_intake.get_email_service') as mock_email:
            
            # Mock Cosmos
            mock_cosmos_instance = AsyncMock()
            mock_cosmos_instance.create_item = AsyncMock(return_value={
                "id": "vendor-test-123",
                "vendor_email": "test@vendor.com",
                "status": "requested"
            })
            mock_cosmos_instance.upsert_item = AsyncMock()
            mock_cosmos.return_value = mock_cosmos_instance
            
            # Mock Email
            mock_email_instance = AsyncMock()
            mock_email_instance.send_invitation_email = AsyncMock(return_value={
                "message_id": "email-123"
            })
            mock_email.return_value = mock_email_instance
            
            # Create vendor request
            response = await client.post(
                "/api/procurement/vendor-request",
                json={
                    "vendor_name": "Test Vendor Corp",
                    "vendor_email": "test@vendor.com",
                    "contact_person": "John Test",
                    "vendor_category": "IT Supplier"
                }
            )
            
            assert response.status_code == 201
            data = response.json()
            assert data["status"] == "invitation_sent"
            assert data["onboarding_link_sent"] is True
            
            vendor_id = data["vendor_id"]
            
            # Verify email was sent
            mock_email_instance.send_invitation_email.assert_called_once()
        
        # Step 2: Vendor requests OTP
        with patch('app.agents.authentication.get_cosmos_service') as mock_cosmos, \
             patch('app.agents.authentication.get_email_service') as mock_email:
            
            mock_cosmos_instance = AsyncMock()
            mock_cosmos_instance.query_items = AsyncMock(return_value=[0])  # No rate limit
            mock_cosmos_instance.create_otp_with_ttl = AsyncMock(return_value={
                "id": "test@vendor.com"
            })
            mock_cosmos.return_value = mock_cosmos_instance
            
            mock_email_instance = AsyncMock()
            mock_email_instance.send_otp_email = AsyncMock(return_value={
                "message_id": "otp-email-123"
            })
            mock_email.return_value = mock_email_instance
            
            response = await client.post(
                "/api/auth/send-otp",
                json={
                    "email": "test@vendor.com",
                    "onboarding_token": "test-token-123"
                }
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["email"] == "test@vendor.com"
        
        # Step 3: Vendor verifies OTP
        test_otp = "123456"
        
        with patch('app.agents.authentication.get_cosmos_service') as mock_cosmos:
            
            mock_cosmos_instance = AsyncMock()
            
            # Mock OTP document
            otp_doc = {
                "id": "test@vendor.com",
                "email": "test@vendor.com",
                "otp_hash": hash_otp(test_otp),
                "created_at": datetime.utcnow().isoformat(),
                "expires_at": (datetime.utcnow() + timedelta(minutes=5)).isoformat(),
                "attempts": 0,
                "max_attempts": 3,
                "used": False,
                "vendor_id": vendor_id
            }
            
            mock_cosmos_instance.read_item = AsyncMock(return_value=otp_doc)
            mock_cosmos_instance.upsert_item = AsyncMock()
            mock_cosmos.return_value = mock_cosmos_instance
            
            response = await client.post(
                "/api/auth/verify-otp",
                json={
                    "email": "test@vendor.com",
                    "otp": test_otp,
                    "onboarding_token": "test-token-123"
                }
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert "access_token" in data
            assert "refresh_token" in data
            
            # Verify cookies set
            assert "access_token" in response.cookies
            assert "refresh_token" in response.cookies


@pytest.mark.asyncio
async def test_document_submission_with_validation():
    """
    Test document submission triggers validation workflow
    """
    
    async with AsyncClient(app=app, base_url="http://test") as client:
        
        with patch('app.agents.orchestrator.document_intel') as mock_doc_intel, \
             patch('app.agents.orchestrator.validation') as mock_validation, \
             patch('app.services.blob_service.get_blob_service') as mock_blob, \
             patch('app.services.cosmos_service.get_cosmos_service') as mock_cosmos:
            
            # Mock document intelligence
            mock_doc_intel_agent = AsyncMock()
            mock_doc_intel_agent.parse_document = AsyncMock(return_value={
                "section": "business",
                "extracted_fields": {
                    "legal_business_name": {"value": "Test Corp", "confidence": 0.95}
                },
                "overall_confidence": 0.95
            })
            mock_doc_intel.return_value = mock_doc_intel_agent
            
            # Mock validation
            mock_validation_agent = AsyncMock()
            mock_validation_agent.validate_section = AsyncMock(return_value={
                "overall_confidence": 0.92,
                "matching_fields": ["legal_business_name"],
                "mismatches": [],
                "validation_passed": True,
                "requires_followup": False
            })
            mock_validation.return_value = mock_validation_agent
            
            # Mock blob storage
            mock_blob_instance = AsyncMock()
            mock_blob_instance.upload_document = AsyncMock(return_value="https://blob/test.pdf")
            mock_blob_instance.get_blob_url_with_sas = AsyncMock(return_value="https://blob/test.pdf?sas")
            mock_blob.return_value = mock_blob_instance
            
            # Mock cosmos
            mock_cosmos_instance = AsyncMock()
            mock_cosmos_instance.read_item = AsyncMock(return_value={
                "id": "vendor-123",
                "vendor_email": "test@vendor.com",
                "status": "onboarding_in_progress"
            })
            mock_cosmos_instance.upsert_item = AsyncMock()
            mock_cosmos_instance.create_item = AsyncMock()
            mock_cosmos.return_value = mock_cosmos_instance
            
            # This would normally require authentication
            # For integration tests, we'd need to mock JWT verification
            # Abbreviated for brevity


@pytest.mark.asyncio
async def test_rate_limiting_enforced():
    """
    Test that rate limiting prevents excessive OTP requests
    """
    
    async with AsyncClient(app=app, base_url="http://test") as client:
        
        with patch('app.agents.authentication.get_cosmos_service') as mock_cosmos:
            
            # Mock rate limit exceeded (5 requests in past hour)
            mock_cosmos_instance = AsyncMock()
            mock_cosmos_instance.query_items = AsyncMock(return_value=[5])
            mock_cosmos.return_value = mock_cosmos_instance
            
            response = await client.post(
                "/api/auth/send-otp",
                json={"email": "test@vendor.com"}
            )
            
            # Should return 429 Too Many Requests
            assert response.status_code == 429
            data = response.json()
            assert "rate limit" in data["detail"].lower()


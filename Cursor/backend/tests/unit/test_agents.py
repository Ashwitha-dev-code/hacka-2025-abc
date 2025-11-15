"""
Unit Tests for AGNO Agents
Testing agent logic with mocked services
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime, timedelta

from app.agents.authentication import AuthenticationAgent
from app.agents.validation import ValidationAgent
from app.core.exceptions import OTPExpiredError, OTPInvalidError, RateLimitExceeded


@pytest.mark.asyncio
async def test_authentication_agent_generate_otp_success():
    """Test AuthenticationAgent generates and sends OTP"""
    agent = AuthenticationAgent()
    
    with patch('app.agents.authentication.get_cosmos_service') as mock_cosmos, \
         patch('app.agents.authentication.get_email_service') as mock_email:
        
        # Mock Cosmos
        mock_cosmos_instance = AsyncMock()
        mock_cosmos_instance.create_otp_with_ttl = AsyncMock(return_value={"id": "test@example.com"})
        mock_cosmos_instance.query_items = AsyncMock(return_value=[0])  # No rate limit
        mock_cosmos.return_value = mock_cosmos_instance
        
        # Mock Email
        mock_email_instance = AsyncMock()
        mock_email_instance.send_otp_email = AsyncMock(return_value={"message_id": "test-123"})
        mock_email.return_value = mock_email_instance
        
        # Execute
        result = await agent.generate_and_send_otp(
            email="test@example.com",
            vendor_id="vendor-123"
        )
        
        # Verify
        assert result["success"] is True
        assert result["email"] == "test@example.com"
        assert "expires_in_seconds" in result
        
        # Verify OTP was created and email sent
        mock_cosmos_instance.create_otp_with_ttl.assert_called_once()
        mock_email_instance.send_otp_email.assert_called_once()


@pytest.mark.asyncio
async def test_authentication_agent_rate_limit_exceeded():
    """Test rate limiting for OTP requests"""
    agent = AuthenticationAgent()
    
    with patch('app.agents.authentication.get_cosmos_service') as mock_cosmos:
        # Mock rate limit exceeded (5 requests)
        mock_cosmos_instance = AsyncMock()
        mock_cosmos_instance.query_items = AsyncMock(return_value=[5])
        mock_cosmos.return_value = mock_cosmos_instance
        
        # Should raise RateLimitExceeded
        with pytest.raises(RateLimitExceeded):
            await agent.generate_and_send_otp(email="test@example.com")


@pytest.mark.asyncio
async def test_authentication_agent_verify_otp_success():
    """Test successful OTP verification"""
    agent = AuthenticationAgent()
    
    with patch('app.agents.authentication.get_cosmos_service') as mock_cosmos:
        from app.core.security import hash_otp
        
        # Mock OTP document
        mock_cosmos_instance = AsyncMock()
        mock_cosmos_instance.read_item = AsyncMock(return_value={
            "id": "test@example.com",
            "email": "test@example.com",
            "otp_hash": hash_otp("123456"),
            "created_at": datetime.utcnow().isoformat(),
            "expires_at": (datetime.utcnow() + timedelta(minutes=5)).isoformat(),
            "attempts": 0,
            "max_attempts": 3,
            "used": False,
            "vendor_id": "vendor-123"
        })
        mock_cosmos_instance.upsert_item = AsyncMock()
        mock_cosmos.return_value = mock_cosmos_instance
        
        # Execute
        result = await agent.verify_otp_and_generate_tokens(
            email="test@example.com",
            otp_plain="123456",
            vendor_id="vendor-123"
        )
        
        # Verify
        assert result["success"] is True
        assert "access_token" in result
        assert "refresh_token" in result
        assert result["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_authentication_agent_otp_expired():
    """Test OTP verification fails when OTP expired"""
    agent = AuthenticationAgent()
    
    with patch('app.agents.authentication.get_cosmos_service') as mock_cosmos:
        from app.core.security import hash_otp
        
        # Mock expired OTP
        mock_cosmos_instance = AsyncMock()
        mock_cosmos_instance.read_item = AsyncMock(return_value={
            "id": "test@example.com",
            "otp_hash": hash_otp("123456"),
            "expires_at": (datetime.utcnow() - timedelta(minutes=1)).isoformat(),  # Expired
            "attempts": 0,
            "used": False
        })
        mock_cosmos.return_value = mock_cosmos_instance
        
        # Should raise OTPExpiredError
        with pytest.raises(OTPExpiredError):
            await agent.verify_otp_and_generate_tokens(
                email="test@example.com",
                otp_plain="123456"
            )


@pytest.mark.asyncio
async def test_validation_agent_fuzzy_match():
    """Test ValidationAgent fuzzy matching"""
    agent = ValidationAgent()
    
    # Exact match
    score = agent._fuzzy_match("ABC Corp", "ABC Corp")
    assert score == 1.0
    
    # Close match
    score = agent._fuzzy_match("ABC Corporation", "ABC Corp")
    assert score > 0.7  # Should be high similarity
    
    # No match
    score = agent._fuzzy_match("ABC Corp", "XYZ Inc")
    assert score < 0.5  # Low similarity


@pytest.mark.asyncio
async def test_validation_agent_business_rules_compliance():
    """Test business rule validation for compliance dates"""
    agent = ValidationAgent()
    
    # Future dates (valid)
    form_data = {
        "license_expiry_date": "2026-12-31",
        "insurance_expiry_date": "2026-11-30"
    }
    
    issues = await agent._validate_business_rules("compliance", form_data)
    assert len(issues) == 0
    
    # Past dates (invalid)
    form_data_invalid = {
        "license_expiry_date": "2020-12-31",  # Expired
        "insurance_expiry_date": "2021-11-30"  # Expired
    }
    
    issues = await agent._validate_business_rules("compliance", form_data_invalid)
    assert len(issues) == 2
    assert "license_expiry_date" in issues
    assert "insurance_expiry_date" in issues


@pytest.mark.asyncio
async def test_validation_agent_cross_reference():
    """Test ValidationAgent cross-referencing form vs document"""
    agent = ValidationAgent()
    
    form_data = {
        "legal_business_name": "ABC Technologies Ltd",
        "business_registration_number": "BR123456"
    }
    
    extracted_data = {
        "extracted_fields": {
            "legal_business_name": {
                "value": "ABC Technologies Limited",  # Slight variation
                "confidence": 0.95
            },
            "business_registration_number": {
                "value": "BR123456",  # Exact match
                "confidence": 0.99
            }
        },
        "overall_confidence": 0.97
    }
    
    result = await agent.validate_section("business", form_data, extracted_data)
    
    assert "overall_confidence" in result
    assert len(result["matching_fields"]) > 0
    assert result["validation_passed"] in [True, False]


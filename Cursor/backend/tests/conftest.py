"""
Pytest Configuration and Fixtures
Shared test utilities and mocked services
"""

import pytest
import asyncio
from typing import Dict, Any
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def mock_cosmos_service():
    """Mock Cosmos DB service"""
    with patch('app.services.cosmos_service.CosmosClient') as mock_client:
        # Setup mock methods
        mock_container = AsyncMock()
        mock_container.create_item = AsyncMock(return_value={"id": "test-id"})
        mock_container.read_item = AsyncMock(return_value={"id": "test-id"})
        mock_container.upsert_item = AsyncMock(return_value={"id": "test-id"})
        mock_container.delete_item = AsyncMock()
        mock_container.query_items = AsyncMock(return_value=iter([]))
        
        mock_database = MagicMock()
        mock_database.get_container_client = MagicMock(return_value=mock_container)
        
        mock_client_instance = MagicMock()
        mock_client_instance.get_database_client = MagicMock(return_value=mock_database)
        mock_client.return_value = mock_client_instance
        
        yield mock_client


@pytest.fixture
async def mock_blob_service():
    """Mock Azure Blob Storage"""
    with patch('app.services.blob_service.BlobServiceClient') as mock_client:
        mock_blob = AsyncMock()
        mock_blob.upload_blob = AsyncMock()
        mock_blob.download_blob = AsyncMock()
        mock_blob.delete_blob = AsyncMock()
        mock_blob.url = "https://test.blob.core.windows.net/test.pdf"
        
        mock_client_instance = AsyncMock()
        mock_client_instance.get_blob_client = MagicMock(return_value=mock_blob)
        mock_client.from_connection_string = MagicMock(return_value=mock_client_instance)
        
        yield mock_client


@pytest.fixture
async def mock_document_intelligence():
    """Mock Azure Document Intelligence"""
    with patch('app.services.document_intelligence_service.DocumentAnalysisClient') as mock:
        # Setup mock response
        mock_result = MagicMock()
        mock_result.content = "Sample document content"
        mock_result.pages = [MagicMock()]
        mock_result.key_value_pairs = []
        mock_result.tables = []
        
        mock_poller = AsyncMock()
        mock_poller.result = AsyncMock(return_value=mock_result)
        
        mock_client = AsyncMock()
        mock_client.begin_analyze_document_from_url = AsyncMock(return_value=mock_poller)
        mock.return_value = mock_client
        
        yield mock


@pytest.fixture
async def mock_email_service():
    """Mock SMTP Email Service"""
    with patch('app.services.email_service.aiosmtplib.send') as mock_send:
        # Mock aiosmtplib.send to return None (successful send)
        mock_send.return_value = None
        yield mock_send


@pytest.fixture
async def mock_openai_service():
    """Mock Azure OpenAI"""
    with patch('app.services.openai_service.AsyncAzureOpenAI') as mock:
        # Mock LLM response
        mock_response = MagicMock()
        mock_response.choices = [
            MagicMock(
                message=MagicMock(
                    content='{"subject": "Test Subject", "body": "Test body", "confidence_score": 0.95, "requires_review": false}'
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
        
        mock.return_value = mock_client
        
        yield mock


@pytest.fixture
def sample_vendor_data() -> Dict[str, Any]:
    """Sample vendor data for testing"""
    return {
        "vendor_name": "Test Corp Inc",
        "vendor_email": "vendor@testcorp.com",
        "contact_person": "John Doe",
        "contact_number": "+1 234567890",
        "vendor_category": "IT Supplier",
        "remarks": "Test vendor for automated testing"
    }


@pytest.fixture
def sample_business_details() -> Dict[str, Any]:
    """Sample business details for testing"""
    return {
        "legal_business_name": "Test Corp Inc",
        "business_registration_number": "BR123456",
        "business_type": "Corporation",
        "year_established": 2020,
        "business_address": "123 Test St, Test City, TC 12345",
        "number_of_employees": 100,
        "industry_sector": "Information Technology"
    }


@pytest.fixture
def sample_otp() -> str:
    """Sample OTP for testing"""
    return "123456"


"""
Azure Service Wrappers
Business logic for interacting with Azure services
"""

from app.services.cosmos_service import CosmosService
from app.services.blob_service import BlobStorageService
from app.services.document_intelligence_service import DocumentIntelligenceService
from app.services.email_service import EmailService
from app.services.openai_service import OpenAIService

__all__ = [
    "CosmosService",
    "BlobStorageService",
    "DocumentIntelligenceService",
    "EmailService",
    "OpenAIService"
]


"""
Azure Blob Storage Service
PDF document storage and retrieval
"""

from azure.storage.blob.aio import BlobServiceClient, BlobClient
from azure.storage.blob import generate_blob_sas, BlobSasPermissions
from datetime import datetime, timedelta
from typing import Optional
import logging
import aiofiles

from app.core.config import settings
from app.core.exceptions import DocumentParsingError

logger = logging.getLogger(__name__)


class BlobStorageService:
    """
    Async wrapper for Azure Blob Storage operations
    """
    
    def __init__(self):
        self.connection_string = settings.AZURE_STORAGE_CONNECTION_STRING
        self.documents_container = settings.AZURE_STORAGE_CONTAINER_DOCUMENTS
        self.reports_container = settings.AZURE_STORAGE_CONTAINER_VENDORS
        self.client: Optional[BlobServiceClient] = None
    
    async def initialize(self):
        """Initialize Blob Storage client"""
        if not self.client:
            self.client = BlobServiceClient.from_connection_string(self.connection_string)
            logger.info("Blob Storage client initialized")
    
    async def close(self):
        """Close Blob Storage client"""
        if self.client:
            await self.client.close()
    
    async def upload_document(
        self,
        file_content: bytes,
        blob_name: str,
        content_type: str = "application/pdf"
    ) -> str:
        """
        Upload document to blob storage
        
        Args:
            file_content: File bytes
            blob_name: Unique blob name
            content_type: MIME type
        
        Returns:
            Blob URL
        """
        try:
            blob_client = self.client.get_blob_client(
                container=self.documents_container,
                blob=blob_name
            )
            
            await blob_client.upload_blob(
                file_content,
                content_type=content_type,
                overwrite=True
            )
            
            blob_url = blob_client.url
            logger.info(f"Document uploaded: {blob_name}")
            return blob_url
            
        except Exception as e:
            logger.error(f"Error uploading document: {str(e)}")
            raise DocumentParsingError(f"Failed to upload document: {str(e)}")
    
    async def get_blob_url_with_sas(
        self,
        blob_name: str,
        container: Optional[str] = None,
        expiry_hours: int = 1
    ) -> str:
        """
        Generate SAS URL for secure blob access
        
        Args:
            blob_name: Blob name
            container: Container name (defaults to documents container)
            expiry_hours: URL validity period
        
        Returns:
            Blob URL with SAS token
        """
        try:
            container = container or self.documents_container
            blob_client = self.client.get_blob_client(
                container=container,
                blob=blob_name
            )
            
            # Extract account name and key from connection string
            conn_parts = dict(part.split('=', 1) for part in self.connection_string.split(';'))
            account_name = conn_parts['AccountName']
            account_key = conn_parts['AccountKey']
            
            # Generate SAS token
            sas_token = generate_blob_sas(
                account_name=account_name,
                container_name=container,
                blob_name=blob_name,
                account_key=account_key,
                permission=BlobSasPermissions(read=True),
                expiry=datetime.utcnow() + timedelta(hours=expiry_hours)
            )
            
            sas_url = f"{blob_client.url}?{sas_token}"
            return sas_url
            
        except Exception as e:
            logger.error(f"Error generating SAS URL: {str(e)}")
            raise
    
    async def download_document(
        self,
        blob_name: str,
        container: Optional[str] = None
    ) -> bytes:
        """
        Download document from blob storage
        
        Args:
            blob_name: Blob name
            container: Container name
        
        Returns:
            File bytes
        """
        try:
            container = container or self.documents_container
            blob_client = self.client.get_blob_client(
                container=container,
                blob=blob_name
            )
            
            downloader = await blob_client.download_blob()
            content = await downloader.readall()
            
            logger.info(f"Document downloaded: {blob_name}")
            return content
            
        except Exception as e:
            logger.error(f"Error downloading document: {str(e)}")
            raise DocumentParsingError(f"Failed to download document: {str(e)}")
    
    async def delete_document(
        self,
        blob_name: str,
        container: Optional[str] = None
    ) -> None:
        """
        Delete document from blob storage
        
        Args:
            blob_name: Blob name
            container: Container name
        """
        try:
            container = container or self.documents_container
            blob_client = self.client.get_blob_client(
                container=container,
                blob=blob_name
            )
            
            await blob_client.delete_blob()
            logger.info(f"Document deleted: {blob_name}")
            
        except Exception as e:
            logger.error(f"Error deleting document: {str(e)}")
            raise


# Singleton instance
_blob_service: Optional[BlobStorageService] = None


async def get_blob_service() -> BlobStorageService:
    """Dependency injection for Blob service"""
    global _blob_service
    if _blob_service is None:
        _blob_service = BlobStorageService()
        await _blob_service.initialize()
    return _blob_service


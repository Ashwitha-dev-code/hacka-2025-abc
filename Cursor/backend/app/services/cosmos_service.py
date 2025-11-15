"""
Azure Cosmos DB Service
MongoDB API wrapper with CRUD operations
"""

from azure.cosmos.aio import CosmosClient
from azure.cosmos import exceptions, PartitionKey
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import logging

from app.core.config import settings
from app.core.exceptions import ResourceNotFoundError

logger = logging.getLogger(__name__)


class CosmosService:
    """
    Async wrapper for Azure Cosmos DB operations
    """
    
    def __init__(self):
        self.endpoint = settings.COSMOS_ENDPOINT
        self.key = settings.COSMOS_KEY
        self.database_name = settings.COSMOS_DATABASE
        self.client: Optional[CosmosClient] = None
        self.database = None
        
    async def initialize(self):
        """Initialize Cosmos DB client and database"""
        if not self.client:
            self.client = CosmosClient(self.endpoint, self.key)
            self.database = self.client.get_database_client(self.database_name)
            logger.info(f"Cosmos DB client initialized for database: {self.database_name}")
    
    async def close(self):
        """Close Cosmos DB client"""
        if self.client:
            await self.client.close()
    
    def get_container(self, container_name: str):
        """Get container client"""
        if not self.database:
            raise RuntimeError("Cosmos DB not initialized. Call initialize() first.")
        return self.database.get_container_client(container_name)
    
    async def create_item(
        self,
        container_name: str,
        item: Dict[str, Any],
        partition_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a new item in container
        
        Args:
            container_name: Name of the container
            item: Item data
            partition_key: Optional partition key value
        
        Returns:
            Created item with metadata
        """
        try:
            container = self.get_container(container_name)
            
            # Add timestamp if not present
            if "created_at" not in item:
                item["created_at"] = datetime.utcnow().isoformat()
            
            result = await container.create_item(body=item)
            logger.info(f"Item created in {container_name}: {item.get('id')}")
            return result
            
        except exceptions.CosmosHttpResponseError as e:
            logger.error(f"Error creating item in {container_name}: {str(e)}")
            raise
    
    async def read_item(
        self,
        container_name: str,
        item_id: str,
        partition_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Read a single item by ID
        
        Args:
            container_name: Name of the container
            item_id: Item ID
            partition_key: Optional partition key value
        
        Returns:
            Item data
        
        Raises:
            ResourceNotFoundError: If item not found
        """
        try:
            container = self.get_container(container_name)
            item = await container.read_item(item=item_id, partition_key=partition_key or item_id)
            return item
            
        except exceptions.CosmosResourceNotFoundError:
            raise ResourceNotFoundError(f"{container_name} item with ID {item_id}")
        except exceptions.CosmosHttpResponseError as e:
            logger.error(f"Error reading item from {container_name}: {str(e)}")
            raise
    
    async def upsert_item(
        self,
        container_name: str,
        item: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create or update an item
        
        Args:
            container_name: Name of the container
            item: Item data
        
        Returns:
            Upserted item
        """
        try:
            container = self.get_container(container_name)
            
            # Update timestamp
            item["updated_at"] = datetime.utcnow().isoformat()
            
            result = await container.upsert_item(body=item)
            logger.info(f"Item upserted in {container_name}: {item.get('id')}")
            return result
            
        except exceptions.CosmosHttpResponseError as e:
            logger.error(f"Error upserting item in {container_name}: {str(e)}")
            raise
    
    async def delete_item(
        self,
        container_name: str,
        item_id: str,
        partition_key: Optional[str] = None
    ) -> None:
        """
        Delete an item
        
        Args:
            container_name: Name of the container
            item_id: Item ID
            partition_key: Optional partition key value
        """
        try:
            container = self.get_container(container_name)
            await container.delete_item(item=item_id, partition_key=partition_key or item_id)
            logger.info(f"Item deleted from {container_name}: {item_id}")
            
        except exceptions.CosmosResourceNotFoundError:
            raise ResourceNotFoundError(f"{container_name} item with ID {item_id}")
        except exceptions.CosmosHttpResponseError as e:
            logger.error(f"Error deleting item from {container_name}: {str(e)}")
            raise
    
    async def query_items(
        self,
        container_name: str,
        query: str,
        parameters: Optional[List[Dict[str, Any]]] = None,
        max_items: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Query items from container
        
        Args:
            container_name: Name of the container
            query: SQL query string
            parameters: Query parameters
            max_items: Maximum number of items to return
        
        Returns:
            List of matching items
        """
        try:
            container = self.get_container(container_name)
            
            query_iter = container.query_items(
                query=query,
                parameters=parameters,
                max_item_count=max_items
            )
            
            items = []
            async for item in query_iter:
                items.append(item)
            
            logger.info(f"Query executed on {container_name}: {len(items)} items found")
            return items
            
        except exceptions.CosmosHttpResponseError as e:
            logger.error(f"Error querying {container_name}: {str(e)}")
            raise
    
    async def create_otp_with_ttl(
        self,
        email: str,
        otp_hash: str,
        ttl_minutes: int,
        vendor_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create OTP document with TTL for automatic deletion
        
        Args:
            email: Email address (used as ID)
            otp_hash: Hashed OTP value
            ttl_minutes: Time to live in minutes
            vendor_id: Optional associated vendor ID
        
        Returns:
            Created OTP document
        """
        expires_at = datetime.utcnow() + timedelta(minutes=ttl_minutes)
        
        otp_doc = {
            "id": email,  # Email as partition key
            "email": email,
            "otp_hash": otp_hash,
            "created_at": datetime.utcnow().isoformat(),
            "expires_at": expires_at.isoformat(),
            "attempts": 0,
            "max_attempts": 3,
            "used": False,
            "vendor_id": vendor_id,
            "ttl": ttl_minutes * 60  # Cosmos DB TTL is in seconds
        }
        
        return await self.upsert_item(settings.COSMOS_CONTAINER_OTPs, otp_doc)


# Singleton instance
_cosmos_service: Optional[CosmosService] = None


async def get_cosmos_service() -> CosmosService:
    """
    Dependency injection for Cosmos service
    """
    global _cosmos_service
    if _cosmos_service is None:
        _cosmos_service = CosmosService()
        await _cosmos_service.initialize()
    return _cosmos_service


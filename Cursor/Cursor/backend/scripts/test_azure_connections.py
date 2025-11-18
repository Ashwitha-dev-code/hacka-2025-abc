"""
Azure Services Connection Test Script
Verify all Azure services are properly configured
Run this before deployment to catch configuration issues
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.config import settings
from app.services.cosmos_service import CosmosService
from app.services.blob_service import BlobStorageService
from app.services.document_intelligence_service import DocumentIntelligenceService
from app.services.email_service import EmailService
from app.services.openai_service import OpenAIService


async def test_cosmos_db():
    """Test Cosmos DB connection"""
    print("\n🔵 Testing Azure Cosmos DB...")
    try:
        service = CosmosService()
        await service.initialize()
        
        # Try to query vendors
        query = "SELECT VALUE COUNT(1) FROM c"
        result = await service.query_items(
            container_name=settings.COSMOS_CONTAINER_Vendordetails,
            query=query
        )
        
        print(f"✅ Cosmos DB connected successfully!")
        print(f"   Current vendor count: {result[0] if result else 0}")
        
        await service.close()
        return True
        
    except Exception as e:
        print(f"❌ Cosmos DB connection failed: {str(e)}")
        return False


async def test_blob_storage():
    """Test Blob Storage connection"""
    print("\n🔵 Testing Azure Blob Storage...")
    try:
        service = BlobStorageService()
        await service.initialize()
        
        # Try to list containers
        print(f"✅ Blob Storage connected successfully!")
        print(f"   Documents container: {settings.AZURE_STORAGE_CONTAINER_DOCUMENTS}")
        print(f"   Reports container: {settings.AZURE_STORAGE_CONTAINER_VENDORS}")
        
        await service.close()
        return True
        
    except Exception as e:
        print(f"❌ Blob Storage connection failed: {str(e)}")
        return False


async def test_document_intelligence():
    """Test Document Intelligence connection"""
    print("\n🔵 Testing Azure Document Intelligence...")
    try:
        service = DocumentIntelligenceService()
        await service.initialize()
        
        print(f"✅ Document Intelligence connected successfully!")
        print(f"   Endpoint: {settings.AZURE_DOC_INTEL_ENDPOINT}")
        
        await service.close()
        return True
        
    except Exception as e:
        print(f"❌ Document Intelligence connection failed: {str(e)}")
        return False


async def test_email_service():
    """Test Email service connection"""
    print("\n🔵 Testing SMTP Email Service...")
    try:
        service = EmailService()
        await service.initialize()
        
        print(f"✅ Email service connected successfully!")
        print(f"   SMTP Server: {settings.SMTP_SERVER}:{settings.SMTP_PORT}")
        print(f"   Sender email: {settings.SMTP_FROM_EMAIL}")
        
        await service.close()
        return True
        
    except Exception as e:
        print(f"❌ Email service connection failed: {str(e)}")
        return False


async def test_openai():
    """Test Azure OpenAI connection"""
    print("\n🔵 Testing Azure OpenAI...")
    try:
        service = OpenAIService()
        await service.initialize()
        
        print(f"✅ Azure OpenAI connected successfully!")
        print(f"   Deployment: {settings.AZURE_OPENAI_DEPLOYMENT_GPT4}")
        
        return True
        
    except Exception as e:
        print(f"❌ Azure OpenAI connection failed: {str(e)}")
        return False


async def main():
    """
    Run all connection tests
    """
    print("=" * 60)
    print("AZURE SERVICES CONNECTION TEST")
    print("=" * 60)
    print(f"\nEnvironment: {settings.ENVIRONMENT}")
    print(f"Backend URL: {settings.BACKEND_URL}")
    print(f"Frontend URL: {settings.FRONTEND_URL}")
    
    results = []
    
    # Run all tests
    results.append(("Cosmos DB", await test_cosmos_db()))
    results.append(("Blob Storage", await test_blob_storage()))
    results.append(("Document Intelligence", await test_document_intelligence()))
    results.append(("Email Service", await test_email_service()))
    results.append(("Azure OpenAI", await test_openai()))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for service, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}  {service}")
    
    print(f"\nPassed: {passed}/{total}")
    
    if passed == total:
        print("\n🎉 All Azure services connected successfully!")
        print("You're ready to deploy!")
        return 0
    else:
        print("\n⚠️ Some services failed to connect.")
        print("Please check your .env configuration and Azure resources.")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)


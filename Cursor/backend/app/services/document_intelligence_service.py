"""
Azure Document Intelligence Service
PDF parsing and data extraction
"""

from azure.ai.formrecognizer.aio import DocumentAnalysisClient
from azure.core.credentials import AzureKeyCredential
from typing import Dict, Any, Optional
import logging

from app.core.config import settings
from app.core.exceptions import DocumentParsingError
from app.services.blob_service import BlobStorageService

logger = logging.getLogger(__name__)


class DocumentIntelligenceService:
    """
    Wrapper for Azure Document Intelligence (Form Recognizer)
    """
    
    def __init__(self):
        self.endpoint = settings.AZURE_DOC_INTEL_ENDPOINT
        self.key = settings.AZURE_DOC_INTEL_KEY
        self.client: Optional[DocumentAnalysisClient] = None
    
    async def initialize(self):
        """Initialize Document Intelligence client"""
        if not self.client:
            credential = AzureKeyCredential(self.key)
            self.client = DocumentAnalysisClient(
                endpoint=self.endpoint,
                credential=credential
            )
            logger.info("Document Intelligence client initialized")
    
    async def close(self):
        """Close Document Intelligence client"""
        if self.client:
            await self.client.close()
    
    async def analyze_document_from_url(
        self,
        document_url: str,
        model_id: str = "prebuilt-document"
    ) -> Dict[str, Any]:
        """
        Analyze document from URL using prebuilt model
        
        Args:
            document_url: URL to PDF document (with SAS token)
            model_id: Document Intelligence model to use
        
        Returns:
            Extracted data with confidence scores
        """
        try:
            if not self.client:
                await self.initialize()
            
            logger.info(f"Starting document analysis: {document_url[:50]}...")
            
            # Begin analysis
            poller = await self.client.begin_analyze_document_from_url(
                model_id=model_id,
                document_url=document_url
            )
            
            # Wait for completion
            result = await poller.result()
            
            # Extract key-value pairs and tables
            extracted_data = {
                "key_value_pairs": {},
                "tables": [],
                "content": result.content,
                "pages": len(result.pages)
            }
            
            # Extract key-value pairs
            if result.key_value_pairs:
                for kv_pair in result.key_value_pairs:
                    if kv_pair.key and kv_pair.value:
                        key_text = kv_pair.key.content
                        value_text = kv_pair.value.content
                        confidence = kv_pair.confidence
                        
                        extracted_data["key_value_pairs"][key_text] = {
                            "value": value_text,
                            "confidence": confidence
                        }
            
            # Extract tables
            if result.tables:
                for table in result.tables:
                    table_data = {
                        "row_count": table.row_count,
                        "column_count": table.column_count,
                        "cells": []
                    }
                    
                    for cell in table.cells:
                        table_data["cells"].append({
                            "row_index": cell.row_index,
                            "column_index": cell.column_index,
                            "content": cell.content,
                            "confidence": cell.confidence
                        })
                    
                    extracted_data["tables"].append(table_data)
            
            logger.info(f"Document analysis completed: {len(extracted_data['key_value_pairs'])} key-value pairs extracted")
            return extracted_data
            
        except Exception as e:
            logger.error(f"Document analysis failed: {str(e)}")
            raise DocumentParsingError(f"Failed to analyze document: {str(e)}")
    
    async def extract_business_details(
        self,
        document_url: str
    ) -> Dict[str, Any]:
        """
        Extract business details from Business.pdf
        
        Returns structured data matching BusinessDetails model
        """
        raw_data = await self.analyze_document_from_url(document_url)
        
        # Parse business-specific fields from extracted data
        business_fields = {
            "legal_business_name": self._find_field_value(
                raw_data,
                ["legal name", "business name", "company name", "legal business name"]
            ),
            "business_registration_number": self._find_field_value(
                raw_data,
                ["registration number", "registration no", "reg number", "company registration"]
            ),
            "business_type": self._find_field_value(
                raw_data,
                ["business type", "entity type", "business structure"]
            ),
            "year_established": self._find_field_value(
                raw_data,
                ["year established", "established", "incorporation year", "year of establishment"]
            ),
            "business_address": self._find_field_value(
                raw_data,
                ["address", "business address", "registered address", "office address"]
            ),
            "number_of_employees": self._find_field_value(
                raw_data,
                ["employees", "number of employees", "employee count", "workforce"]
            ),
            "industry_sector": self._find_field_value(
                raw_data,
                ["industry", "sector", "industry sector", "business sector"]
            )
        }
        
        return business_fields
    
    async def extract_contact_details(self, document_url: str) -> Dict[str, Any]:
        """Extract contact details from Contact.pdf"""
        raw_data = await self.analyze_document_from_url(document_url)
        
        contact_fields = {
            "primary_contact_name": self._find_field_value(
                raw_data,
                ["contact name", "name", "primary contact", "contact person"]
            ),
            "job_title": self._find_field_value(
                raw_data,
                ["job title", "title", "designation", "position"]
            ),
            "email_address": self._find_field_value(
                raw_data,
                ["email", "email address", "contact email"]
            ),
            "phone_number": self._find_field_value(
                raw_data,
                ["phone", "phone number", "contact number", "mobile"]
            ),
            "website": self._find_field_value(
                raw_data,
                ["website", "url", "web address", "company website"]
            )
        }
        
        return contact_fields
    
    async def extract_banking_details(self, document_url: str) -> Dict[str, Any]:
        """Extract banking details from Banking.pdf"""
        raw_data = await self.analyze_document_from_url(document_url)
        
        banking_fields = {
            "bank_name": self._find_field_value(
                raw_data,
                ["bank name", "bank", "financial institution"]
            ),
            "account_holder_name": self._find_field_value(
                raw_data,
                ["account holder", "account name", "holder name"]
            ),
            "account_number": self._find_field_value(
                raw_data,
                ["account number", "account no", "a/c number"]
            ),
            "account_type": self._find_field_value(
                raw_data,
                ["account type", "type of account"]
            ),
            "routing_swift_code": self._find_field_value(
                raw_data,
                ["swift", "swift code", "routing code", "ifsc", "routing number"]
            ),
            "iban": self._find_field_value(
                raw_data,
                ["iban", "iban number"]
            ),
            "currency": self._find_field_value(
                raw_data,
                ["currency", "currency code"]
            )
        }
        
        return banking_fields
    
    async def extract_compliance_details(self, document_url: str) -> Dict[str, Any]:
        """Extract compliance details from Compliance.pdf"""
        raw_data = await self.analyze_document_from_url(document_url)
        
        compliance_fields = {
            "tax_identification_number": self._find_field_value(
                raw_data,
                ["tax id", "tin", "tax identification", "tax number", "vat number"]
            ),
            "business_license_number": self._find_field_value(
                raw_data,
                ["license number", "business license", "license no"]
            ),
            "license_expiry_date": self._find_field_value(
                raw_data,
                ["license expiry", "license expiration", "expiry date"]
            ),
            "insurance_provider": self._find_field_value(
                raw_data,
                ["insurance provider", "insurance company", "insurer"]
            ),
            "insurance_policy_number": self._find_field_value(
                raw_data,
                ["policy number", "insurance policy", "policy no"]
            ),
            "insurance_expiry_date": self._find_field_value(
                raw_data,
                ["insurance expiry", "policy expiry", "insurance expiration"]
            ),
            "industry_certifications": self._find_field_value(
                raw_data,
                ["certifications", "industry certifications", "certificates"]
            )
        }
        
        return compliance_fields
    
    def _find_field_value(
        self,
        raw_data: Dict[str, Any],
        possible_keys: list[str]
    ) -> Optional[Dict[str, Any]]:
        """
        Find field value from extracted key-value pairs
        Searches for any of the possible keys (case-insensitive)
        
        Returns:
            Dict with value and confidence, or None if not found
        """
        kv_pairs = raw_data.get("key_value_pairs", {})
        
        for extracted_key, extracted_data in kv_pairs.items():
            extracted_key_lower = extracted_key.lower().strip()
            
            for possible_key in possible_keys:
                if possible_key.lower() in extracted_key_lower:
                    return {
                        "value": extracted_data["value"],
                        "confidence": extracted_data["confidence"]
                    }
        
        # If not found in key-value pairs, search in content
        content = raw_data.get("content", "")
        for possible_key in possible_keys:
            # This is a fallback - won't have confidence score
            if possible_key.lower() in content.lower():
                return {
                    "value": None,
                    "confidence": 0.0
                }
        
        return None
    
    async def generate_vendor_report_pdf(
        self,
        vendor_id: str,
        report_content: bytes
    ) -> str:
        """
        Upload generated vendor report PDF
        
        Args:
            vendor_id: Vendor ID
            report_content: PDF bytes
        
        Returns:
            Blob URL
        """
        blob_name = f"vendor-report-{vendor_id}-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}.pdf"
        
        blob_client = self.client.get_blob_client(
            container=self.reports_container,
            blob=blob_name
        )
        
        await blob_client.upload_blob(
            report_content,
            content_type="application/pdf",
            overwrite=True
        )
        
        return await self.get_blob_url_with_sas(blob_name, self.reports_container, expiry_hours=24)


# Singleton instance
_blob_service: Optional[BlobStorageService] = None


async def get_blob_service() -> BlobStorageService:
    """Dependency injection for Blob service"""
    global _blob_service
    if _blob_service is None:
        _blob_service = BlobStorageService()
        await _blob_service.initialize()
    return _blob_service


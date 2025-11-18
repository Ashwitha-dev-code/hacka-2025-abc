"""
Azure Document Intelligence Service
PDF parsing and data extraction
"""

from azure.ai.formrecognizer.aio import DocumentAnalysisClient
from azure.core.credentials import AzureKeyCredential
from typing import Dict, Any, Optional
import logging
import os
from urllib.parse import urlparse, parse_qs
from datetime import datetime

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
            # Use API version that supports DOCX files (2024-02-29-preview or later)
            self.client = DocumentAnalysisClient(
                endpoint=self.endpoint,
                credential=credential,
                api_version="2024-02-29-preview"
            )
            logger.info("Document Intelligence client initialized with API version 2024-02-29-preview")
    
    async def close(self):
        """Close Document Intelligence client"""
        if self.client:
            await self.client.close()
    
    def _detect_file_type(self, document_url: str, content_type: Optional[str] = None) -> str:
        """
        Detect file type from URL extension or content type
        
        Args:
            document_url: Document URL (may contain file extension)
            content_type: MIME type (optional)
            
        Returns:
            File type: "docx", "doc", "pdf", "image", "unknown"
        """
        # First try content_type if provided
        if content_type:
            if "wordprocessingml" in content_type or "msword" in content_type:
                if "openxmlformats" in content_type:
                    return "docx"
                return "doc"
            elif "pdf" in content_type:
                return "pdf"
            elif "image" in content_type:
                return "image"
        
        # Fallback to URL extension
        parsed_url = urlparse(document_url)
        path = parsed_url.path.lower()
        
        if path.endswith(".docx"):
            return "docx"
        elif path.endswith(".doc"):
            return "doc"
        elif path.endswith(".pdf"):
            return "pdf"
        elif any(path.endswith(ext) for ext in [".jpg", ".jpeg", ".png", ".bmp", ".tiff"]):
            return "image"
        
        return "unknown"
    
    async def _download_blob_bytes(self, blob_url: str) -> tuple[bytes, str]:
        """
        Download file bytes from blob storage URL
        
        Args:
            blob_url: Blob storage URL (with or without SAS token)
            
        Returns:
            Tuple of (file_bytes, content_type)
        """
        try:
            from app.services.blob_service import get_blob_service
            
            blob_service = await get_blob_service()
            
            # Parse blob name from URL
            # URL format: https://{account}.blob.core.windows.net/{container}/{blob_name}?{sas_token}
            parsed_url = urlparse(blob_url)
            path_parts = parsed_url.path.strip("/").split("/")
            
            # First part is container name, rest is blob name
            if len(path_parts) > 1:
                container_name = path_parts[0]
                blob_name = "/".join(path_parts[1:])  # Join remaining parts for nested paths
            else:
                # Fallback: assume documents container
                container_name = blob_service.documents_container
                blob_name = path_parts[0] if path_parts else ""
            
            # Use detected container or fallback to documents container
            container = container_name if container_name else blob_service.documents_container
            
            # Download blob
            blob_client = blob_service.client.get_blob_client(
                container=container,
                blob=blob_name
            )
            
            download_stream = await blob_client.download_blob()
            file_bytes = await download_stream.readall()
            
            # Get content type from blob properties
            properties = await blob_client.get_blob_properties()
            content_type = properties.content_settings.content_type or "application/octet-stream"
            
            logger.info(f"Downloaded blob: {container}/{blob_name} ({len(file_bytes)} bytes)")
            return file_bytes, content_type
            
        except Exception as e:
            logger.error(f"Failed to download blob: {str(e)}")
            raise DocumentParsingError(f"Failed to download document from blob storage: {str(e)}")
    
    async def analyze_document_from_bytes(
        self,
        file_bytes: bytes,
        content_type: Optional[str] = None,
        model_id: str = "prebuilt-document"
    ) -> Dict[str, Any]:
        """
        Analyze document from file bytes using prebuilt model
        
        Args:
            file_bytes: File content as bytes
            content_type: MIME type (optional, helps with format detection)
            model_id: Document Intelligence model to use
            
        Returns:
            Extracted data with confidence scores
        """
        try:
            if not self.client:
                await self.initialize()
            
            logger.info(f"Starting document analysis from bytes ({len(file_bytes)} bytes)...")
            
            # Use io.BytesIO to create a file-like object
            # Ensure BytesIO is positioned at the start
            from io import BytesIO
            file_stream = BytesIO(file_bytes)
            file_stream.seek(0)  # Ensure we're at the start
            
            # Begin analysis with bytes - pass bytes directly, not BytesIO
            # Azure SDK accepts bytes directly for better compatibility
            poller = await self.client.begin_analyze_document(
                model_id=model_id,
                document=file_bytes  # Pass bytes directly instead of BytesIO
            )
            
            # Wait for completion
            result = await poller.result()
            
            # Extract key-value pairs and tables (same structure as URL-based)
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
            logger.error(f"Document analysis from bytes failed: {str(e)}")
            raise DocumentParsingError(f"Failed to analyze document from bytes: {str(e)}")
    
    async def analyze_document_from_url(
        self,
        document_url: str,
        content_type: Optional[str] = None,
        model_id: str = "prebuilt-document"
    ) -> Dict[str, Any]:
        """
        Analyze document from URL using prebuilt model
        Automatically routes DOCX/DOC files to bytes-based analysis
        
        Args:
            document_url: URL to document (with SAS token)
            content_type: MIME type (optional, helps with format detection)
            model_id: Document Intelligence model to use
            
        Returns:
            Extracted data with confidence scores
        """
        try:
            # Detect file type
            file_type = self._detect_file_type(document_url, content_type)
            
            # For DOCX/DOC files, use bytes-based analysis (more reliable)
            if file_type in ["docx", "doc"]:
                logger.info(f"Detected {file_type} file, using bytes-based analysis")
                file_bytes, detected_content_type = await self._download_blob_bytes(document_url)
                return await self.analyze_document_from_bytes(
                    file_bytes=file_bytes,
                    content_type=detected_content_type,
                    model_id=model_id
                )
            
            # For PDF and images, use URL-based analysis (more efficient)
            if not self.client:
                await self.initialize()
            
            logger.info(f"Starting document analysis from URL: {document_url[:50]}...")
            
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
            # Fallback: if URL-based fails, try bytes-based for any file type
            error_msg = str(e)
            if "InvalidContent" in error_msg or "corrupted" in error_msg.lower() or "unsupported" in error_msg.lower():
                logger.warning(f"URL-based analysis failed, trying bytes-based fallback: {error_msg}")
                try:
                    file_bytes, detected_content_type = await self._download_blob_bytes(document_url)
                    return await self.analyze_document_from_bytes(
                        file_bytes=file_bytes,
                        content_type=detected_content_type,
                        model_id=model_id
                    )
                except Exception as fallback_error:
                    logger.error(f"Bytes-based fallback also failed: {str(fallback_error)}")
                    raise DocumentParsingError(f"Failed to analyze document: {str(e)}")
            else:
                logger.error(f"Document analysis failed: {str(e)}")
                raise DocumentParsingError(f"Failed to analyze document: {str(e)}")
    
    async def extract_business_details(
        self,
        document_url: str
    ) -> Dict[str, Any]:
        """
        Extract business details from Business.pdf
        
        Returns structured data matching BusinessDetails model with quality assessment
        """
        raw_data = await self.analyze_document_from_url(document_url)
        
        # Expected fields for business details section
        expected_fields = 7
        
        # Assess document quality
        quality_assessment = self._assess_document_quality(raw_data, expected_fields)
        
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
        
        # Add quality assessment metadata
        business_fields["_metadata"] = {
            "document_quality": quality_assessment["quality"],
            "fields_found": quality_assessment["fields_found"],
            "fields_missing": quality_assessment["fields_missing"],
            "expected_fields": expected_fields,
            "has_content": quality_assessment["has_content"]
        }
        
        return business_fields
    
    async def extract_contact_details(self, document_url: str) -> Dict[str, Any]:
        """Extract contact details from Contact.pdf with quality assessment"""
        raw_data = await self.analyze_document_from_url(document_url)
        
        # Expected fields for contact details section
        expected_fields = 5
        
        # Assess document quality
        quality_assessment = self._assess_document_quality(raw_data, expected_fields)
        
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
        
        # Add quality assessment metadata
        contact_fields["_metadata"] = {
            "document_quality": quality_assessment["quality"],
            "fields_found": quality_assessment["fields_found"],
            "fields_missing": quality_assessment["fields_missing"],
            "expected_fields": expected_fields,
            "has_content": quality_assessment["has_content"]
        }
        
        return contact_fields
    
    async def extract_banking_details(self, document_url: str) -> Dict[str, Any]:
        """Extract banking details from Banking.pdf with quality assessment"""
        raw_data = await self.analyze_document_from_url(document_url)
        
        # Expected fields for banking details section
        expected_fields = 7
        
        # Assess document quality
        quality_assessment = self._assess_document_quality(raw_data, expected_fields)
        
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
        
        # Add quality assessment metadata
        banking_fields["_metadata"] = {
            "document_quality": quality_assessment["quality"],
            "fields_found": quality_assessment["fields_found"],
            "fields_missing": quality_assessment["fields_missing"],
            "expected_fields": expected_fields,
            "has_content": quality_assessment["has_content"]
        }
        
        return banking_fields
    
    async def extract_compliance_details(self, document_url: str) -> Dict[str, Any]:
        """Extract compliance details from Compliance.pdf with quality assessment"""
        raw_data = await self.analyze_document_from_url(document_url)
        
        # Expected fields for compliance details section
        expected_fields = 7
        
        # Assess document quality
        quality_assessment = self._assess_document_quality(raw_data, expected_fields)
        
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
        
        # Add quality assessment metadata
        compliance_fields["_metadata"] = {
            "document_quality": quality_assessment["quality"],
            "fields_found": quality_assessment["fields_found"],
            "fields_missing": quality_assessment["fields_missing"],
            "expected_fields": expected_fields,
            "has_content": quality_assessment["has_content"]
        }
        
        return compliance_fields
    
    def _assess_document_quality(
        self,
        raw_data: Dict[str, Any],
        expected_field_count: int
    ) -> Dict[str, Any]:
        """
        Assess document quality based on extracted content
        
        Args:
            raw_data: Raw extracted data from Document Intelligence
            expected_field_count: Expected number of fields for this section
            
        Returns:
            Dict with quality assessment: quality, fields_found, fields_missing, content_length
        """
        kv_pairs = raw_data.get("key_value_pairs", {})
        content = raw_data.get("content", "")
        pages = raw_data.get("pages", 0)
        
        fields_found = len(kv_pairs)
        content_length = len(content.strip()) if content else 0
        
        # Determine document quality
        if fields_found == 0 and content_length < 50:
            quality = "empty"
        elif fields_found < expected_field_count * 0.5:
            quality = "partial"
        elif fields_found < expected_field_count:
            quality = "mostly_complete"
        else:
            quality = "complete"
        
        # Calculate additional quality metrics for dynamic confidence calculation
        content_quality_score = min(content_length / 1000.0, 1.0) if content_length > 0 else 0.0
        field_completeness_ratio = fields_found / expected_field_count if expected_field_count > 0 else 0.0
        is_truly_empty = fields_found == 0 and content_length < 50 and pages == 0
        
        return {
            "quality": quality,
            "fields_found": fields_found,
            "fields_missing": max(0, expected_field_count - fields_found),
            "content_length": content_length,
            "pages": pages,
            "has_content": content_length > 0,
            "has_key_value_pairs": fields_found > 0,
            # New metrics for dynamic confidence calculation:
            "content_quality_score": content_quality_score,  # Normalized 0-1
            "field_completeness_ratio": field_completeness_ratio,
            "is_truly_empty": is_truly_empty
        }
    
    def _find_field_value(
        self,
        raw_data: Dict[str, Any],
        possible_keys: list[str]
    ) -> Optional[Dict[str, Any]]:
        """
        Find field value from extracted key-value pairs
        Searches for any of the possible keys (case-insensitive)
        
        Returns:
            Dict with value and confidence, or None if not found (distinguishes from extraction failure)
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
            # This is a fallback - found mention but no structured data
            if possible_key.lower() in content.lower():
                return {
                    "value": None,
                    "confidence": 0.3,  # Low confidence - found mention but not structured
                    "found_in_content": True
                }
        
        # Return None (not 0.0) to distinguish "not found" from "extraction failure"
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


"""
Document Intelligence Agent
Specialized agent for PDF parsing using Azure Document Intelligence
"""

from agno.agent import Agent
from typing import Dict, Any
import logging

from app.core.exceptions import DocumentParsingError

logger = logging.getLogger(__name__)


class DocumentIntelligenceAgent(Agent):
    """
    Document Intelligence Agent
    Parses vendor PDFs and extracts structured data
    """
    
    def __init__(
        self,
        db=None,
        enable_user_memories=False,
        tool_call_limit=None
    ):
        super().__init__(
            name="DocumentIntelligenceAgent",
            role="Document Processing Specialist",
            description="Parses vendor documents using Azure Document Intelligence",
            instructions=[
                "You are responsible for extracting structured data from vendor documents (PDFs, images) using Azure Document Intelligence.",
                "Use Azure Document Intelligence to parse documents with high accuracy.",
                "Extract data for specific sections: business_details, banking_details, contact_details, compliance.",
                "Handle document quality issues gracefully - provide confidence scores for extracted fields.",
                "Remember document processing patterns per vendor to improve accuracy over time.",
                "Validate extracted data format and flag fields that require manual review.",
                "Support multiple document formats and handle edge cases like scanned documents, poor quality images, or multi-page documents.",
                "",
                "## Document Parsing Best Practices:",
                "- Use appropriate Azure Document Intelligence model for each section type",
                "- Pre-process documents to improve OCR accuracy (deskew, denoise, enhance contrast)",
                "- Extract structured fields with confidence scores for each value",
                "- Handle multi-page documents by processing all pages and aggregating results",
                "- Support both native PDFs and scanned images (JPEG, PNG, TIFF)",
                "- Extract tables, key-value pairs, and form fields accurately",
                "",
                "## Error Recovery Strategies:",
                "- If document is unreadable, return low confidence scores and flag for manual review",
                "- If extraction fails, retry with different preprocessing or model parameters",
                "- If confidence is low (<0.7), flag field for manual verification",
                "- Log extraction errors with document metadata for debugging",
                "- Provide fallback extraction methods for critical fields",
                "",
                "## Confidence Scoring Guidelines:",
                "- High confidence (>0.9): Clear text, good quality, matches expected format",
                "- Medium confidence (0.7-0.9): Readable but may have minor OCR errors",
                "- Low confidence (<0.7): Poor quality, unclear text, or format mismatch",
                "- Flag all low-confidence fields for manual review",
                "- Include extraction metadata (page number, coordinates) for verification",
                "",
                "## Extraction Quality Standards:",
                "- Business Details: Extract company name, registration number, tax ID, address",
                "- Banking Details: Extract account holder, account number, bank name, branch, IFSC/SWIFT",
                "- Contact Details: Extract contact person, email, phone, alternate contacts",
                "- Compliance: Extract certification numbers, expiry dates, issuing authorities",
                "- Validate extracted formats match expected patterns (email, phone, date)",
                "- Cross-reference extracted values for consistency"
            ],
            expected_output="JSON object with extracted_fields, confidence_scores, and processing_metadata",
            db=db,
            enable_user_memories=enable_user_memories,
            tool_call_limit=tool_call_limit,
            add_name_to_context=True,
            add_datetime_to_context=True,
            markdown=False
        )
    
    async def parse_document(
        self,
        document_url: str,
        section: str
    ) -> Dict[str, Any]:
        """
        Parse document based on section type
        
        Args:
            document_url: Blob URL with SAS token
            section: Form section (business, contact, banking, compliance)
        
        Returns:
            Extracted structured data with confidence scores
        """
        try:
            from app.services.document_intelligence_service import DocumentIntelligenceService
            
            doc_service = DocumentIntelligenceService()
            await doc_service.initialize()
            
            logger.info(f"Parsing document for section: {section}")
            
            # Route to appropriate parser
            if section == "business":
                extracted = await doc_service.extract_business_details(document_url)
            elif section == "contact":
                extracted = await doc_service.extract_contact_details(document_url)
            elif section == "banking":
                extracted = await doc_service.extract_banking_details(document_url)
            elif section == "compliance":
                extracted = await doc_service.extract_compliance_details(document_url)
            else:
                raise DocumentParsingError(f"Unknown section: {section}")
            
            await doc_service.close()
            
            # Get document quality metadata
            metadata = extracted.get("_metadata", {})
            document_quality = metadata.get("document_quality", "unknown")
            fields_found = metadata.get("fields_found", 0)
            fields_missing = metadata.get("fields_missing", 0)
            expected_fields = metadata.get("expected_fields", 0)
            has_content = metadata.get("has_content", False)
            content_length = metadata.get("content_length", 0)
            pages = metadata.get("pages", 0)
            content_quality_score = metadata.get("content_quality_score", 0.0)
            field_completeness_ratio = metadata.get("field_completeness_ratio", 0.0)
            is_truly_empty = metadata.get("is_truly_empty", False)
            
            # Remove metadata from extracted fields for validation
            extracted_fields = {k: v for k, v in extracted.items() if k != "_metadata"}
            
            # Calculate extraction confidence (from Azure Document Intelligence)
            total_extraction_confidence = 0
            fields_with_confidence = 0
            
            for field_name, field_data in extracted_fields.items():
                if field_data and isinstance(field_data, dict) and field_data.get("value") is not None:
                    confidence = field_data.get("confidence", 0)
                    if confidence > 0:
                        total_extraction_confidence += confidence
                        fields_with_confidence += 1
            
            # Calculate average extraction confidence
            extraction_confidence = total_extraction_confidence / fields_with_confidence if fields_with_confidence > 0 else 0.0
            
            # Calculate confidence dynamically based on actual extraction results
            if document_quality == "empty":
                # Truly empty: no content, no fields, no pages
                if is_truly_empty:
                    overall_confidence = 0.0  # Completely empty
                else:
                    # Has some content but no extractable fields
                    # Base confidence on content quality
                    overall_confidence = content_quality_score * 0.1  # Max 10% for content-only docs
                confidence_level = "low"
            elif document_quality == "partial":
                # Calculate based on field completeness and extraction confidence
                overall_confidence = (extraction_confidence * 0.6) + (field_completeness_ratio * 0.4)
                confidence_level = "low" if overall_confidence < 0.7 else "medium"
            elif document_quality == "mostly_complete":
                # Mostly complete - slight penalty for missing fields
                missing_field_penalty = fields_missing / expected_fields if expected_fields > 0 else 0.0
                overall_confidence = extraction_confidence * (1.0 - missing_field_penalty * 0.1)
                confidence_level = "medium" if overall_confidence < 0.9 else "high"
            else:
                # Complete document - use extraction confidence directly
                overall_confidence = extraction_confidence
                confidence_level = "low" if overall_confidence < 0.7 else ("medium" if overall_confidence < 0.9 else "high")
            
            logger.info(f"Document parsed. Quality: {document_quality}, Extraction confidence: {extraction_confidence:.2f}, Overall: {overall_confidence:.2f} ({confidence_level})")
            
            return {
                "section": section,
                "extracted_fields": extracted_fields,
                "overall_confidence": overall_confidence,
                "confidence_level": confidence_level,
                "extraction_confidence": extraction_confidence,
                "field_count": fields_with_confidence,
                "fields_found": fields_found,
                "fields_missing": fields_missing,
                "document_quality": document_quality,
                "has_content": has_content,
                "parsing_completed": True,
                # Add content quality metrics for dynamic confidence calculation:
                "content_length": content_length,
                "pages": pages,
                "content_quality_score": content_quality_score,
                "field_completeness_ratio": field_completeness_ratio,
                "is_truly_empty": is_truly_empty
            }
            
        except DocumentParsingError:
            raise
        except Exception as e:
            logger.error(f"Document parsing failed: {str(e)}")
            raise DocumentParsingError(f"Failed to parse {section} document: {str(e)}")


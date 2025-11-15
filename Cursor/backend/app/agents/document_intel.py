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
                "You are responsible for extracting structured data from vendor documents (PDFs, images).",
                "Use Azure Document Intelligence to parse documents with high accuracy.",
                "Extract data for specific sections: business_details, banking_details, contact_details, compliance.",
                "Handle document quality issues gracefully - provide confidence scores for extracted fields.",
                "Remember document processing patterns per vendor to improve accuracy over time.",
                "Validate extracted data format and flag fields that require manual review.",
                "Support multiple document formats and handle edge cases like scanned documents, poor quality images, or multi-page documents."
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
            
            # Calculate overall confidence
            total_confidence = 0
            field_count = 0
            
            for field_name, field_data in extracted.items():
                if field_data and isinstance(field_data, dict):
                    confidence = field_data.get("confidence", 0)
                    if confidence > 0:
                        total_confidence += confidence
                        field_count += 1
            
            overall_confidence = total_confidence / field_count if field_count > 0 else 0.0
            
            logger.info(f"Document parsed. Overall confidence: {overall_confidence:.2f}")
            
            return {
                "section": section,
                "extracted_fields": extracted,
                "overall_confidence": overall_confidence,
                "field_count": field_count,
                "parsing_completed": True
            }
            
        except DocumentParsingError:
            raise
        except Exception as e:
            logger.error(f"Document parsing failed: {str(e)}")
            raise DocumentParsingError(f"Failed to parse {section} document: {str(e)}")


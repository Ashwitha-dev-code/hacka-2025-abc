"""
Validation Agent
Cross-references form data with extracted PDF data
Validates business rules and compliance requirements
"""

from agno.agent import Agent
from typing import Dict, Any, List, Optional
from fuzzywuzzy import fuzz
from datetime import datetime, date
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

# Try to import Agno tools (optional dependency)
try:
    from agno.tools.duckduckgo import DuckDuckGoTools
    WEB_SEARCH_AVAILABLE = True
except ImportError:
    WEB_SEARCH_AVAILABLE = False
    logger.warning("DuckDuckGoTools not available - web search features disabled")


class ValidationAgent(Agent):
    """
    Validation Agent
    Validates vendor data for accuracy and compliance
    """
    
    def __init__(
        self,
        db=None,
        enable_user_memories=False,
        tool_call_limit=None,
        enable_web_search: bool = False
    ):
        # Prepare tools list
        tools = []
        if enable_web_search and WEB_SEARCH_AVAILABLE:
            tools.append(DuckDuckGoTools())
            logger.info("ValidationAgent initialized with web search capabilities")
        
        super().__init__(
            name="ValidationAgent",
            role="Data Quality & Compliance Auditor",
            description="Validates vendor data and compliance requirements",
            tools=tools if tools else None,
            instructions=[
                "You are responsible for ensuring data accuracy and regulatory compliance in vendor onboarding.",
                "Compare form data against extracted PDF data to identify discrepancies.",
                "Calculate confidence scores for each field match (0.0 to 1.0).",
                "Flag mismatches with detailed explanations and suggested corrections.",
                "Validate business rules: required fields, format compliance, data ranges, and regulatory requirements.",
                "Remember common validation patterns per vendor to reduce false positives over time.",
                "Provide actionable feedback - not just errors, but specific guidance on how to fix issues.",
                "Prioritize critical compliance fields (tax IDs, banking details, certifications) for thorough validation.",
                "",
                "## Validation Rules:",
                "- Use fuzzy matching with 85% threshold for text comparisons",
                "- Normalize strings (lowercase, trim whitespace) before comparison",
                "- Handle date formats consistently (ISO 8601 preferred)",
                "- Validate numeric fields (account numbers, tax IDs) for format and length",
                "- Cross-reference related fields (e.g., account holder name vs business name)",
                "- Check for required fields based on vendor category and jurisdiction",
                "",
                "## Industry-Specific Compliance Requirements:",
                "- Financial Services: Validate licenses, insurance, and regulatory certifications",
                "- Healthcare: Check HIPAA compliance, medical licenses, and insurance",
                "- Construction: Verify contractor licenses, bonding, and safety certifications",
                "- Technology: Validate data security certifications (ISO 27001, SOC 2)",
                "- General: Tax ID validation, business registration, and insurance expiry dates",
                "",
                "## Data Quality Standards:",
                "- Confidence scores: >0.95 = high confidence, 0.85-0.95 = medium, <0.85 = low",
                "- Flag fields with confidence <0.85 for manual review",
                "- Require exact match for critical fields (tax IDs, account numbers)",
                "- Allow fuzzy matching for names and addresses (account for OCR errors)",
                "- Validate date formats and ensure future dates for expiry fields",
                "",
                "## Cross-Validation Strategies:",
                "- Compare business name across all sections (business, banking, contact)",
                "- Validate address consistency (physical vs mailing)",
                "- Cross-check contact information (email domains, phone formats)",
                "- Verify banking details match business registration",
                "- Ensure compliance certifications are current and valid",
                "",
                "## Error Recovery:",
                "- If document extraction fails, flag for manual review but continue validation",
                "- If confidence is low, provide specific guidance on what to check",
                "- Learn from vendor corrections to improve future validations",
                "- Store validation patterns in agent memories for vendor-specific rules",
                "",
                "## Web Search Capabilities (if enabled):",
                "- Use web search to verify business registration numbers and tax IDs",
                "- Verify company information against public databases",
                "- Check compliance certifications against issuing authority websites",
                "- Validate banking information format against bank standards",
                "- Search for vendor reputation and business history when needed",
                "- Always cite sources when using web search results"
            ],
            expected_output="JSON object with validation_status, confidence_scores, mismatches array, and compliance_check_results",
            db=db,
            enable_user_memories=enable_user_memories,
            tool_call_limit=tool_call_limit,
            add_name_to_context=True,
            add_datetime_to_context=True,
            markdown=False
        )
    
    def _get_field_importance(self, section: str, field_name: str) -> float:
        """
        Get field importance weight for confidence calculation
        
        Returns:
            Weight between 0.0 (optional) and 1.0 (critical)
        """
        # Critical fields - higher weight
        critical_fields = {
            "business": ["legal_business_name", "business_registration_number", "business_type"],
            "contact": ["primary_contact_name", "email_address", "phone_number"],
            "banking": ["account_holder_name", "account_number", "bank_name"],
            "compliance": ["tax_identification_number", "business_license_number"]
        }
        
        # Optional fields - lower weight
        optional_fields = {
            "business": ["number_of_employees"],
            "contact": ["secondary_contact_name", "secondary_contact_email", "website"],
            "banking": ["iban", "currency"],
            "compliance": ["industry_certifications"]
        }
        
        section_fields = critical_fields.get(section, [])
        if field_name in section_fields:
            return 1.0  # Critical field
        
        section_optional = optional_fields.get(section, [])
        if field_name in section_optional:
            return 0.5  # Optional field
        
        return 0.75  # Standard field (default)
    
    def _categorize_confidence_level(self, confidence: float) -> str:
        """
        Categorize confidence score into low/medium/high
        
        Args:
            confidence: Confidence score (0.0 to 1.0)
            
        Returns:
            "low" | "medium" | "high"
        """
        if confidence < 0.7:
            return "low"
        elif confidence < 0.9:
            return "medium"
        else:
            return "high"
    
    async def validate_section(
        self,
        section: str,
        form_data: Dict[str, Any],
        extracted_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate form data against extracted PDF data with enhanced confidence scoring
        
        Args:
            section: Form section name
            form_data: User-submitted form data
            extracted_data: Data extracted from PDF (includes document_quality, confidence_level, etc.)
        
        Returns:
            Validation results with confidence scores, levels, and mismatches
        """
        try:
            logger.info(f"Validating section: {section}")
            
            # Get document quality and extraction metadata
            document_quality = extracted_data.get("document_quality", "unknown")
            extraction_confidence = extracted_data.get("extraction_confidence", 0.0)
            fields_found = extracted_data.get("fields_found", 0)
            fields_missing = extracted_data.get("fields_missing", 0)
            has_content = extracted_data.get("has_content", False)
            content_length = extracted_data.get("content_length", 0)
            pages = extracted_data.get("pages", 0)
            content_quality_score = extracted_data.get("content_quality_score", 0.0)
            field_completeness_ratio = extracted_data.get("field_completeness_ratio", 0.0)
            is_truly_empty = extracted_data.get("is_truly_empty", False)
            
            # Calculate expected fields count for completeness calculations
            # This is approximate - actual expected fields vary by section
            expected_fields = fields_found + fields_missing if (fields_found + fields_missing) > 0 else 1
            
            extracted_fields = extracted_data.get("extracted_fields", {})
            
            matching_fields = []
            mismatches = []
            field_validations = []
            matched_fields_weighted = []
            missing_fields_weighted = []
            
            # Cross-reference each form field with extracted data
            for form_field, form_value in form_data.items():
                # Skip file uploads and None values
                if form_value is None or form_field.endswith("_pdf"):
                    continue
                
                field_weight = self._get_field_importance(section, form_field)
                
                # Get extracted value for this field
                extracted_field_data = extracted_fields.get(form_field)
                
                if not extracted_field_data or extracted_field_data.get("value") is None:
                    # Field not found in document
                    # Calculate confidence dynamically based on document quality metrics
                    if document_quality == "empty":
                        # Calculate based on actual document state
                        if is_truly_empty:
                            field_confidence = 0.0  # Truly empty
                        else:
                            # Has content but field missing - base on content quality
                            content_ratio = min(content_length / 500.0, 1.0) if has_content else 0.0
                            field_confidence = content_ratio * 0.05  # Max 5% for content-only
                        status = "missing_in_empty_document"
                    elif not has_content:
                        # Document has no content at all
                        field_confidence = 0.0
                        status = "missing_in_empty_document"
                    else:
                        # Document has content but field missing - moderate penalty
                        # Base penalty on how many fields were found vs expected
                        field_confidence = 0.5 * field_completeness_ratio  # Scale based on completeness
                        status = "missing_in_document"
                    
                    field_validations.append({
                        "field": form_field,
                        "status": status,
                        "form_value": str(form_value),
                        "extracted_value": None,
                        "extraction_confidence": 0.0,
                        "match_score": 0.0,
                        "confidence": field_confidence,
                        "weight": field_weight,
                        "is_missing": True
                    })
                    missing_fields_weighted.append(field_weight)
                    continue
                
                extracted_value = extracted_field_data["value"]
                extraction_confidence_field = extracted_field_data.get("confidence", 0.0)
                
                # Fuzzy match comparison
                match_score = self._fuzzy_match(str(form_value), str(extracted_value))
                
                # Combined confidence: extraction confidence * match score
                # This gives higher confidence when both extraction and match are good
                combined_confidence = (extraction_confidence_field * 0.4) + (match_score * 0.6)
                
                field_validation = {
                    "field": form_field,
                    "form_value": str(form_value),
                    "extracted_value": str(extracted_value),
                    "extraction_confidence": extraction_confidence_field,
                    "match_score": match_score,
                    "confidence": combined_confidence,
                    "weight": field_weight,
                    "is_missing": False
                }
                
                # Threshold for matching (85%)
                if match_score >= 0.85:
                    field_validation["status"] = "match"
                    matching_fields.append(form_field)
                    matched_fields_weighted.append(combined_confidence * field_weight)
                else:
                    field_validation["status"] = "mismatch"
                    mismatches.append({
                        "field": form_field,
                        "form_value": str(form_value),
                        "document_value": str(extracted_value),
                        "match_score": match_score,
                        "extraction_confidence": extraction_confidence_field
                    })
                    matched_fields_weighted.append(combined_confidence * field_weight)
                
                field_validations.append(field_validation)
            
            # Calculate weighted confidence score
            # Only include fields that were found in document (not missing)
            found_fields_confidence = sum(matched_fields_weighted) if matched_fields_weighted else 0.0
            total_weight_found = sum(f["weight"] for f in field_validations if not f.get("is_missing", False))
            
            if total_weight_found > 0:
                weighted_confidence = found_fields_confidence / total_weight_found
            else:
                # No fields found - calculate based on document quality metrics
                if document_quality == "empty":
                    if is_truly_empty:
                        weighted_confidence = 0.0  # Truly empty
                    else:
                        # Has content but no extractable fields
                        weighted_confidence = content_quality_score * 0.05  # Max 5%
                else:
                    weighted_confidence = 0.0  # Document has content but no matching fields
            
            # Calculate match confidence (average of match scores for found fields)
            match_scores = [v["match_score"] for v in field_validations if not v.get("is_missing", False)]
            match_confidence = sum(match_scores) / len(match_scores) if match_scores else 0.0
            
            # Calculate overall confidence dynamically using all available metrics
            if document_quality == "empty":
                # Truly empty document
                if is_truly_empty and extraction_confidence == 0.0:
                    overall_confidence = 0.0  # Completely empty, no validation possible
                else:
                    # Has some content but no extractable fields
                    # Factor in: content quality, extraction attempts, field completeness
                    content_factor = content_quality_score if has_content else 0.0
                    extraction_factor = extraction_confidence if extraction_confidence > 0 else 0.0
                    completeness_factor = field_completeness_ratio
                    
                    # Weighted combination (heavily penalize missing fields)
                    overall_confidence = (
                        content_factor * 0.3 +
                        extraction_factor * 0.2 +
                        completeness_factor * 0.5
                    ) * 0.1  # Scale down to max 10% for empty documents
            elif document_quality == "partial":
                # Partial document - use weighted combination of all factors
                completeness = fields_found / (fields_found + fields_missing) if (fields_found + fields_missing) > 0 else 0.0
                overall_confidence = (
                    weighted_confidence * 0.5 +
                    match_confidence * 0.3 +
                    completeness * 0.2
                )
            else:
                # Complete or mostly complete - use weighted confidence and match confidence
                overall_confidence = (weighted_confidence * 0.6) + (match_confidence * 0.4)
            
            # Categorize confidence level
            confidence_level = self._categorize_confidence_level(overall_confidence)
            
            # Additional business rule validations for specific sections
            business_rule_issues = await self._validate_business_rules(section, form_data)
            
            # Determine if follow-up needed
            requires_followup = (
                len(mismatches) > 0 or
                overall_confidence < 0.85 or
                len(business_rule_issues) > 0 or
                confidence_level == "low"
            )
            
            validation_result = {
                "section": section,
                "overall_confidence": overall_confidence,
                "confidence_level": confidence_level,
                "extraction_confidence": extraction_confidence,
                "match_confidence": match_confidence,
                "weighted_confidence": weighted_confidence,
                "document_quality": document_quality,
                "fields_found_count": fields_found,
                "fields_missing_count": fields_missing,
                "matching_fields": matching_fields,
                "mismatches": mismatches,
                "field_validations": field_validations,
                "business_rule_issues": business_rule_issues,
                "requires_followup": requires_followup,
                "has_mismatches": len(mismatches) > 0,
                "issues": [m["field"] for m in mismatches] + business_rule_issues,
                "validation_passed": overall_confidence >= 0.85 and len(business_rule_issues) == 0 and confidence_level != "low"
            }
            
            logger.info(f"Validation completed for {section}. Quality: {document_quality}, Confidence: {overall_confidence:.2f} ({confidence_level}), Mismatches: {len(mismatches)}")
            
            return validation_result
            
        except Exception as e:
            logger.error(f"Validation failed: {str(e)}")
            raise
    
    def _fuzzy_match(self, str1: str, str2: str) -> float:
        """
        Calculate fuzzy match score between two strings
        
        Args:
            str1: First string
            str2: Second string
        
        Returns:
            Match score (0.0 to 1.0)
        """
        # Normalize strings
        str1_normalized = str1.lower().strip()
        str2_normalized = str2.lower().strip()
        
        # Use fuzzywuzzy for similarity
        ratio = fuzz.ratio(str1_normalized, str2_normalized)
        return ratio / 100.0
    
    async def _validate_business_rules(
        self,
        section: str,
        form_data: Dict[str, Any]
    ) -> List[str]:
        """
        Validate business-specific rules
        
        Args:
            section: Form section
            form_data: Form data
        
        Returns:
            List of business rule violation issues
        """
        issues = []
        
        try:
            if section == "banking":
                # Account holder must match business name
                # This check requires business name from vendor record
                pass
            
            elif section == "compliance":
                # Validate expiry dates are in future
                license_expiry = form_data.get("license_expiry_date")
                insurance_expiry = form_data.get("insurance_expiry_date")
                
                today = datetime.now().date()
                
                if license_expiry:
                    if isinstance(license_expiry, str):
                        license_expiry = datetime.fromisoformat(license_expiry).date()
                    
                    if license_expiry <= today:
                        issues.append("license_expiry_date")
                
                if insurance_expiry:
                    if isinstance(insurance_expiry, str):
                        insurance_expiry = datetime.fromisoformat(insurance_expiry).date()
                    
                    if insurance_expiry <= today:
                        issues.append("insurance_expiry_date")
        
        except Exception as e:
            logger.warning(f"Business rule validation encountered error: {str(e)}")
        
        return issues


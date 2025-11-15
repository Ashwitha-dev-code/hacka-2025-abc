"""
Validation Agent
Cross-references form data with extracted PDF data
Validates business rules and compliance requirements
"""

from agno.agent import Agent
from typing import Dict, Any, List
from fuzzywuzzy import fuzz
from datetime import datetime, date
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class ValidationAgent(Agent):
    """
    Validation Agent
    Validates vendor data for accuracy and compliance
    """
    
    def __init__(
        self,
        db=None,
        enable_user_memories=False,
        tool_call_limit=None
    ):
        super().__init__(
            name="ValidationAgent",
            role="Data Quality & Compliance Auditor",
            description="Validates vendor data and compliance requirements",
            instructions=[
                "You are responsible for ensuring data accuracy and regulatory compliance.",
                "Compare form data against extracted PDF data to identify discrepancies.",
                "Calculate confidence scores for each field match (0.0 to 1.0).",
                "Flag mismatches with detailed explanations and suggested corrections.",
                "Validate business rules: required fields, format compliance, data ranges, and regulatory requirements.",
                "Remember common validation patterns per vendor to reduce false positives over time.",
                "Provide actionable feedback - not just errors, but specific guidance on how to fix issues.",
                "Prioritize critical compliance fields (tax IDs, banking details, certifications) for thorough validation."
            ],
            expected_output="JSON object with validation_status, confidence_scores, mismatches array, and compliance_check_results",
            db=db,
            enable_user_memories=enable_user_memories,
            tool_call_limit=tool_call_limit,
            add_name_to_context=True,
            add_datetime_to_context=True,
            markdown=False
        )
    
    async def validate_section(
        self,
        section: str,
        form_data: Dict[str, Any],
        extracted_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate form data against extracted PDF data
        
        Args:
            section: Form section name
            form_data: User-submitted form data
            extracted_data: Data extracted from PDF
        
        Returns:
            Validation results with confidence scores and mismatches
        """
        try:
            logger.info(f"Validating section: {section}")
            
            extracted_fields = extracted_data.get("extracted_fields", {})
            
            matching_fields = []
            mismatches = []
            field_validations = []
            
            # Cross-reference each form field with extracted data
            for form_field, form_value in form_data.items():
                # Skip file uploads and None values
                if form_value is None or form_field.endswith("_pdf"):
                    continue
                
                # Get extracted value for this field
                extracted_field_data = extracted_fields.get(form_field)
                
                if not extracted_field_data or not extracted_field_data.get("value"):
                    # Field not found in document
                    field_validations.append({
                        "field": form_field,
                        "status": "not_found_in_document",
                        "form_value": str(form_value),
                        "extracted_value": None,
                        "confidence": 0.0,
                        "match_score": 0.0
                    })
                    continue
                
                extracted_value = extracted_field_data["value"]
                extraction_confidence = extracted_field_data.get("confidence", 0.0)
                
                # Fuzzy match comparison
                match_score = self._fuzzy_match(str(form_value), str(extracted_value))
                
                field_validation = {
                    "field": form_field,
                    "form_value": str(form_value),
                    "extracted_value": str(extracted_value),
                    "confidence": extraction_confidence,
                    "match_score": match_score
                }
                
                # Threshold for matching (85%)
                if match_score >= 0.85:
                    field_validation["status"] = "match"
                    matching_fields.append(form_field)
                else:
                    field_validation["status"] = "mismatch"
                    mismatches.append({
                        "field": form_field,
                        "form_value": str(form_value),
                        "document_value": str(extracted_value),
                        "match_score": match_score
                    })
                
                field_validations.append(field_validation)
            
            # Calculate overall validation score
            if field_validations:
                overall_score = sum(
                    v["match_score"] for v in field_validations
                ) / len(field_validations)
            else:
                overall_score = 0.0
            
            # Additional business rule validations for specific sections
            business_rule_issues = await self._validate_business_rules(section, form_data)
            
            # Determine if follow-up needed
            requires_followup = (
                len(mismatches) > 0 or
                overall_score < 0.85 or
                len(business_rule_issues) > 0
            )
            
            validation_result = {
                "section": section,
                "overall_confidence": overall_score,
                "matching_fields": matching_fields,
                "mismatches": mismatches,
                "field_validations": field_validations,
                "business_rule_issues": business_rule_issues,
                "requires_followup": requires_followup,
                "has_mismatches": len(mismatches) > 0,
                "issues": [m["field"] for m in mismatches] + business_rule_issues,
                "validation_passed": overall_score >= 0.85 and len(business_rule_issues) == 0
            }
            
            logger.info(f"Validation completed for {section}. Score: {overall_score:.2f}, Mismatches: {len(mismatches)}")
            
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


"""
Comprehensive Validation Agent
Validates complete vendor submission across all forms for consistency, business rules, completeness, and quality
"""

from agno.agent import Agent
from typing import Dict, Any, List
from fuzzywuzzy import fuzz
from datetime import datetime, date
import re
import logging

logger = logging.getLogger(__name__)


class ComprehensiveValidationAgent(Agent):
    """
    Comprehensive Validation Agent
    Validates complete vendor submission across all forms
    """
    
    def __init__(
        self,
        db=None,
        enable_user_memories=False,
        tool_call_limit=None
    ):
        super().__init__(
            name="ComprehensiveValidationAgent",
            role="Cross-Form Data Integrity Auditor",
            description="Validates complete vendor submission for cross-form consistency, business rules, completeness, and quality",
            instructions=[
                "You are responsible for ensuring data integrity across all vendor onboarding forms.",
                "Validate cross-form consistency: business names, emails, addresses, tax IDs should match across forms.",
                "Enforce business rules: license expiry > insurance expiry, account holder matches business name, etc.",
                "Check data completeness: all required fields present, no null values in critical fields.",
                "Validate data quality: phone formats, email formats, URL formats, IBAN/SWIFT codes.",
                "Provide detailed issue reports with severity levels (error, warning, info) and suggested fixes.",
                "Calculate overall confidence score based on all validation checks.",
                "Prioritize critical issues that could cause compliance or payment problems."
            ],
            expected_output="JSON object with validation_passed, overall_confidence, issue breakdowns by type, and detailed check results",
            db=db,
            enable_user_memories=enable_user_memories,
            tool_call_limit=tool_call_limit,
            add_name_to_context=True,
            add_datetime_to_context=True,
            markdown=False
        )
    
    async def validate_complete_submission(
        self,
        vendor_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Run all validation checks on complete vendor submission
        
        Args:
            vendor_data: Complete vendor document from Cosmos DB
        
        Returns:
            Comprehensive validation results
        """
        try:
            logger.info(f"Starting comprehensive validation for vendor: {vendor_data.get('id')}")
            
            # Run all validation checks
            cross_form_issues = await self.check_cross_form_consistency(vendor_data)
            business_rule_issues = await self.check_business_rules(vendor_data)
            completeness_issues = await self.check_data_completeness(vendor_data)
            quality_issues = await self.check_data_quality(vendor_data)
            
            # Combine all issues
            all_issues = cross_form_issues + business_rule_issues + completeness_issues + quality_issues
            
            # Calculate overall confidence
            # Start with 1.0, deduct points for each issue
            # Critical errors: -0.1 each, warnings: -0.05 each, info: -0.01 each
            overall_confidence = 1.0
            critical_count = sum(1 for issue in all_issues if issue.get("severity") == "error")
            warning_count = sum(1 for issue in all_issues if issue.get("severity") == "warning")
            info_count = sum(1 for issue in all_issues if issue.get("severity") == "info")
            
            overall_confidence -= (critical_count * 0.1)
            overall_confidence -= (warning_count * 0.05)
            overall_confidence -= (info_count * 0.01)
            overall_confidence = max(0.0, min(1.0, overall_confidence))  # Clamp between 0 and 1
            
            # Determine if validation passed (no critical errors)
            validation_passed = critical_count == 0
            
            # Build checks performed dictionary
            checks_performed = {
                "cross_form_consistency": len(cross_form_issues) == 0,
                "business_rules": len(business_rule_issues) == 0,
                "data_completeness": len(completeness_issues) == 0,
                "data_quality": len(quality_issues) == 0
            }
            
            result = {
                "validation_passed": validation_passed,
                "overall_confidence": overall_confidence,
                "cross_form_issues": cross_form_issues,
                "business_rule_issues": business_rule_issues,
                "completeness_issues": completeness_issues,
                "quality_issues": quality_issues,
                "total_issues": len(all_issues),
                "critical_issues": critical_count,
                "warnings": warning_count,
                "checks_performed": checks_performed,
                "validated_at": datetime.utcnow().isoformat()
            }
            
            logger.info(f"Comprehensive validation completed. Passed: {validation_passed}, Confidence: {overall_confidence:.2f}, Issues: {len(all_issues)}")
            
            return result
            
        except Exception as e:
            logger.error(f"Comprehensive validation failed: {str(e)}", exc_info=True)
            raise
    
    async def check_cross_form_consistency(
        self,
        vendor_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Check consistency across different forms
        
        Args:
            vendor_data: Complete vendor document
        
        Returns:
            List of consistency issues
        """
        issues = []
        
        try:
            business_details = vendor_data.get("business_details", {})
            contact_details = vendor_data.get("contact_details", {})
            banking_details = vendor_data.get("banking_details", {})
            compliance_details = vendor_data.get("compliance_details", {})
            
            # 1. Business name consistency: business_details.legal_business_name vs banking_details.account_holder_name
            if business_details and banking_details:
                business_name = business_details.get("legal_business_name", "").strip()
                account_holder = banking_details.get("account_holder_name", "").strip()
                
                if business_name and account_holder:
                    match_score = self._fuzzy_match(business_name, account_holder)
                    if match_score < 0.85:
                        issues.append({
                            "issue_type": "cross_form",
                            "field": "account_holder_name",
                            "message": f"Account holder name '{account_holder}' does not match business name '{business_name}' (similarity: {match_score:.1%})",
                            "severity": "error",
                            "suggested_fix": f"Ensure account holder name matches the legal business name: '{business_name}'"
                        })
            
            # 2. Email consistency: contact_details.email_address vs vendor_email
            if contact_details:
                contact_email = contact_details.get("email_address", "").strip().lower()
                vendor_email = vendor_data.get("vendor_email", "").strip().lower()
                
                if contact_email and vendor_email and contact_email != vendor_email:
                    issues.append({
                        "issue_type": "cross_form",
                        "field": "email_address",
                        "message": f"Contact email '{contact_email}' does not match vendor email '{vendor_email}'",
                        "severity": "warning",
                        "suggested_fix": "Consider using the same email address for consistency, or ensure both emails are valid"
                    })
            
            # 3. Tax ID consistency: compliance_details.tax_identification_number vs business_details.business_registration_number
            if business_details and compliance_details:
                registration_number = business_details.get("business_registration_number", "").strip().upper()
                tax_id = compliance_details.get("tax_identification_number", "").strip().upper()
                
                if registration_number and tax_id:
                    # Check if they're similar (fuzzy match) or if one contains the other
                    match_score = self._fuzzy_match(registration_number, tax_id)
                    if match_score < 0.7 and registration_number not in tax_id and tax_id not in registration_number:
                        issues.append({
                            "issue_type": "cross_form",
                            "field": "tax_identification_number",
                            "message": f"Tax ID '{tax_id}' differs significantly from business registration number '{registration_number}'",
                            "severity": "warning",
                            "suggested_fix": "Verify that the tax identification number matches the business registration number"
                        })
            
            # 4. Address consistency (if provided in multiple forms)
            # This is optional, as addresses might differ (headquarters vs mailing address)
            # We'll skip this check for now
            
        except Exception as e:
            logger.warning(f"Cross-form consistency check encountered error: {str(e)}")
        
        return issues
    
    async def check_business_rules(
        self,
        vendor_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Validate business rules
        
        Args:
            vendor_data: Complete vendor document
        
        Returns:
            List of business rule violations
        """
        issues = []
        
        try:
            compliance_details = vendor_data.get("compliance_details", {})
            business_details = vendor_data.get("business_details", {})
            banking_details = vendor_data.get("banking_details", {})
            
            # 1. License expiry date > Insurance expiry date
            if compliance_details:
                license_expiry_str = compliance_details.get("license_expiry_date")
                insurance_expiry_str = compliance_details.get("insurance_expiry_date")
                
                if license_expiry_str and insurance_expiry_str:
                    try:
                        # Parse dates (handle both date objects and ISO strings)
                        if isinstance(license_expiry_str, str):
                            license_expiry = datetime.fromisoformat(license_expiry_str.replace('Z', '+00:00')).date()
                        else:
                            license_expiry = license_expiry_str
                        
                        if isinstance(insurance_expiry_str, str):
                            insurance_expiry = datetime.fromisoformat(insurance_expiry_str.replace('Z', '+00:00')).date()
                        else:
                            insurance_expiry = insurance_expiry_str
                        
                        if license_expiry <= insurance_expiry:
                            issues.append({
                                "issue_type": "business_rule",
                                "field": "license_expiry_date",
                                "message": f"License expiry date ({license_expiry}) should be after insurance expiry date ({insurance_expiry})",
                                "severity": "warning",
                                "suggested_fix": "Verify that the license expiry date is correct. Typically, business licenses expire after insurance policies."
                            })
                    except (ValueError, AttributeError) as e:
                        logger.warning(f"Error parsing expiry dates: {str(e)}")
            
            # 2. Year established < current year
            if business_details:
                year_established = business_details.get("year_established")
                current_year = datetime.now().year
                
                if year_established and year_established >= current_year:
                    issues.append({
                        "issue_type": "business_rule",
                        "field": "year_established",
                        "message": f"Year established ({year_established}) should be before current year ({current_year})",
                        "severity": "error",
                        "suggested_fix": f"Please provide the correct year when the business was established (must be before {current_year})"
                    })
            
            # 3. All expiry dates in future (double-check)
            if compliance_details:
                today = datetime.now().date()
                
                license_expiry_str = compliance_details.get("license_expiry_date")
                insurance_expiry_str = compliance_details.get("insurance_expiry_date")
                
                for expiry_str, field_name in [(license_expiry_str, "license_expiry_date"), (insurance_expiry_str, "insurance_expiry_date")]:
                    if expiry_str:
                        try:
                            if isinstance(expiry_str, str):
                                expiry_date = datetime.fromisoformat(expiry_str.replace('Z', '+00:00')).date()
                            else:
                                expiry_date = expiry_str
                            
                            if expiry_date < today:
                                issues.append({
                                    "issue_type": "business_rule",
                                    "field": field_name,
                                    "message": f"{field_name.replace('_', ' ').title()} ({expiry_date}) is in the past",
                                    "severity": "error",
                                    "suggested_fix": f"Please provide a valid future expiry date for {field_name.replace('_', ' ')}"
                                })
                        except (ValueError, AttributeError):
                            pass
            
            # 4. Banking currency format (already validated in model, but double-check)
            if banking_details:
                currency = banking_details.get("currency", "")
                if currency and not re.match(r'^[A-Z]{3}$', currency):
                    issues.append({
                        "issue_type": "business_rule",
                        "field": "currency",
                        "message": f"Currency code '{currency}' is not a valid 3-letter ISO code",
                        "severity": "error",
                        "suggested_fix": "Please provide a valid 3-letter ISO currency code (e.g., USD, EUR, INR)"
                    })
            
        except Exception as e:
            logger.warning(f"Business rule validation encountered error: {str(e)}")
        
        return issues
    
    async def check_data_completeness(
        self,
        vendor_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Check data completeness
        
        Args:
            vendor_data: Complete vendor document
        
        Returns:
            List of completeness issues
        """
        issues = []
        
        try:
            # Check if all 4 forms are completed
            required_forms = ["business_details", "contact_details", "banking_details", "compliance_details"]
            
            for form_name in required_forms:
                form_data = vendor_data.get(form_name)
                form_completed_flag = vendor_data.get(f"{form_name}_completed", False)
                
                if not form_completed_flag or not form_data:
                    issues.append({
                        "issue_type": "completeness",
                        "field": form_name,
                        "message": f"{form_name.replace('_', ' ').title()} form is not completed",
                        "severity": "error",
                        "suggested_fix": f"Please complete the {form_name.replace('_', ' ')} form"
                    })
                    continue
                
                # Check for null/empty values in required fields
                if isinstance(form_data, dict):
                    for field_name, field_value in form_data.items():
                        # Skip document_url and other metadata fields
                        if field_name in ["document_url", "completed_at", "validation_results"]:
                            continue
                        
                        if field_value is None or (isinstance(field_value, str) and not field_value.strip()):
                            issues.append({
                                "issue_type": "completeness",
                                "field": f"{form_name}.{field_name}",
                                "message": f"Required field '{field_name}' in {form_name} is empty",
                                "severity": "error",
                                "suggested_fix": f"Please provide a value for {field_name.replace('_', ' ')}"
                            })
            
            # Check for document URLs
            for form_name in required_forms:
                form_data = vendor_data.get(form_name)
                if form_data and isinstance(form_data, dict):
                    document_url = form_data.get("document_url")
                    if not document_url:
                        issues.append({
                            "issue_type": "completeness",
                            "field": f"{form_name}.document_url",
                            "message": f"Document URL missing for {form_name}",
                            "severity": "warning",
                            "suggested_fix": f"Please ensure a document was uploaded for {form_name.replace('_', ' ')}"
                        })
            
        except Exception as e:
            logger.warning(f"Data completeness check encountered error: {str(e)}")
        
        return issues
    
    async def check_data_quality(
        self,
        vendor_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Check data quality (formats, patterns)
        
        Args:
            vendor_data: Complete vendor document
        
        Returns:
            List of quality issues
        """
        issues = []
        
        try:
            contact_details = vendor_data.get("contact_details", {})
            banking_details = vendor_data.get("banking_details", {})
            
            # 1. Phone number format
            if contact_details:
                phone = contact_details.get("phone_number", "")
                if phone:
                    cleaned = re.sub(r'[\s\-\(\)]', '', phone)
                    if not re.match(r'^\+?\d{10,15}$', cleaned):
                        issues.append({
                            "issue_type": "quality",
                            "field": "phone_number",
                            "message": f"Phone number '{phone}' does not match expected format (10-15 digits with optional + prefix)",
                            "severity": "warning",
                            "suggested_fix": "Please provide phone number in format: +[country code][number] (e.g., +91 9876543210)"
                        })
            
            # 2. Email format (should be validated by Pydantic, but double-check)
            if contact_details:
                email = contact_details.get("email_address", "")
                if email and not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
                    issues.append({
                        "issue_type": "quality",
                        "field": "email_address",
                        "message": f"Email address '{email}' does not appear to be valid",
                        "severity": "error",
                        "suggested_fix": "Please provide a valid email address"
                    })
            
            # 3. Website URL format (if provided)
            if contact_details:
                website = contact_details.get("website")
                if website:
                    website_str = str(website)
                    if not re.match(r'^https?://[^\s/$.?#].[^\s]*$', website_str):
                        issues.append({
                            "issue_type": "quality",
                            "field": "website",
                            "message": f"Website URL '{website_str}' does not appear to be valid",
                            "severity": "warning",
                            "suggested_fix": "Please provide a valid URL starting with http:// or https://"
                        })
            
            # 4. IBAN format (if provided)
            if banking_details:
                iban = banking_details.get("iban")
                if iban:
                    cleaned_iban = re.sub(r'[\s\-]', '', iban.upper())
                    # Basic IBAN validation: starts with 2 letters (country code) + 2 digits (check digits) + alphanumeric
                    if not re.match(r'^[A-Z]{2}\d{2}[A-Z0-9]{1,30}$', cleaned_iban):
                        issues.append({
                            "issue_type": "quality",
                            "field": "iban",
                            "message": f"IBAN '{iban}' does not match expected format (CC12XXXXXXXXX)",
                            "severity": "warning",
                            "suggested_fix": "Please provide a valid IBAN format: 2-letter country code + 2 check digits + account identifier"
                        })
            
            # 5. SWIFT code format (already validated in model, but double-check)
            if banking_details:
                swift_code = banking_details.get("routing_swift_code", "")
                if swift_code:
                    cleaned_swift = re.sub(r'[\s\-]', '', swift_code.upper())
                    # SWIFT codes are 8 or 11 alphanumeric characters
                    if not re.match(r'^[A-Z]{4}[A-Z]{2}[A-Z0-9]{2}([A-Z0-9]{3})?$', cleaned_swift):
                        if not re.match(r'^[A-Z0-9]{6,15}$', cleaned_swift):
                            issues.append({
                                "issue_type": "quality",
                                "field": "routing_swift_code",
                                "message": f"SWIFT/routing code '{swift_code}' does not match expected format",
                                "severity": "warning",
                                "suggested_fix": "Please provide a valid SWIFT code (8 or 11 alphanumeric characters) or routing number"
                            })
            
        except Exception as e:
            logger.warning(f"Data quality check encountered error: {str(e)}")
        
        return issues
    
    def _fuzzy_match(self, str1: str, str2: str) -> float:
        """
        Calculate fuzzy match score between two strings
        
        Args:
            str1: First string
            str2: Second string
        
        Returns:
            Match score (0.0 to 1.0)
        """
        if not str1 or not str2:
            return 0.0
        
        # Normalize strings
        str1_normalized = str1.lower().strip()
        str2_normalized = str2.lower().strip()
        
        # Use fuzzywuzzy for similarity
        ratio = fuzz.ratio(str1_normalized, str2_normalized)
        return ratio / 100.0


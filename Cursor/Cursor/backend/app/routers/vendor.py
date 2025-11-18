"""
Vendor Onboarding Endpoints
Multi-step form submission with document validation
"""

from fastapi import APIRouter, Depends, File, UploadFile, Form, HTTPException, status, Cookie, Response, Body, Request
from fastapi.responses import StreamingResponse
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from typing import Optional, Dict, Any, List
from uuid import uuid4
from datetime import datetime, date
import logging
import json

from app.models.business_details import BusinessDetails, BusinessDetailsResponse
from app.models.contact_details import ContactDetails, ContactDetailsResponse
from app.models.banking_details import BankingDetails, BankingDetailsResponse
from app.models.compliance import ComplianceDetails, ComplianceDetailsResponse
from app.models.vendor_submission import VendorSubmissionDataResponse, FormSectionData, ComprehensiveValidationResponse
from app.agents import get_orchestrator, get_comprehensive_validation_agent
from app.core.security import verify_token
from app.core.exceptions import AuthenticationError, DocumentParsingError
from app.core.config import settings

logger = logging.getLogger(__name__)

# Field name mapping from backend to frontend
FIELD_NAME_MAPPING = {
    "legal_business_name": "legal_business_name",
    "business_registration_number": "business_registration_number",
    "business_type": "business_type",
    "year_established": "year_established",
    "business_address": "business_address",
    "industry_sector": "industry_sector",
    "number_of_employees": "number_of_employees",
    "primary_contact_name": "primary_contact_name",
    "job_title": "job_title",
    "email_address": "email_address",
    "phone_number": "phone_number",
    "secondary_contact_name": "secondary_contact_name",
    "secondary_contact_email": "secondary_contact_email",
    "website": "website",
    "bank_name": "bank_name",
    "account_holder_name": "account_holder_name",
    "account_number": "account_number",
    "account_type": "account_type",
    "routing_swift_code": "routing_swift_code",
    "iban": "iban",
    "payment_terms": "payment_terms",
    "currency": "currency",
    "tax_identification_number": "tax_identification_number",
    "business_license_number": "business_license_number",
    "license_expiry_date": "license_expiry_date",
    "insurance_provider": "insurance_provider",
    "insurance_policy_number": "insurance_policy_number",
    "insurance_expiry_date": "insurance_expiry_date",
    "industry_certifications": "industry_certifications",
}


def format_validation_errors(validation_error: ValidationError) -> List[Dict[str, str]]:
    """
    Format Pydantic ValidationError into structured field-specific errors.
    
    Args:
        validation_error: Pydantic ValidationError instance
        
    Returns:
        List of dictionaries with 'field' and 'message' keys
    """
    errors = []
    for error in validation_error.errors():
        field_path = ".".join(str(loc) for loc in error["loc"] if loc != "body")
        # Map backend field name to frontend field name
        field_name = FIELD_NAME_MAPPING.get(field_path, field_path)
        error_msg = error["msg"]
        
        # Enhance error messages with helpful guidance
        if "required" in error_msg.lower():
            error_msg = f"{field_name.replace('_', ' ').title()} is required"
        elif "string_type" in error_msg.lower() or "type_error" in error_msg.lower():
            error_msg = f"{field_name.replace('_', ' ').title()} must be a valid value"
        elif "value_error" in error_msg.lower():
            error_msg = f"Invalid {field_name.replace('_', ' ')} format"
        
        errors.append({
            "field": field_name,
            "message": error_msg
        })
    
    return errors


# Accepted file types for document uploads
ACCEPTED_FILE_TYPES = {
    "application/pdf": [".pdf"],
    "application/msword": [".doc"],
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": [".docx"],
    "image/jpeg": [".jpg", ".jpeg"],
    "image/png": [".png"],
}

# Maximum file size: 10MB (increased for images)
MAX_FILE_SIZE = 10 * 1024 * 1024


def validate_file_type(content_type: str) -> bool:
    """
    Validate if the uploaded file type is accepted.
    
    Args:
        content_type: MIME type of the uploaded file
        
    Returns:
        bool: True if file type is accepted, False otherwise
    """
    return content_type in ACCEPTED_FILE_TYPES


def validate_file_size(file_size: int, max_size: int = MAX_FILE_SIZE) -> bool:
    """
    Validate if the uploaded file size is within limits.
    
    Args:
        file_size: Size of the file in bytes
        max_size: Maximum allowed file size in bytes (default: 10MB)
        
    Returns:
        bool: True if file size is within limits, False otherwise
    """
    return file_size <= max_size


async def get_vendor_id_from_token(
    current_vendor: Dict[str, Any],
    cosmos_service
) -> str:
    """
    Extract vendor_id from JWT token, or look it up by email if missing.
    
    Args:
        current_vendor: JWT token payload from get_current_vendor
        cosmos_service: Cosmos DB service instance
    
    Returns:
        vendor_id: Vendor ID string
    
    Raises:
        HTTPException: If vendor_id cannot be found
    """
    vendor_id = current_vendor.get("vendor_id")
    vendor_email = current_vendor.get("email")
    
    # If vendor_id is None, look it up by email
    if not vendor_id and vendor_email:
        query = """
        SELECT * FROM c
        WHERE c.vendor_email = @email
        ORDER BY c.created_at DESC
        """
        params = [{"name": "@email", "value": vendor_email}]
        results = await cosmos_service.query_items(
            container_name=settings.COSMOS_CONTAINER_Vendordetails,
            query=query,
            parameters=params
        )
        if results:
            vendor_id = results[0]["id"]
    
    # Validate vendor_id exists
    if not vendor_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Vendor ID not found. Please ensure you are logged in with a valid vendor account."
        )
    
    return vendor_id

router = APIRouter()


async def get_current_vendor(access_token: Optional[str] = Cookie(None)) -> Dict[str, Any]:
    """
    Dependency to get current authenticated vendor
    """
    if not access_token:
        raise AuthenticationError("Not authenticated")
    
    payload = verify_token(access_token, token_type="access")
    if not payload:
        raise AuthenticationError("Invalid or expired token")
    
    return payload


@router.post(
    "/onboard/business",
    response_model=BusinessDetailsResponse,
    summary="Submit business details with PDF",
    description="Vendor submits business details form and Business.pdf document"
)
async def submit_business_details(
    legal_business_name: str = Form(...),
    business_registration_number: str = Form(...),
    business_type: str = Form(...),
    year_established: int = Form(...),
    business_address: str = Form(...),
    number_of_employees: Optional[int] = Form(None),
    industry_sector: str = Form(...),
    business_pdf: UploadFile = File(..., description="Business.pdf document"),
    current_vendor: Dict = Depends(get_current_vendor)
):
    """
    Submit business details with document validation
    
    Workflow:
    1. Validate form data (Pydantic)
    2. Upload PDF to Azure Blob Storage
    3. Trigger DocumentIntelligenceAgent
    4. Validate via ValidationAgent
    5. Store results in Cosmos DB
    """
    try:
        # Validate file type (PDF, Word, or Images)
        if not validate_file_type(business_pdf.content_type):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid file type. Accepted formats: PDF, Word (.doc, .docx), Images (.jpg, .jpeg, .png)"
            )
        
        # Validate file size (10MB max)
        content = await business_pdf.read()
        if not validate_file_size(len(content)):
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="File size exceeds 10MB limit"
            )
        
        # Create form data model
        form_data = BusinessDetails(
            legal_business_name=legal_business_name,
            business_registration_number=business_registration_number,
            business_type=business_type,
            year_established=year_established,
            business_address=business_address,
            number_of_employees=number_of_employees,
            industry_sector=industry_sector
        )
        
        # Upload PDF to blob storage
        from app.services.blob_service import get_blob_service
        from app.services.cosmos_service import get_cosmos_service
        blob_service = await get_blob_service()
        cosmos = await get_cosmos_service()
        
        # Get vendor_id from token, or look it up by email if not present
        vendor_id = await get_vendor_id_from_token(current_vendor, cosmos)
        
        # Preserve original file extension from filename
        import os
        original_filename = business_pdf.filename or "document"
        file_extension = os.path.splitext(original_filename)[1] or ".pdf"
        # Normalize extension to lowercase and ensure it starts with dot
        if not file_extension.startswith('.'):
            file_extension = '.' + file_extension
        file_extension = file_extension.lower()
        
        blob_name = f"{vendor_id}/business-details-{uuid4()}{file_extension}"
        
        blob_url = await blob_service.upload_document(
            file_content=content,
            blob_name=blob_name
        )
        
        logger.info(f"Business PDF uploaded: {blob_url}")
        
        # Get SAS URL for document processing
        sas_url = await blob_service.get_blob_url_with_sas(blob_name, expiry_hours=2)
        
        # Convert URLs to strings for JSON serialization
        blob_url_str = str(blob_url) if blob_url else None
        sas_url_str = str(sas_url) if sas_url else None
        
        # Orchestrate validation
        orchestrator = get_orchestrator()
        # Convert form_data to dict, ensuring HttpUrl fields are strings
        business_form_dict = form_data.model_dump(mode='json')  # This converts HttpUrl to str
        validation_result = await orchestrator.handle_document_submission(
            vendor_id=vendor_id,
            section="business",
            form_data=business_form_dict,
            document_url=sas_url_str
        )
        
        # Update vendor record
        from app.services.cosmos_service import get_cosmos_service
        cosmos = await get_cosmos_service()
        
        vendor = await cosmos.read_item(
            container_name=settings.COSMOS_CONTAINER_Vendordetails,
            item_id=vendor_id
        )
        
        # Convert form_data to dict, ensuring HttpUrl fields are strings
        business_data = form_data.model_dump(mode='json')  # This converts HttpUrl to str
        
        vendor["business_details"] = business_data
        vendor["business_details_completed"] = True
        vendor["business_details"]["document_url"] = blob_url_str
        vendor["updated_at"] = datetime.utcnow().isoformat()
        
        await cosmos.upsert_item(
            container_name=settings.COSMOS_CONTAINER_Vendordetails,
            item=vendor
        )
        
        # Store validation results
        validation_doc = {
            "id": f"validation-{vendor_id}-business-{uuid4()}",
            "vendor_id": vendor_id,
            "section": "business",
            "created_at": datetime.utcnow().isoformat(),
            **validation_result
        }
        
        await cosmos.create_item(
            container_name=settings.COSMOS_CONTAINER_ValidationResults,
            item=validation_doc
        )
        
        return BusinessDetailsResponse(
            vendor_id=vendor_id,
            section="business_details",
            status="completed" if validation_result["validation_passed"] else "requires_review",
            message="Business details submitted successfully",
            validation_completed=True,
            confidence_score=validation_result["overall_confidence"],
            matching_fields=validation_result["matching_fields"],
            mismatches=validation_result["mismatches"],
            document_uploaded=True,
            document_url=blob_url_str
        )
        
    except DocumentParsingError:
        raise
    except AuthenticationError:
        raise
    except Exception as e:
        logger.error(f"Business details submission failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to submit business details: {str(e)}"
        )


@router.post(
    "/onboard/contact",
    response_model=ContactDetailsResponse,
    summary="Submit contact details with PDF"
)
async def submit_contact_details(
    primary_contact_name: str = Form(...),
    job_title: str = Form(...),
    email_address: str = Form(...),
    phone_number: str = Form(...),
    secondary_contact_name: Optional[str] = Form(None),
    secondary_contact_email: Optional[str] = Form(None),
    website: Optional[str] = Form(None),
    contact_pdf: UploadFile = File(...),
    current_vendor: Dict = Depends(get_current_vendor)
):
    """
    Submit contact details with document validation
    Similar workflow to business details
    """
    try:
        # Validate file type (PDF, Word, or Images)
        if not validate_file_type(contact_pdf.content_type):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid file type. Accepted formats: PDF, Word (.doc, .docx), Images (.jpg, .jpeg, .png)"
            )
        
        # Validate file size (10MB max)
        content = await contact_pdf.read()
        if not validate_file_size(len(content)):
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="File size exceeds 10MB limit"
            )
        
        form_data = ContactDetails(
            primary_contact_name=primary_contact_name,
            job_title=job_title,
            email_address=email_address,
            phone_number=phone_number,
            secondary_contact_name=secondary_contact_name,
            secondary_contact_email=secondary_contact_email,
            website=website
        )
        
        # Upload and validate (similar to business details)
        from app.services.blob_service import get_blob_service
        from app.services.cosmos_service import get_cosmos_service
        
        blob_service = await get_blob_service()
        cosmos = await get_cosmos_service()
        
        # Get vendor_id from token, or look it up by email if not present
        vendor_id = await get_vendor_id_from_token(current_vendor, cosmos)
        
        # Preserve original file extension from filename
        import os
        original_filename = contact_pdf.filename or "document"
        file_extension = os.path.splitext(original_filename)[1] or ".pdf"
        # Normalize extension to lowercase and ensure it starts with dot
        if not file_extension.startswith('.'):
            file_extension = '.' + file_extension
        file_extension = file_extension.lower()
        
        blob_name = f"{vendor_id}/contact-details-{uuid4()}{file_extension}"
        
        blob_url = await blob_service.upload_document(content, blob_name)
        sas_url = await blob_service.get_blob_url_with_sas(blob_name, expiry_hours=2)
        
        # Convert HttpUrl to string for JSON serialization
        blob_url_str = str(blob_url) if blob_url else None
        sas_url_str = str(sas_url) if sas_url else None
        
        orchestrator = get_orchestrator()
        # Convert form_data to dict, ensuring HttpUrl fields are strings
        contact_form_dict = form_data.model_dump(mode='json')  # This converts HttpUrl to str
        validation_result = await orchestrator.handle_document_submission(
            vendor_id=vendor_id,
            section="contact",
            form_data=contact_form_dict,
            document_url=sas_url_str
        )
        
        # Update vendor
        vendor = await cosmos.read_item(settings.COSMOS_CONTAINER_Vendordetails, vendor_id)
        # Use the already-converted dict (HttpUrl fields are already strings)
        vendor["contact_details"] = contact_form_dict
        vendor["contact_details_completed"] = True
        vendor["contact_details"]["document_url"] = blob_url_str
        vendor["updated_at"] = datetime.utcnow().isoformat()
        
        await cosmos.upsert_item(settings.COSMOS_CONTAINER_Vendordetails, vendor)
        
        # Store validation
        validation_doc = {
            "id": f"validation-{vendor_id}-contact-{uuid4()}",
            "vendor_id": vendor_id,
            "section": "contact",
            "created_at": datetime.utcnow().isoformat(),
            **validation_result
        }
        await cosmos.create_item(settings.COSMOS_CONTAINER_ValidationResults, validation_doc)
        
        return ContactDetailsResponse(
            vendor_id=vendor_id,
            status="completed" if validation_result["validation_passed"] else "requires_review",
            message="Contact details submitted successfully",
            validation_completed=True,
            confidence_score=validation_result["overall_confidence"],
            matching_fields=validation_result["matching_fields"],
            mismatches=validation_result["mismatches"],
            document_uploaded=True,
            document_url=blob_url_str
        )
        
    except Exception as e:
        logger.error(f"Contact details submission failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/onboard/banking",
    response_model=BankingDetailsResponse,
    summary="Submit banking details with PDF"
)
async def submit_banking_details(
    bank_name: str = Form(...),
    account_holder_name: str = Form(...),
    account_number: str = Form(...),
    account_type: str = Form(...),
    routing_swift_code: str = Form(...),
    iban: Optional[str] = Form(None),
    payment_terms: str = Form(...),
    currency: str = Form(...),
    banking_pdf: UploadFile = File(...),
    current_vendor: Dict = Depends(get_current_vendor)
):
    """
    Submit banking details with document validation
    Similar workflow to business/contact details
    """
    try:
        # Validate file type (PDF, Word, or Images)
        if not validate_file_type(banking_pdf.content_type):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid file type. Accepted formats: PDF, Word (.doc, .docx), Images (.jpg, .jpeg, .png)"
            )
        
        # Validate file size (10MB max)
        content = await banking_pdf.read()
        if not validate_file_size(len(content)):
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="File size exceeds 10MB limit"
            )
        
        # Create form data model
        form_data = BankingDetails(
            bank_name=bank_name,
            account_holder_name=account_holder_name,
            account_number=account_number,
            account_type=account_type,
            routing_swift_code=routing_swift_code,
            iban=iban,
            payment_terms=payment_terms,
            currency=currency
        )
        
        # Upload PDF to blob storage
        from app.services.blob_service import get_blob_service
        from app.services.cosmos_service import get_cosmos_service
        
        blob_service = await get_blob_service()
        cosmos = await get_cosmos_service()
        
        # Get vendor_id from token, or look it up by email if not present
        vendor_id = await get_vendor_id_from_token(current_vendor, cosmos)
        
        # Preserve original file extension from filename
        import os
        original_filename = banking_pdf.filename or "document"
        file_extension = os.path.splitext(original_filename)[1] or ".pdf"
        # Normalize extension to lowercase and ensure it starts with dot
        if not file_extension.startswith('.'):
            file_extension = '.' + file_extension
        file_extension = file_extension.lower()
        
        blob_name = f"{vendor_id}/banking-details-{uuid4()}{file_extension}"
        
        blob_url = await blob_service.upload_document(
            file_content=content,
            blob_name=blob_name
        )
        
        # Get SAS URL for document processing
        sas_url = await blob_service.get_blob_url_with_sas(blob_name, expiry_hours=2)
        
        # Convert URLs to strings for JSON serialization
        blob_url_str = str(blob_url) if blob_url else None
        sas_url_str = str(sas_url) if sas_url else None
        
        # Orchestrate validation
        orchestrator = get_orchestrator()
        # Convert form_data to dict, ensuring any HttpUrl fields are strings
        banking_form_dict = form_data.model_dump(mode='json')  # This converts HttpUrl to str
        validation_result = await orchestrator.handle_document_submission(
            vendor_id=vendor_id,
            section="banking",
            form_data=banking_form_dict,
            document_url=sas_url_str
        )
        
        # Check if account holder name matches business name
        vendor = await cosmos.read_item(
            container_name=settings.COSMOS_CONTAINER_Vendordetails,
            item_id=vendor_id
        )
        
        business_name = vendor.get("business_details", {}).get("legal_business_name", "")
        account_holder_matches = (
            business_name.lower().strip() == account_holder_name.lower().strip()
            if business_name and account_holder_name
            else False
        )
        
        # Update vendor record
        vendor["banking_details"] = banking_form_dict
        vendor["banking_details_completed"] = True
        vendor["banking_details"]["document_url"] = blob_url_str
        vendor["updated_at"] = datetime.utcnow().isoformat()
        
        await cosmos.upsert_item(
            container_name=settings.COSMOS_CONTAINER_Vendordetails,
            item=vendor
        )
        
        # Store validation results
        validation_doc = {
            "id": f"validation-{vendor_id}-banking-{uuid4()}",
            "vendor_id": vendor_id,
            "section": "banking",
            "created_at": datetime.utcnow().isoformat(),
            **validation_result
        }
        
        await cosmos.create_item(
            container_name=settings.COSMOS_CONTAINER_ValidationResults,
            item=validation_doc
        )
        
        return BankingDetailsResponse(
            vendor_id=vendor_id,
            status="completed" if validation_result["validation_passed"] else "requires_review",
            message="Banking details submitted successfully",
            validation_completed=True,
            confidence_score=validation_result["overall_confidence"],
            matching_fields=validation_result["matching_fields"],
            mismatches=validation_result["mismatches"],
            account_holder_matches_business_name=account_holder_matches,
            document_uploaded=True,
            document_url=blob_url_str
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Banking details submission failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post(
    "/onboard/compliance",
    response_model=ComplianceDetailsResponse,
    summary="Submit compliance details with PDF"
)
async def submit_compliance_details(
    tax_identification_number: str = Form(...),
    business_license_number: str = Form(...),
    license_expiry_date: str = Form(...),
    insurance_provider: str = Form(...),
    insurance_policy_number: str = Form(...),
    insurance_expiry_date: str = Form(...),
    industry_certifications: Optional[str] = Form(None),
    compliance_pdf: UploadFile = File(...),
    current_vendor: Dict = Depends(get_current_vendor)
):
    """
    Submit compliance details with document validation - final onboarding step
    Checks if all forms are complete and updates vendor status
    """
    try:
        # Validate file type (PDF, Word, or Images)
        if not validate_file_type(compliance_pdf.content_type):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid file type. Accepted formats: PDF, Word (.doc, .docx), Images (.jpg, .jpeg, .png)"
            )
        
        # Validate file size (10MB max)
        content = await compliance_pdf.read()
        if not validate_file_size(len(content)):
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="File size exceeds 10MB limit"
            )
        
        # Parse date strings to date objects
        # Support multiple date formats: DD-MM-YYYY, YYYY-MM-DD, MM/DD/YYYY
        def parse_date(date_str: str, field_name: str = "date") -> date:
            """Parse date string in various formats with smart detection"""
            date_str = date_str.strip()
            original_str = date_str
            
            # Try YYYY-MM-DD format first (ISO standard, unambiguous)
            try:
                parts = date_str.split('-')
                if len(parts) == 3 and len(parts[0]) == 4:
                    # YYYY-MM-DD
                    parsed_date = date(int(parts[0]), int(parts[1]), int(parts[2]))
                    # Validate it's reasonable (not too far in past/future)
                    if parsed_date.year >= 2000 and parsed_date.year <= 2100:
                        return parsed_date
            except (ValueError, IndexError):
                pass
            
            # Try DD-MM-YYYY format (common in forms)
            # Smart detection: if day > 12, it must be DD-MM-YYYY
            try:
                parts = date_str.split('-')
                if len(parts) == 3 and len(parts[0]) == 2:
                    day_part = int(parts[0])
                    month_part = int(parts[1])
                    year_part = int(parts[2])
                    
                    today = datetime.now().date()
                    valid_dates = []
                    
                    # If day > 12, it's definitely DD-MM-YYYY
                    if day_part > 12:
                        try:
                            parsed_date = date(year_part, month_part, day_part)
                            if parsed_date.year >= 2000 and parsed_date.year <= 2100:
                                valid_dates.append(parsed_date)
                        except ValueError:
                            pass
                    # If month > 12, it's definitely DD-MM-YYYY (invalid month in MM-DD-YYYY)
                    elif month_part > 12:
                        try:
                            parsed_date = date(year_part, day_part, month_part)
                            if parsed_date.year >= 2000 and parsed_date.year <= 2100:
                                valid_dates.append(parsed_date)
                        except ValueError:
                            pass
                    # Ambiguous case: try both formats and prefer future date
                    else:
                        # Try DD-MM-YYYY
                        try:
                            parsed_date = date(year_part, month_part, day_part)
                            if parsed_date.year >= 2000 and parsed_date.year <= 2100:
                                valid_dates.append(parsed_date)
                        except ValueError:
                            pass
                        
                        # Try MM-DD-YYYY
                        try:
                            parsed_date = date(year_part, day_part, month_part)
                            if parsed_date.year >= 2000 and parsed_date.year <= 2100:
                                valid_dates.append(parsed_date)
                        except ValueError:
                            pass
                    
                    # If we have valid dates, prefer the one that's in the future
                    if valid_dates:
                        future_dates = [d for d in valid_dates if d >= today]
                        if future_dates:
                            # Return the earliest future date (closest to today)
                            return min(future_dates)
                        # If no future dates, return the most recent past date (better error message)
                        elif valid_dates:
                            return max(valid_dates)
            except (ValueError, IndexError):
                pass
            
            # Try MM/DD/YYYY format
            try:
                parts = date_str.split('/')
                if len(parts) == 3:
                    if len(parts[2]) == 4:
                        # MM/DD/YYYY
                        parsed_date = date(int(parts[2]), int(parts[0]), int(parts[1]))
                        if parsed_date.year >= 2000 and parsed_date.year <= 2100:
                            return parsed_date
            except (ValueError, IndexError):
                pass
            
            # Fallback: try standard datetime parsing
            try:
                # Try ISO format
                parsed_date = datetime.fromisoformat(date_str.replace('/', '-')).date()
                if parsed_date.year >= 2000 and parsed_date.year <= 2100:
                    return parsed_date
            except:
                pass
            
            raise ValueError(
                f"Invalid date format for {field_name}: '{original_str}'. "
                f"Expected formats: DD-MM-YYYY (e.g., 11-12-2025), YYYY-MM-DD (e.g., 2025-12-11), or MM/DD/YYYY (e.g., 12/11/2025). "
                f"Note: Dates must be in the future."
            )
        
        license_date = parse_date(license_expiry_date, "license_expiry_date")
        insurance_date = parse_date(insurance_expiry_date, "insurance_expiry_date")
        
        # Create form data model
        form_data = ComplianceDetails(
            tax_identification_number=tax_identification_number,
            business_license_number=business_license_number,
            license_expiry_date=license_date,
            insurance_provider=insurance_provider,
            insurance_policy_number=insurance_policy_number,
            insurance_expiry_date=insurance_date,
            industry_certifications=industry_certifications
        )
        
        # Upload PDF to blob storage
        from app.services.blob_service import get_blob_service
        from app.services.cosmos_service import get_cosmos_service
        
        blob_service = await get_blob_service()
        cosmos = await get_cosmos_service()
        
        # Get vendor_id from token, or look it up by email if not present
        vendor_id = await get_vendor_id_from_token(current_vendor, cosmos)
        
        # Preserve original file extension from filename
        import os
        original_filename = compliance_pdf.filename or "document"
        file_extension = os.path.splitext(original_filename)[1] or ".pdf"
        # Normalize extension to lowercase and ensure it starts with dot
        if not file_extension.startswith('.'):
            file_extension = '.' + file_extension
        file_extension = file_extension.lower()
        
        blob_name = f"{vendor_id}/compliance-details-{uuid4()}{file_extension}"
        
        blob_url = await blob_service.upload_document(
            file_content=content,
            blob_name=blob_name
        )
        
        # Get SAS URL for document processing
        sas_url = await blob_service.get_blob_url_with_sas(blob_name, expiry_hours=2)
        
        # Convert URLs to strings for JSON serialization
        blob_url_str = str(blob_url) if blob_url else None
        sas_url_str = str(sas_url) if sas_url else None
        
        # Orchestrate validation
        orchestrator = get_orchestrator()
        # Convert form_data to dict, ensuring date fields are serialized properly
        compliance_form_dict = form_data.model_dump(mode='json')  # This converts dates to ISO strings
        validation_result = await orchestrator.handle_document_submission(
            vendor_id=vendor_id,
            section="compliance",
            form_data=compliance_form_dict,
            document_url=sas_url_str
        )
        
        # Check if license and insurance are valid (dates in future)
        today = datetime.now().date()
        license_valid = license_date > today
        insurance_valid = insurance_date > today
        
        # Update vendor record
        vendor = await cosmos.read_item(
            container_name=settings.COSMOS_CONTAINER_Vendordetails,
            item_id=vendor_id
        )
        
        vendor["compliance_details"] = compliance_form_dict
        vendor["compliance_completed"] = True
        vendor["compliance_details"]["document_url"] = blob_url_str
        vendor["updated_at"] = datetime.utcnow().isoformat()
        
        # Check if all forms are complete
        all_complete = all([
            vendor.get("business_details_completed", False),
            vendor.get("contact_details_completed", False),
            vendor.get("banking_details_completed", False),
            vendor.get("compliance_completed", False)
        ])
        
        # Update vendor status if all forms complete
        if all_complete:
            vendor["status"] = "onboarding_complete"
            vendor["onboarding_completed_at"] = datetime.utcnow().isoformat()
            
            # Run comprehensive validation and send verification email
            try:
                from app.agents import get_comprehensive_validation_agent
                from app.services.email_service import get_email_service
                
                comprehensive_agent = get_comprehensive_validation_agent()
                validation_results = await comprehensive_agent.validate_complete_submission(vendor)
                
                # Store comprehensive validation results
                vendor["comprehensive_validation"] = validation_results
                
                # Send verification email (non-blocking)
                try:
                    email_service = await get_email_service()
                    # Generate download URLs (will be implemented in download endpoints)
                    pdf_url = f"{settings.BACKEND_URL}/api/vendor/onboard/download/pdf"
                    json_url = f"{settings.BACKEND_URL}/api/vendor/onboard/download/json"
                    
                    await email_service.send_verification_email(
                        vendor_email=vendor["vendor_email"],
                        vendor_name=vendor["vendor_name"],
                        submission_data={
                            "business_details": vendor.get("business_details"),
                            "contact_details": vendor.get("contact_details"),
                            "banking_details": vendor.get("banking_details"),
                            "compliance_details": vendor.get("compliance_details")
                        },
                        validation_results=validation_results,
                        pdf_download_url=pdf_url,
                        json_download_url=json_url
                    )
                    logger.info(f"Verification email sent to {vendor['vendor_email']}")
                except Exception as email_error:
                    logger.warning(f"Failed to send verification email (non-blocking): {str(email_error)}")
                
            except Exception as validation_error:
                logger.warning(f"Comprehensive validation or email failed (non-blocking): {str(validation_error)}")
        
        await cosmos.upsert_item(
            container_name=settings.COSMOS_CONTAINER_Vendordetails,
            item=vendor
        )
        
        # Store validation results
        validation_doc = {
            "id": f"validation-{vendor_id}-compliance-{uuid4()}",
            "vendor_id": vendor_id,
            "section": "compliance",
            "created_at": datetime.utcnow().isoformat(),
            **validation_result
        }
        
        await cosmos.create_item(
            container_name=settings.COSMOS_CONTAINER_ValidationResults,
            item=validation_doc
        )
        
        return ComplianceDetailsResponse(
            vendor_id=vendor_id,
            status="completed" if validation_result["validation_passed"] else "requires_review",
            message="Compliance details submitted successfully. Onboarding complete!" if all_complete else "Compliance details submitted successfully",
            validation_completed=True,
            confidence_score=validation_result["overall_confidence"],
            matching_fields=validation_result["matching_fields"],
            mismatches=validation_result["mismatches"],
            license_valid=license_valid,
            insurance_valid=insurance_valid,
            document_uploaded=True,
            document_url=blob_url_str,
            onboarding_complete=all_complete
        )
        
    except HTTPException:
        raise
    except ValueError as e:
        # Date parsing errors
        logger.error(f"Compliance details submission failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"Compliance details submission failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get(
    "/onboard/progress",
    summary="Get onboarding progress"
)
async def get_onboarding_progress(
    current_vendor: Dict = Depends(get_current_vendor)
):
    """
    Get vendor's onboarding progress
    """
    try:
        from app.services.cosmos_service import get_cosmos_service
        cosmos = await get_cosmos_service()
        
        # Get vendor_id from token, or look it up by email if not present
        vendor_id = await get_vendor_id_from_token(current_vendor, cosmos)
        
        vendor = await cosmos.read_item(
            container_name=settings.COSMOS_CONTAINER_Vendordetails,
            item_id=vendor_id
        )
        
        progress = sum([
            vendor.get("business_details_completed", False),
            vendor.get("contact_details_completed", False),
            vendor.get("banking_details_completed", False),
            vendor.get("compliance_completed", False)
        ]) * 25
        
        return {
            "vendor_id": vendor_id,
            "progress_percentage": progress,
            "business_details_completed": vendor.get("business_details_completed", False),
            "contact_details_completed": vendor.get("contact_details_completed", False),
            "banking_details_completed": vendor.get("banking_details_completed", False),
            "compliance_completed": vendor.get("compliance_completed", False),
            "status": vendor["status"]
        }
        
    except Exception as e:
        logger.error(f"Progress retrieval failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/onboard/submission-data",
    response_model=VendorSubmissionDataResponse,
    summary="Get complete vendor submission data"
)
async def get_submission_data(
    current_vendor: Dict = Depends(get_current_vendor)
):
    """
    Get all vendor submission data including all 4 forms, validation results, and metadata
    """
    try:
        from app.services.cosmos_service import get_cosmos_service
        cosmos = await get_cosmos_service()
        
        # Get vendor_id from token
        vendor_id = await get_vendor_id_from_token(current_vendor, cosmos)
        
        # Retrieve vendor document
        vendor = await cosmos.read_item(
            container_name=settings.COSMOS_CONTAINER_Vendordetails,
            item_id=vendor_id
        )
        
        # Build form section data
        async def build_form_section(section_name: str, form_data: Optional[Dict]) -> Optional[FormSectionData]:
            if not form_data:
                return None
            
            # Get validation results for this section
            validation_results = None
            query = """
            SELECT * FROM c
            WHERE c.vendor_id = @vendor_id AND c.section = @section
            ORDER BY c.created_at DESC
            """
            params = [
                {"name": "@vendor_id", "value": vendor_id},
                {"name": "@section", "value": section_name}
            ]
            validation_docs = await cosmos.query_items(
                container_name=settings.COSMOS_CONTAINER_ValidationResults,
                query=query,
                parameters=params
            )
            if validation_docs:
                validation_results = validation_docs[0]
            
            return FormSectionData(
                section_name=section_name,
                form_data=form_data,
                validation_results=validation_results,
                document_url=form_data.get("document_url"),
                completed_at=form_data.get("completed_at"),
                confidence_score=validation_results.get("overall_confidence") if validation_results else None
            )
        
        # Build all form sections (await async function)
        business_details_section = await build_form_section("business_details", vendor.get("business_details"))
        contact_details_section = await build_form_section("contact_details", vendor.get("contact_details"))
        banking_details_section = await build_form_section("banking_details", vendor.get("banking_details"))
        compliance_details_section = await build_form_section("compliance", vendor.get("compliance_details"))
        
        # Build comprehensive validation response if available
        comprehensive_validation = None
        if vendor.get("comprehensive_validation"):
            cv_data = vendor["comprehensive_validation"]
            comprehensive_validation = ComprehensiveValidationResponse(**cv_data)
        
        # Calculate progress
        progress = sum([
            vendor.get("business_details_completed", False),
            vendor.get("contact_details_completed", False),
            vendor.get("banking_details_completed", False),
            vendor.get("compliance_completed", False)
        ]) * 25
        
        return VendorSubmissionDataResponse(
            vendor_id=vendor_id,
            vendor_name=vendor.get("vendor_name", ""),
            vendor_email=vendor.get("vendor_email", ""),
            status=vendor.get("status", ""),
            business_details=business_details_section,
            contact_details=contact_details_section,
            banking_details=banking_details_section,
            compliance_details=compliance_details_section,
            comprehensive_validation=comprehensive_validation,
            onboarding_started_at=vendor.get("created_at"),
            onboarding_completed_at=vendor.get("onboarding_completed_at"),
            created_at=vendor.get("created_at", datetime.utcnow().isoformat()),
            updated_at=vendor.get("updated_at", datetime.utcnow().isoformat()),
            all_forms_completed=progress == 100,
            progress_percentage=progress
        )
        
    except Exception as e:
        logger.error(f"Submission data retrieval failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/onboard/download/pdf",
    summary="Download PDF summary of vendor submission"
)
async def download_pdf(
    current_vendor: Dict = Depends(get_current_vendor)
):
    """
    Generate and download PDF summary of all vendor submissions
    """
    try:
        from app.services.cosmos_service import get_cosmos_service
        from app.services.pdf_service import get_pdf_service
        
        cosmos = await get_cosmos_service()
        pdf_service = get_pdf_service()
        
        # Get vendor_id from token
        vendor_id = await get_vendor_id_from_token(current_vendor, cosmos)
        
        # Retrieve vendor document
        vendor = await cosmos.read_item(
            container_name=settings.COSMOS_CONTAINER_Vendordetails,
            item_id=vendor_id
        )
        
        # Get comprehensive validation results if available
        validation_results = vendor.get("comprehensive_validation")
        
        # Generate PDF
        pdf_bytes = pdf_service.generate_vendor_submission_pdf(
            vendor_data=vendor,
            validation_results=validation_results
        )
        
        # Generate filename
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = f"vendor-submission-{vendor_id}-{timestamp}.pdf"
        
        # Return PDF as download
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"'
            }
        )
        
    except Exception as e:
        logger.error(f"PDF download failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to generate PDF: {str(e)}")


@router.post(
    "/onboard/draft/{section}",
    summary="Save form draft",
    description="Save form data as draft (auto-save or manual)"
)
async def save_draft(
    section: str,
    form_data: Dict[str, Any] = Body(...),
    current_vendor: Dict = Depends(get_current_vendor)
):
    """
    Save form draft for a specific section
    """
    try:
        from app.services.cosmos_service import get_cosmos_service
        
        cosmos = await get_cosmos_service()
        vendor_id = await get_vendor_id_from_token(current_vendor, cosmos)
        
        # Validate section
        valid_sections = ["business", "contact", "banking", "compliance"]
        if section not in valid_sections:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid section. Must be one of: {', '.join(valid_sections)}"
            )
        
        # Save draft to Cosmos DB
        draft_id = f"{vendor_id}_{section}_draft"
        draft_doc = {
            "id": draft_id,
            "vendor_id": vendor_id,
            "section": section,
            "form_data": form_data,
            "saved_at": datetime.utcnow().isoformat(),
            "is_draft": True
        }
        
        await cosmos.upsert_item(
            container_name=settings.COSMOS_CONTAINER_Vendordetails,
            item=draft_doc
        )
        
        return {
            "success": True,
            "draft_id": draft_id,
            "section": section,
            "saved_at": draft_doc["saved_at"]
        }
        
    except Exception as e:
        logger.error(f"Draft save failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to save draft: {str(e)}")


@router.get(
    "/onboard/draft/{section}",
    summary="Load form draft",
    description="Retrieve saved draft for a specific section"
)
async def load_draft(
    section: str,
    current_vendor: Dict = Depends(get_current_vendor)
):
    """
    Load saved draft for a specific section
    """
    try:
        from app.services.cosmos_service import get_cosmos_service
        
        cosmos = await get_cosmos_service()
        vendor_id = await get_vendor_id_from_token(current_vendor, cosmos)
        
        # Validate section
        valid_sections = ["business", "contact", "banking", "compliance"]
        if section not in valid_sections:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid section. Must be one of: {', '.join(valid_sections)}"
            )
        
        # Load draft from Cosmos DB
        draft_id = f"{vendor_id}_{section}_draft"
        try:
            draft_doc = await cosmos.read_item(
                container_name=settings.COSMOS_CONTAINER_Vendordetails,
                item_id=draft_id
            )
            
            if draft_doc.get("is_draft"):
                return {
                    "exists": True,
                    "form_data": draft_doc.get("form_data", {}),
                    "saved_at": draft_doc.get("saved_at")
                }
        except Exception:
            # Draft doesn't exist
            pass
        
        return {
            "exists": False,
            "form_data": {},
            "saved_at": None
        }
        
    except Exception as e:
        logger.error(f"Draft load failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to load draft: {str(e)}")


@router.get(
    "/onboard/download/json",
    summary="Download JSON export of vendor submission"
)
async def download_json(
    current_vendor: Dict = Depends(get_current_vendor)
):
    """
    Export all vendor submission data as JSON file
    """
    try:
        from app.services.cosmos_service import get_cosmos_service
        
        cosmos = await get_cosmos_service()
        
        # Get vendor_id from token
        vendor_id = await get_vendor_id_from_token(current_vendor, cosmos)
        
        # Retrieve vendor document
        vendor = await cosmos.read_item(
            container_name=settings.COSMOS_CONTAINER_Vendordetails,
            item_id=vendor_id
        )
        
        # Convert to JSON string
        json_str = json.dumps(vendor, indent=2, default=str)
        json_bytes = json_str.encode('utf-8')
        
        # Generate filename
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = f"vendor-submission-{vendor_id}-{timestamp}.json"
        
        # Return JSON as download
        return Response(
            content=json_bytes,
            media_type="application/json",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"'
            }
        )
        
    except Exception as e:
        logger.error(f"JSON download failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to export JSON: {str(e)}")


@router.post(
    "/onboard/resend-verification-email",
    summary="Resend verification email with submission data"
)
async def resend_verification_email(
    current_vendor: Dict = Depends(get_current_vendor)
):
    """
    Resend verification email with all form submissions and download links
    """
    try:
        from app.services.cosmos_service import get_cosmos_service
        from app.services.email_service import get_email_service
        from app.agents import get_comprehensive_validation_agent
        
        cosmos = await get_cosmos_service()
        email_service = await get_email_service()
        comprehensive_agent = get_comprehensive_validation_agent()
        
        # Get vendor_id from token
        vendor_id = await get_vendor_id_from_token(current_vendor, cosmos)
        
        # Retrieve vendor document
        vendor = await cosmos.read_item(
            container_name=settings.COSMOS_CONTAINER_Vendordetails,
            item_id=vendor_id
        )
        
        # Run comprehensive validation
        validation_results = await comprehensive_agent.validate_complete_submission(vendor)
        
        # Generate download URLs
        pdf_url = f"{settings.BACKEND_URL}/api/vendor/onboard/download/pdf"
        json_url = f"{settings.BACKEND_URL}/api/vendor/onboard/download/json"
        
        # Send verification email
        email_result = await email_service.send_verification_email(
            vendor_email=vendor["vendor_email"],
            vendor_name=vendor["vendor_name"],
            submission_data={
                "business_details": vendor.get("business_details"),
                "contact_details": vendor.get("contact_details"),
                "banking_details": vendor.get("banking_details"),
                "compliance_details": vendor.get("compliance_details")
            },
            validation_results=validation_results,
            pdf_download_url=pdf_url,
            json_download_url=json_url
        )
        
        return {
            "success": True,
            "message": "Verification email sent successfully",
            "email_message_id": email_result.get("message_id"),
            "sent_at": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Resend verification email failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to resend email: {str(e)}")


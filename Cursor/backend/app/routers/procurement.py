"""
Procurement Team Endpoints
Vendor request management, dashboard, validation
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
import logging

from app.models.vendor_request import VendorRequest, VendorRequestResponse
from app.models.vendor import VendorResponse, VendorStatus
from app.agents import get_orchestrator, get_insights_agent
from app.core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/vendor-request",
    response_model=VendorRequestResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create new vendor onboarding request",
    description="Procurement team creates vendor request and triggers invitation email"
)
async def create_vendor_request(
    request: VendorRequest,
    # TODO: Add procurement user auth dependency
    # current_user: User = Depends(get_current_procurement_user)
):
    """
    Create vendor onboarding request
    
    Workflow:
    1. Validate vendor request data
    2. Delegate to OrchestratorAgent
    3. VendorIntakeAgent creates vendor record
    4. Send invitation email with secure link
    5. Return vendor ID and status
    """
    try:
        orchestrator = get_orchestrator()
        
        result = await orchestrator.handle_vendor_request(
            vendor_data=request.dict(),
            created_by="procurement_user_123"  # TODO: Get from auth
        )
        
        # Vendor was created successfully (even if email failed)
        return VendorRequestResponse(**result)
        
    except Exception as e:
        logger.error(f"Vendor request creation failed: {str(e)}", exc_info=True)
        import traceback
        error_details = traceback.format_exc()
        logger.error(f"Full traceback: {error_details}")
        
        # Check if vendor was created but email failed (partial success)
        # This shouldn't happen as vendor_intake handles email errors gracefully,
        # but just in case, we check for onboarding_link in error context
        error_str = str(e)
        if "onboarding_link" in error_str.lower() or "email" in error_str.lower():
            # Try to extract vendor_id and onboarding_link from error if possible
            # This is a fallback - normally vendor_intake returns success even if email fails
            logger.warning("Email error detected, but vendor may have been created")
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create vendor request: {str(e)}"
        )


@router.get(
    "/vendors",
    response_model=List[VendorResponse],
    summary="List all vendors with filters",
    description="Get paginated list of vendors with search and filter options"
)
async def list_vendors(
    status_filter: Optional[str] = Query(None, description="Filter by vendor status"),
    category_filter: Optional[str] = Query(None, description="Filter by vendor category"),
    search: Optional[str] = Query(None, description="Search by name or email"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(20, ge=1, le=100, description="Number of records to return")
):
    """
    List vendors with filters, search, and pagination
    """
    try:
        from app.services.cosmos_service import get_cosmos_service
        cosmos = await get_cosmos_service()
        
        # Build query
        query_parts = ["SELECT * FROM c WHERE c.status != 'deleted'"]
        params = []
        
        if status_filter:
            query_parts.append("AND c.status = @status")
            params.append({"name": "@status", "value": status_filter})
        
        if category_filter:
            query_parts.append("AND c.vendor_category = @category")
            params.append({"name": "@category", "value": category_filter})
        
        if search:
            query_parts.append("AND (CONTAINS(LOWER(c.vendor_name), LOWER(@search)) OR CONTAINS(LOWER(c.vendor_email), LOWER(@search)))")
            params.append({"name": "@search", "value": search})
        
        query_parts.append(f"ORDER BY c.created_at DESC OFFSET {skip} LIMIT {limit}")
        
        query = " ".join(query_parts)
        
        vendors = await cosmos.query_items(
            container_name=settings.COSMOS_CONTAINER_Vendordetails,
            query=query,
            parameters=params if params else None
        )
        
        # Calculate progress percentage for each vendor
        vendor_responses = []
        for vendor in vendors:
            progress = sum([
                vendor.get("business_details_completed", False),
                vendor.get("contact_details_completed", False),
                vendor.get("banking_details_completed", False),
                vendor.get("compliance_completed", False)
            ]) * 25  # 25% per form
            
            vendor_responses.append(VendorResponse(
                id=vendor["id"],
                vendor_name=vendor["vendor_name"],
                vendor_email=vendor["vendor_email"],
                status=vendor["status"],
                created_at=vendor["created_at"],
                updated_at=vendor["updated_at"],
                business_details_completed=vendor.get("business_details_completed", False),
                contact_details_completed=vendor.get("contact_details_completed", False),
                banking_details_completed=vendor.get("banking_details_completed", False),
                compliance_completed=vendor.get("compliance_completed", False),
                progress_percentage=progress,
                contact_person=vendor.get("contact_person"),
                vendor_category=vendor.get("vendor_category"),
                overall_confidence_score=vendor.get("overall_confidence_score")
            ))
        
        return vendor_responses
        
    except Exception as e:
        logger.error(f"List vendors failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve vendors: {str(e)}"
        )


@router.get(
    "/vendors/{vendor_id}",
    summary="Get detailed vendor information",
    description="Retrieve complete vendor details including all forms and validation results"
)
async def get_vendor_details(vendor_id: str):
    """
    Get detailed vendor view
    """
    try:
        from app.services.cosmos_service import get_cosmos_service
        cosmos = await get_cosmos_service()
        
        # Get vendor
        vendor = await cosmos.read_item(
            container_name=settings.COSMOS_CONTAINER_Vendordetails,
            item_id=vendor_id
        )
        
        # Get activity timeline
        insights_agent = get_insights_agent()
        timeline = await insights_agent.get_vendor_activity_timeline(vendor_id)
        
        # Get validation results
        validation_query = "SELECT * FROM c WHERE c.vendor_id = @vendor_id"
        validation_params = [{"name": "@vendor_id", "value": vendor_id}]
        
        validation_results = await cosmos.query_items(
            container_name=settings.COSMOS_CONTAINER_ValidationResults,
            query=validation_query,
            parameters=validation_params
        )
        
        return {
            "vendor": vendor,
            "activity_timeline": timeline,
            "validation_results": validation_results
        }
        
    except Exception as e:
        logger.error(f"Get vendor details failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vendor not found: {str(e)}"
        )


@router.put(
    "/vendors/{vendor_id}/validate",
    summary="Validate and approve vendor",
    description="Procurement team validates and approves vendor"
)
async def validate_vendor(vendor_id: str):
    """
    Validate and approve vendor
    """
    try:
        from app.services.cosmos_service import get_cosmos_service
        cosmos = await get_cosmos_service()
        
        vendor = await cosmos.read_item(
            container_name=settings.COSMOS_CONTAINER_Vendordetails,
            item_id=vendor_id
        )
        
        vendor["status"] = "validated"
        vendor["validated_at"] = datetime.utcnow().isoformat()
        vendor["validated_by"] = "procurement_user_123"  # TODO: Get from auth
        
        await cosmos.upsert_item(
            container_name=settings.COSMOS_CONTAINER_Vendordetails,
            item=vendor
        )
        
        return {
            "success": True,
            "vendor_id": vendor_id,
            "status": "validated",
            "message": "Vendor validated successfully"
        }
        
    except Exception as e:
        logger.error(f"Vendor validation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to validate vendor: {str(e)}"
        )


@router.put(
    "/vendors/{vendor_id}/deny",
    summary="Deny vendor application",
    description="Procurement team denies vendor with reason"
)
async def deny_vendor(vendor_id: str, reason: str):
    """
    Deny vendor application
    """
    try:
        from app.services.cosmos_service import get_cosmos_service
        cosmos = await get_cosmos_service()
        
        vendor = await cosmos.read_item(
            container_name=settings.COSMOS_CONTAINER_Vendordetails,
            item_id=vendor_id
        )
        
        vendor["status"] = "denied"
        vendor["denied_at"] = datetime.utcnow().isoformat()
        vendor["denied_by"] = "procurement_user_123"  # TODO: Get from auth
        vendor["denial_reason"] = reason
        
        await cosmos.upsert_item(
            container_name=settings.COSMOS_CONTAINER_Vendordetails,
            item=vendor
        )
        
        return {
            "success": True,
            "vendor_id": vendor_id,
            "status": "denied",
            "message": "Vendor denied"
        }
        
    except Exception as e:
        logger.error(f"Vendor denial failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to deny vendor: {str(e)}"
        )


@router.delete(
    "/vendors/{vendor_id}",
    summary="Delete vendor record",
    description="Soft or hard delete vendor"
)
async def delete_vendor(
    vendor_id: str,
    hard_delete: bool = Query(False, description="Permanent deletion if true")
):
    """
    Delete vendor (soft or hard)
    """
    try:
        from app.services.cosmos_service import get_cosmos_service
        cosmos = await get_cosmos_service()
        
        if hard_delete:
            # Permanent deletion
            await cosmos.delete_item(
                container_name=settings.COSMOS_CONTAINER_Vendordetails,
                item_id=vendor_id
            )
            message = "Vendor permanently deleted"
        else:
            # Soft delete
            vendor = await cosmos.read_item(
                container_name=settings.COSMOS_CONTAINER_Vendordetails,
                item_id=vendor_id
            )
            vendor["status"] = "deleted"
            vendor["deleted_at"] = datetime.utcnow().isoformat()
            vendor["is_soft_delete"] = True
            
            await cosmos.upsert_item(
                container_name=settings.COSMOS_CONTAINER_Vendordetails,
                item=vendor
            )
            message = "Vendor marked as deleted"
        
        return {
            "success": True,
            "vendor_id": vendor_id,
            "message": message,
            "hard_delete": hard_delete
        }
        
    except Exception as e:
        logger.error(f"Vendor deletion failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete vendor: {str(e)}"
        )


@router.get(
    "/dashboard/metrics",
    summary="Get dashboard metrics",
    description="Retrieve metrics for procurement dashboard"
)
async def get_dashboard_metrics():
    """
    Get comprehensive dashboard metrics
    """
    try:
        insights_agent = get_insights_agent()
        metrics = await insights_agent.calculate_dashboard_metrics()
        
        return metrics
        
    except Exception as e:
        logger.error(f"Dashboard metrics retrieval failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate metrics: {str(e)}"
        )


from datetime import datetime


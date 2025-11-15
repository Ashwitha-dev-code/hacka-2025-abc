"""
Follow-up Management Endpoints
Manual and automated vendor communication
"""

from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from pydantic import BaseModel
import logging

from app.models.followup import FollowUp, FollowUpResponse
from app.agents import get_communication_agent
from app.core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()


class ManualFollowUpRequest(BaseModel):
    """Request to trigger manual follow-up"""
    vendor_id: str
    issue_type: str
    custom_message: Optional[str] = None
    validation_issues: List[str] = []


@router.get(
    "",
    response_model=List[FollowUp],
    summary="List all follow-ups",
    description="Get follow-ups for dashboard, filterable by status"
)
async def list_followups(
    status_filter: Optional[str] = None,
    vendor_id: Optional[str] = None,
    skip: int = 0,
    limit: int = 50
):
    """
    List follow-ups with optional filters
    """
    try:
        from app.services.cosmos_service import get_cosmos_service
        cosmos = await get_cosmos_service()
        
        # Build query
        query_parts = ["SELECT * FROM c"]
        params = []
        
        conditions = []
        if status_filter:
            conditions.append("c.status = @status")
            params.append({"name": "@status", "value": status_filter})
        
        if vendor_id:
            conditions.append("c.vendor_id = @vendor_id")
            params.append({"name": "@vendor_id", "value": vendor_id})
        
        if conditions:
            query_parts.append("WHERE " + " AND ".join(conditions))
        
        query_parts.append(f"ORDER BY c.created_at DESC OFFSET {skip} LIMIT {limit}")
        
        query = " ".join(query_parts)
        
        followups = await cosmos.query_items(
            container_name=settings.COSMOS_CONTAINER_Followups,
            query=query,
            parameters=params if params else None
        )
        
        return [FollowUp(**f) for f in followups]
        
    except Exception as e:
        logger.error(f"List follow-ups failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/manual",
    response_model=FollowUpResponse,
    summary="Trigger manual follow-up",
    description="Procurement team manually triggers follow-up"
)
async def trigger_manual_followup(request: ManualFollowUpRequest):
    """
    Manually trigger follow-up for a vendor
    """
    try:
        communication_agent = get_communication_agent()
        
        # Get vendor info
        from app.services.cosmos_service import get_cosmos_service
        cosmos = await get_cosmos_service()
        
        vendor = await cosmos.read_item(
            container_name=settings.COSMOS_CONTAINER_Vendordetails,
            item_id=request.vendor_id
        )
        
        result = await communication_agent.trigger_followup(
            vendor_id=request.vendor_id,
            issue_type=request.issue_type,
            validation_issues=request.validation_issues,
            vendor_name=vendor["vendor_name"],
            vendor_email=vendor["vendor_email"]
        )
        
        return FollowUpResponse(**result)
        
    except Exception as e:
        logger.error(f"Manual follow-up failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/{followup_id}",
    response_model=FollowUp,
    summary="Get follow-up details"
)
async def get_followup(followup_id: str):
    """
    Get detailed information about a follow-up
    """
    try:
        from app.services.cosmos_service import get_cosmos_service
        cosmos = await get_cosmos_service()
        
        followup = await cosmos.read_item(
            container_name=settings.COSMOS_CONTAINER_Followups,
            item_id=followup_id
        )
        
        return FollowUp(**followup)
        
    except Exception as e:
        logger.error(f"Get follow-up failed: {str(e)}")
        raise HTTPException(status_code=404, detail="Follow-up not found")


@router.put(
    "/{followup_id}/approve",
    summary="Approve and send draft follow-up",
    description="Approve LLM-generated draft and send email"
)
async def approve_draft_followup(followup_id: str):
    """
    Approve draft follow-up and send email
    """
    try:
        communication_agent = get_communication_agent()
        
        result = await communication_agent.approve_and_send_draft(
            followup_id=followup_id,
            approved_by="procurement_user_123"  # TODO: Get from auth
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Follow-up approval failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


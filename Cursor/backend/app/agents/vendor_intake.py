"""
Vendor Intake Agent
Handles initial vendor onboarding requests from procurement
"""

from agno.agent import Agent
from typing import Dict, Any
from datetime import datetime, timedelta
from uuid import uuid4
import logging

from app.core.config import settings
from app.core.security import generate_secure_token

logger = logging.getLogger(__name__)


class VendorIntakeAgent(Agent):
    """
    Vendor Intake Agent
    Manages vendor onboarding request creation and invitation sending
    """
    
    def __init__(
        self,
        db=None,
        enable_user_memories=False,
        enable_session_summaries=False,
        tool_call_limit=None
    ):
        super().__init__(
            name="VendorIntakeAgent",
            role="Vendor Onboarding Specialist",
            description="Handles vendor onboarding requests and invitation sending",
            instructions=[
                "You are responsible for processing new vendor onboarding requests from procurement teams.",
                "When creating a vendor record, ensure all required fields are present and validated.",
                "Generate secure, time-limited onboarding tokens (48-hour expiry) for vendor access.",
                "Send professional invitation emails with clear onboarding instructions and secure token links.",
                "Remember vendor preferences and communication history using user memories.",
                "Track invitation status and handle token expiration scenarios gracefully.",
                "Maintain vendor contact information accuracy and update records when vendors provide corrections."
            ],
            expected_output="JSON object with vendor_id, onboarding_token, invitation_status, and vendor details",
            db=db,
            enable_user_memories=enable_user_memories,
            enable_session_summaries=enable_session_summaries,
            tool_call_limit=tool_call_limit,
            add_name_to_context=True,
            add_datetime_to_context=True,
            markdown=False
        )
    
    async def create_vendor_and_send_invitation(
        self,
        vendor_data: Dict[str, Any],
        created_by: str
    ) -> Dict[str, Any]:
        """
        Create vendor record and send invitation email
        
        Args:
            vendor_data: Vendor request form data
            created_by: Procurement user ID
        
        Returns:
            Created vendor with invitation status
        """
        try:
            # Step 1: Generate vendor ID and token
            vendor_id = f"vendor-{uuid4()}"
            onboarding_token = generate_secure_token()
            token_expires_at = datetime.utcnow() + timedelta(hours=48)
            
            # Step 2: Create vendor document
            from app.services.cosmos_service import get_cosmos_service
            cosmos = await get_cosmos_service()
            
            vendor_doc = {
                "id": vendor_id,
                "onboarding_token": onboarding_token,
                "token_expires_at": token_expires_at.isoformat(),
                "status": "requested",
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat(),
                "created_by": created_by,
                
                # From vendor request form
                "vendor_name": vendor_data["vendor_name"],
                "vendor_email": vendor_data["vendor_email"],
                "contact_person": vendor_data.get("contact_person"),
                "contact_number": vendor_data.get("contact_number"),
                "vendor_category": vendor_data.get("vendor_category"),
                "remarks": vendor_data.get("remarks"),
                
                # Form completion tracking
                "business_details_completed": False,
                "contact_details_completed": False,
                "banking_details_completed": False,
                "compliance_completed": False,
                
                # Communication tracking
                "follow_ups_count": 0
            }
            
            created_vendor = await cosmos.create_item(
                container_name=settings.COSMOS_CONTAINER_Vendordetails,
                item=vendor_doc
            )
            
            logger.info(f"Vendor created: {vendor_id}")
            
            # Step 3: Send invitation email (with error handling)
            onboarding_link = f"{settings.FRONTEND_URL}/vendor/onboard/{onboarding_token}"
            email_sent = False
            email_error = None
            
            try:
                from app.services.email_service import get_email_service
                email_service = await get_email_service()
                
                email_result = await email_service.send_invitation_email(
                    vendor_email=vendor_data["vendor_email"],
                    vendor_name=vendor_data["vendor_name"],
                    onboarding_link=onboarding_link
                )
                
                logger.info(f"Invitation email sent: {email_result.get('message_id')}")
                email_sent = True
                created_vendor["invitation_sent_at"] = datetime.utcnow().isoformat()
                created_vendor["email_message_id"] = email_result.get("message_id")
            except Exception as email_exception:
                # Log error but don't fail vendor creation
                email_error = str(email_exception)
                logger.error(f"Failed to send invitation email to {vendor_data['vendor_email']}: {email_error}")
                logger.warning(f"Vendor {vendor_id} created but email failed. Onboarding link: {onboarding_link}")
                # Store error for later retry
                created_vendor["email_error"] = email_error
                created_vendor["email_retry_required"] = True
            
            # Step 4: Update vendor status
            created_vendor["status"] = "invitation_sent" if email_sent else "created_pending_email"
            
            await cosmos.upsert_item(
                container_name=settings.COSMOS_CONTAINER_Vendordetails,
                item=created_vendor
            )
            
            return {
                "vendor_id": vendor_id,
                "status": "invitation_sent" if email_sent else "created_pending_email",
                "message": "Vendor request created and invitation email sent successfully" if email_sent else f"Vendor request created but email failed: {email_error}. Onboarding link: {onboarding_link}",
                "onboarding_link_sent": email_sent,
                "onboarding_link": onboarding_link,  # Include link in response for manual sending if needed
                "email_message_id": created_vendor.get("email_message_id"),
                "email_error": email_error if not email_sent else None
            }
            
        except Exception as e:
            logger.error(f"Vendor intake failed: {str(e)}")
            raise
    
    async def verify_onboarding_token(
        self,
        token: str
    ) -> Dict[str, Any]:
        """
        Verify onboarding token validity
        
        Args:
            token: Onboarding token from URL
        
        Returns:
            Vendor info if token valid
        """
        try:
            from app.services.cosmos_service import get_cosmos_service
            cosmos = await get_cosmos_service()
            
            # Query for vendor with this token
            query = "SELECT * FROM c WHERE c.onboarding_token = @token"
            params = [{"name": "@token", "value": token}]
            
            vendors = await cosmos.query_items(
                container_name=settings.COSMOS_CONTAINER_Vendordetails,
                query=query,
                parameters=params
            )
            
            if not vendors:
                return {"valid": False, "reason": "Token not found"}
            
            vendor = vendors[0]
            
            # Check expiry
            token_expires_at = datetime.fromisoformat(vendor["token_expires_at"].replace("Z", "+00:00"))
            if datetime.utcnow() > token_expires_at.replace(tzinfo=None):
                return {"valid": False, "reason": "Token expired"}
            
            # Check if already used
            if vendor.get("status") in ["validated", "denied", "deleted"]:
                return {"valid": False, "reason": "Onboarding already completed or closed"}
            
            return {
                "valid": True,
                "vendor_id": vendor["id"],
                "vendor_email": vendor["vendor_email"],
                "vendor_name": vendor["vendor_name"],
                "status": vendor["status"]
            }
            
        except Exception as e:
            logger.error(f"Token verification failed: {str(e)}")
            raise


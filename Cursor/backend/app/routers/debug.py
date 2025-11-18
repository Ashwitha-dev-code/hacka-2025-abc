"""
Debug Endpoints
For troubleshooting configuration issues
"""

from fastapi import APIRouter, Depends
from typing import Dict, Any
import logging

from app.core.config import settings, is_admin_email

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/debug/admin-emails")
async def debug_admin_emails():
    """
    Debug endpoint to check admin email configuration
    """
    return {
        "admin_emails_config": settings.ADMIN_EMAILS,
        "admin_emails_list": [email.strip() for email in settings.ADMIN_EMAILS.split(',') if email.strip()] if settings.ADMIN_EMAILS else [],
        "total_admin_emails": len([email.strip() for email in settings.ADMIN_EMAILS.split(',') if email.strip()]) if settings.ADMIN_EMAILS else 0
    }


@router.get("/debug/check-admin/{email}")
async def debug_check_admin(email: str):
    """
    Debug endpoint to check if an email is considered admin
    """
    is_admin = is_admin_email(email)
    
    return {
        "email": email,
        "is_admin": is_admin,
        "admin_emails_config": settings.ADMIN_EMAILS,
        "admin_emails_list": [email.strip() for email in settings.ADMIN_EMAILS.split(',') if email.strip()] if settings.ADMIN_EMAILS else []
    }
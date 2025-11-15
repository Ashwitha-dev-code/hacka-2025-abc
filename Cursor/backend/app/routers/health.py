"""
Health Check Endpoints
System health and readiness probes
"""

from fastapi import APIRouter, Depends
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/health", summary="Basic health check")
async def health_check() -> Dict[str, str]:
    """
    Basic health endpoint
    Returns 200 if service is running
    """
    return {
        "status": "healthy",
        "service": "vendor-onboarding-api",
        "version": "1.0.0"
    }


@router.get("/health/ready", summary="Readiness probe")
async def readiness_check() -> Dict[str, Any]:
    """
    Readiness check - verifies database connectivity
    """
    try:
        from app.services.cosmos_service import get_cosmos_service
        
        cosmos = await get_cosmos_service()
        
        # Simple query to test connection
        query = "SELECT VALUE COUNT(1) FROM c"
        result = await cosmos.query_items(
            container_name="Vendordetails",
            query=query,
            max_items=1
        )
        
        return {
            "status": "ready",
            "database": "connected",
            "vendor_count": result[0] if result else 0
        }
        
    except Exception as e:
        logger.error(f"Readiness check failed: {str(e)}")
        return {
            "status": "not_ready",
            "database": "disconnected",
            "error": str(e)
        }


@router.get("/health/live", summary="Liveness probe")
async def liveness_check() -> Dict[str, str]:
    """
    Liveness probe
    Returns 200 if process is alive
    """
    return {
        "status": "alive"
    }


@router.get("/health/agno", summary="AGNO AgentOS health check")
async def agno_health_check() -> Dict[str, Any]:
    """
    Check if AGNO runtime and agents are properly initialized
    """
    try:
        from app.agents import get_orchestrator, get_vendor_intake_agent
        
        orchestrator = get_orchestrator()
        vendor_intake = get_vendor_intake_agent()
        
        return {
            "status": "healthy",
            "agno_runtime": "initialized",
            "orchestrator": "available",
            "vendor_intake": "available",
            "message": "All AGNO agents are initialized and ready"
        }
    except RuntimeError as e:
        logger.error(f"AGNO runtime not initialized: {str(e)}")
        return {
            "status": "unhealthy",
            "agno_runtime": "not_initialized",
            "error": str(e),
            "message": "AGNO runtime failed to initialize. Check server logs for details."
        }
    except Exception as e:
        logger.error(f"AGNO health check failed: {str(e)}")
        return {
            "status": "error",
            "agno_runtime": "unknown",
            "error": str(e),
            "message": f"Error checking AGNO status: {str(e)}"
        }

"""
Health Check Endpoints
Includes agent health status
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any
import logging

from app.core.config import settings
from app.agents import (
    get_orchestrator,
    get_vendor_intake_agent,
    get_authentication_agent,
    get_document_intel_agent,
    get_validation_agent,
    get_communication_agent,
    get_insights_agent
)

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/health")
async def health_check() -> Dict[str, Any]:
    """
    Basic health check endpoint
    """
    return {
        "status": "healthy",
        "service": "intelligent-vendor-onboarding",
        "version": "1.0.0"
    }


@router.get("/health/agents")
async def agents_health_check() -> Dict[str, Any]:
    """
    Check health of all AGNO agents
    Returns degraded status if agents are not available, but doesn't block API access
    """
    agents_status = {}
    all_healthy = True
    
    agents_to_check = [
        ("orchestrator", get_orchestrator),
        ("vendor_intake", get_vendor_intake_agent),
        ("authentication", get_authentication_agent),
        ("document_intel", get_document_intel_agent),
        ("validation", get_validation_agent),
        ("communication", get_communication_agent),
        ("insights", get_insights_agent),
    ]
    
    for agent_name, get_agent_func in agents_to_check:
        try:
            agent = get_agent_func()
            agents_status[agent_name] = {
                "status": "healthy",
                "name": agent.name if hasattr(agent, 'name') else agent_name,
                "initialized": True
            }
        except Exception as e:
            # Don't fail the entire health check if agents aren't initialized
            # This allows the API to work even without AGNO AgentOS
            agents_status[agent_name] = {
                "status": "unavailable",
                "error": f"Agent not initialized: {str(e)}",
                "initialized": False
            }
            logger.warning(f"Agent {agent_name} not available: {str(e)}")
            # Don't mark as unhealthy - just unavailable
            # This allows the API to function without AGNO
    
    # API is still healthy even if agents aren't available
    return {
        "status": "healthy",
        "agents": agents_status,
        "total_agents": len(agents_to_check),
        "healthy_agents": sum(1 for a in agents_status.values() if a["status"] == "healthy"),
        "note": "API functions normally without AGNO agents - some AI features may be limited"
    }


@router.get("/health/detailed")
async def detailed_health_check() -> Dict[str, Any]:
    """
    Detailed health check with system information
    """
    try:
        from app.core.monitoring import get_agent_metrics
        from app.core.agent_metrics import get_metrics_service
        
        # Get agent metrics
        aggregated_metrics = get_agent_metrics()
        metrics_service = get_metrics_service()
        performance_summary = metrics_service.get_performance_summary(hours=1)
        
        # Check agents
        agents_health = await agents_health_check()
        
        return {
            "status": "healthy",
            "service": "intelligent-vendor-onboarding",
            "version": "1.0.0",
            "environment": settings.ENVIRONMENT,
            "agents": agents_health["agents"],
            "monitoring": {
                "enabled": settings.ENABLE_AGENT_MONITORING,
                "metrics_enabled": settings.AGENT_METRICS_ENABLED,
                "app_insights_configured": settings.APP_INSIGHTS_CONNECTION_STRING is not None
            },
            "metrics": {
                "aggregated_operations": len(aggregated_metrics),
                "recent_performance": performance_summary
            }
        }
    except Exception as e:
        logger.error(f"Detailed health check failed: {str(e)}")
        return {
            "status": "degraded",
            "error": str(e),
            "service": "intelligent-vendor-onboarding"
        }

"""
Agent Metrics API Router
Provides metrics and performance data for agents
"""

from fastapi import APIRouter, HTTPException
from typing import Optional
import logging

from app.core.agent_metrics import get_metrics_service
from app.core.monitoring import get_agent_metrics

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/performance")
async def get_performance_metrics(
    agent_name: Optional[str] = None,
    hours: int = 24
):
    """
    Get agent performance metrics
    
    Args:
        agent_name: Filter by agent name (optional)
        hours: Number of hours to look back (default: 24)
    
    Returns:
        Performance metrics summary
    """
    try:
        metrics_service = get_metrics_service()
        summary = metrics_service.get_performance_summary(
            agent_name=agent_name,
            hours=hours
        )
        return summary
    except Exception as e:
        logger.error(f"Error retrieving performance metrics: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve performance metrics: {str(e)}"
        )


@router.get("/llm-costs")
async def get_llm_costs(hours: int = 24):
    """
    Get LLM cost estimates
    
    Args:
        hours: Number of hours to look back (default: 24)
    
    Returns:
        LLM cost breakdown
    """
    try:
        metrics_service = get_metrics_service()
        costs = metrics_service.get_llm_cost_estimate(hours=hours)
        return costs
    except Exception as e:
        logger.error(f"Error retrieving LLM costs: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve LLM costs: {str(e)}"
        )


@router.get("/memory-usage")
async def get_memory_usage(
    agent_name: Optional[str] = None,
    hours: int = 24
):
    """
    Get memory usage statistics
    
    Args:
        agent_name: Filter by agent name (optional)
        hours: Number of hours to look back (default: 24)
    
    Returns:
        Memory usage statistics
    """
    try:
        metrics_service = get_metrics_service()
        stats = metrics_service.get_memory_usage_stats(
            agent_name=agent_name,
            hours=hours
        )
        return stats
    except Exception as e:
        logger.error(f"Error retrieving memory usage: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve memory usage: {str(e)}"
        )


@router.get("/aggregated")
async def get_aggregated_metrics():
    """
    Get aggregated agent metrics from monitoring system
    
    Returns:
        Aggregated metrics dictionary
    """
    try:
        metrics = get_agent_metrics()
        return metrics
    except Exception as e:
        logger.error(f"Error retrieving aggregated metrics: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve aggregated metrics: {str(e)}"
        )


"""
Agent Metrics Collection Service
Tracks agent performance, memory usage, and LLM costs over time
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict

from app.core.config import settings
from app.core.monitoring import get_agent_metrics, track_llm_usage, track_memory_operation

logger = logging.getLogger(__name__)


class AgentMetricsService:
    """
    Service for collecting and aggregating agent metrics
    """
    
    def __init__(self):
        self._llm_usage_history: List[Dict[str, Any]] = []
        self._memory_usage_history: List[Dict[str, Any]] = []
        self._performance_history: List[Dict[str, Any]] = []
        self._max_history_size = 10000  # Keep last 10k records
    
    def record_agent_execution(
        self,
        agent_name: str,
        operation: str,
        execution_time_ms: float,
        success: bool,
        tokens_used: Optional[int] = None,
        model: Optional[str] = None,
        memory_operations: Optional[int] = None
    ):
        """
        Record agent execution metrics
        
        Args:
            agent_name: Name of the agent
            operation: Operation name
            execution_time_ms: Execution time in milliseconds
            success: Whether operation succeeded
            tokens_used: LLM tokens used (if applicable)
            model: LLM model used (if applicable)
            memory_operations: Number of memory operations
        """
        if not settings.AGENT_METRICS_ENABLED:
            return
        
        record = {
            "timestamp": datetime.utcnow().isoformat(),
            "agent_name": agent_name,
            "operation": operation,
            "execution_time_ms": execution_time_ms,
            "success": success,
            "tokens_used": tokens_used,
            "model": model,
            "memory_operations": memory_operations
        }
        
        self._performance_history.append(record)
        
        # Trim history if too large
        if len(self._performance_history) > self._max_history_size:
            self._performance_history = self._performance_history[-self._max_history_size:]
        
        # Track LLM usage if applicable
        if tokens_used and model:
            track_llm_usage(
                agent_name=agent_name,
                operation=operation,
                tokens_used=tokens_used,
                model=model
            )
            self._llm_usage_history.append({
                "timestamp": datetime.utcnow().isoformat(),
                "agent_name": agent_name,
                "operation": operation,
                "tokens_used": tokens_used,
                "model": model
            })
            
            if len(self._llm_usage_history) > self._max_history_size:
                self._llm_usage_history = self._llm_usage_history[-self._max_history_size:]
    
    def record_memory_operation(
        self,
        agent_name: str,
        operation: str,
        memory_type: str,
        success: bool
    ):
        """
        Record memory operation
        
        Args:
            agent_name: Name of the agent
            operation: Memory operation (read, write, delete)
            memory_type: Type of memory
            success: Whether operation succeeded
        """
        if not settings.AGENT_METRICS_ENABLED:
            return
        
        track_memory_operation(
            agent_name=agent_name,
            operation=operation,
            memory_type=memory_type,
            success=success
        )
        
        self._memory_usage_history.append({
            "timestamp": datetime.utcnow().isoformat(),
            "agent_name": agent_name,
            "operation": operation,
            "memory_type": memory_type,
            "success": success
        })
        
        if len(self._memory_usage_history) > self._max_history_size:
            self._memory_usage_history = self._memory_usage_history[-self._max_history_size:]
    
    def get_performance_summary(
        self,
        agent_name: Optional[str] = None,
        hours: int = 24
    ) -> Dict[str, Any]:
        """
        Get performance summary for agents
        
        Args:
            agent_name: Filter by agent name (None for all)
            hours: Number of hours to look back
        
        Returns:
            Performance summary dictionary
        """
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        
        filtered = [
            r for r in self._performance_history
            if datetime.fromisoformat(r["timestamp"]) >= cutoff_time
            and (agent_name is None or r["agent_name"] == agent_name)
        ]
        
        if not filtered:
            return {
                "total_operations": 0,
                "success_rate": 0.0,
                "avg_execution_time_ms": 0.0,
                "total_tokens_used": 0
            }
        
        total_ops = len(filtered)
        successful = sum(1 for r in filtered if r["success"])
        total_time = sum(r["execution_time_ms"] for r in filtered)
        total_tokens = sum(r["tokens_used"] or 0 for r in filtered)
        
        # Group by agent
        by_agent = defaultdict(lambda: {"count": 0, "success": 0, "total_time": 0.0, "tokens": 0})
        for r in filtered:
            agent = r["agent_name"]
            by_agent[agent]["count"] += 1
            if r["success"]:
                by_agent[agent]["success"] += 1
            by_agent[agent]["total_time"] += r["execution_time_ms"]
            by_agent[agent]["tokens"] += r["tokens_used"] or 0
        
        agent_stats = {}
        for agent, stats in by_agent.items():
            agent_stats[agent] = {
                "operations": stats["count"],
                "success_rate": stats["success"] / stats["count"] if stats["count"] > 0 else 0.0,
                "avg_execution_time_ms": stats["total_time"] / stats["count"] if stats["count"] > 0 else 0.0,
                "total_tokens_used": stats["tokens"]
            }
        
        return {
            "total_operations": total_ops,
            "success_rate": successful / total_ops if total_ops > 0 else 0.0,
            "avg_execution_time_ms": total_time / total_ops if total_ops > 0 else 0.0,
            "total_tokens_used": total_tokens,
            "by_agent": agent_stats,
            "time_range_hours": hours
        }
    
    def get_llm_cost_estimate(
        self,
        hours: int = 24
    ) -> Dict[str, Any]:
        """
        Estimate LLM costs based on token usage
        
        Args:
            hours: Number of hours to look back
        
        Returns:
            Cost estimate breakdown
        """
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        
        filtered = [
            r for r in self._llm_usage_history
            if datetime.fromisoformat(r["timestamp"]) >= cutoff_time
        ]
        
        # Token pricing (approximate, update with actual Azure OpenAI pricing)
        pricing = {
            "gpt-4o-mini": {"input": 0.15 / 1_000_000, "output": 0.60 / 1_000_000},
            "gpt-4o": {"input": 2.50 / 1_000_000, "output": 10.00 / 1_000_000},
            "gpt-4": {"input": 30.00 / 1_000_000, "output": 60.00 / 1_000_000},
        }
        
        total_cost = 0.0
        by_model = defaultdict(lambda: {"tokens": 0, "cost": 0.0})
        
        for record in filtered:
            model = record["model"]
            tokens = record["tokens_used"]
            
            # Estimate 80% input, 20% output tokens
            input_tokens = int(tokens * 0.8)
            output_tokens = int(tokens * 0.2)
            
            model_pricing = pricing.get(model, pricing["gpt-4o-mini"])
            cost = (input_tokens * model_pricing["input"]) + (output_tokens * model_pricing["output"])
            
            total_cost += cost
            by_model[model]["tokens"] += tokens
            by_model[model]["cost"] += cost
        
        return {
            "total_cost_usd": total_cost,
            "total_tokens": sum(r["tokens_used"] for r in filtered),
            "by_model": dict(by_model),
            "time_range_hours": hours
        }
    
    def get_memory_usage_stats(
        self,
        agent_name: Optional[str] = None,
        hours: int = 24
    ) -> Dict[str, Any]:
        """
        Get memory usage statistics
        
        Args:
            agent_name: Filter by agent name
            hours: Number of hours to look back
        
        Returns:
            Memory usage statistics
        """
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        
        filtered = [
            r for r in self._memory_usage_history
            if datetime.fromisoformat(r["timestamp"]) >= cutoff_time
            and (agent_name is None or r["agent_name"] == agent_name)
        ]
        
        if not filtered:
            return {
                "total_operations": 0,
                "success_rate": 0.0,
                "by_type": {},
                "by_agent": {}
            }
        
        total_ops = len(filtered)
        successful = sum(1 for r in filtered if r["success"])
        
        by_type = defaultdict(lambda: {"count": 0, "success": 0})
        by_agent = defaultdict(lambda: {"count": 0, "success": 0})
        
        for r in filtered:
            by_type[r["memory_type"]]["count"] += 1
            by_agent[r["agent_name"]]["count"] += 1
            if r["success"]:
                by_type[r["memory_type"]]["success"] += 1
                by_agent[r["agent_name"]]["success"] += 1
        
        return {
            "total_operations": total_ops,
            "success_rate": successful / total_ops if total_ops > 0 else 0.0,
            "by_type": {
                k: {
                    "count": v["count"],
                    "success_rate": v["success"] / v["count"] if v["count"] > 0 else 0.0
                }
                for k, v in by_type.items()
            },
            "by_agent": {
                k: {
                    "count": v["count"],
                    "success_rate": v["success"] / v["count"] if v["count"] > 0 else 0.0
                }
                for k, v in by_agent.items()
            },
            "time_range_hours": hours
        }


# Global metrics service instance
_metrics_service: Optional[AgentMetricsService] = None


def get_metrics_service() -> AgentMetricsService:
    """
    Get or create metrics service instance
    """
    global _metrics_service
    if _metrics_service is None:
        _metrics_service = AgentMetricsService()
    return _metrics_service


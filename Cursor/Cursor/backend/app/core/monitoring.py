"""
Azure Application Insights Monitoring
Provides observability for agent operations and system performance
"""

import logging
import time
from functools import wraps
from typing import Any, Callable, Dict, Optional
from contextlib import contextmanager

from app.core.config import settings

logger = logging.getLogger(__name__)

# Azure Application Insights client (lazy initialization)
_app_insights_configured = False
_tracer = None
_metrics = {}


def initialize_monitoring():
    """
    Initialize Azure Application Insights monitoring
    """
    global _app_insights_configured, _tracer
    
    if not settings.ENABLE_AGENT_MONITORING:
        logger.info("Agent monitoring is disabled")
        return
    
    if not settings.APP_INSIGHTS_CONNECTION_STRING:
        logger.warning("APP_INSIGHTS_CONNECTION_STRING not set - monitoring will use logging only")
        return
    
    try:
        from azure.monitor.opentelemetry import configure_azure_monitor
        from opentelemetry import trace
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor
        
        # Configure Azure Monitor
        configure_azure_monitor(
            connection_string=settings.APP_INSIGHTS_CONNECTION_STRING,
            disable_logging=False,
            disable_metrics=False,
            disable_tracing=False,
        )
        
        # Get tracer
        _tracer = trace.get_tracer(__name__)
        _app_insights_configured = True
        
        logger.info("Azure Application Insights monitoring initialized successfully")
        
    except ImportError:
        logger.warning("Azure monitoring packages not installed - install opentelemetry packages")
    except Exception as e:
        logger.error(f"Failed to initialize Azure Application Insights: {str(e)}")
        _app_insights_configured = False


def track_agent_operation(
    agent_name: str,
    operation: str,
    **custom_dimensions: Any
):
    """
    Decorator to track agent operations with metrics and tracing
    
    Args:
        agent_name: Name of the agent
        operation: Operation name
        **custom_dimensions: Additional custom dimensions for metrics
    """
    def decorator(func: Callable):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.time()
            success = False
            error = None
            
            # Create span for distributed tracing
            span_name = f"{agent_name}.{operation}"
            
            if _tracer:
                with _tracer.start_as_current_span(span_name) as span:
                    span.set_attribute("agent.name", agent_name)
                    span.set_attribute("agent.operation", operation)
                    span.set_attribute("agent.function", func.__name__)
                    
                    # Add custom dimensions as span attributes
                    for key, value in custom_dimensions.items():
                        span.set_attribute(f"agent.{key}", str(value))
                    
                    try:
                        result = await func(*args, **kwargs)
                        success = True
                        span.set_attribute("agent.success", True)
                        return result
                    except Exception as e:
                        error = str(e)
                        span.set_attribute("agent.success", False)
                        span.set_attribute("agent.error", error)
                        span.record_exception(e)
                        raise
                    finally:
                        execution_time = time.time() - start_time
                        span.set_attribute("agent.execution_time_ms", execution_time * 1000)
                        _record_agent_metric(
                            agent_name=agent_name,
                            operation=operation,
                            execution_time=execution_time,
                            success=success,
                            error=error,
                            **custom_dimensions
                        )
            else:
                # No tracing, just metrics
                try:
                    result = await func(*args, **kwargs)
                    success = True
                    return result
                except Exception as e:
                    error = str(e)
                    raise
                finally:
                    execution_time = time.time() - start_time
                    _record_agent_metric(
                        agent_name=agent_name,
                        operation=operation,
                        execution_time=execution_time,
                        success=success,
                        error=error,
                        **custom_dimensions
                    )
        
        return async_wrapper
    return decorator


@contextmanager
def agent_span(agent_name: str, operation: str, **attributes):
    """
    Context manager for creating agent operation spans
    
    Usage:
        with agent_span("OrchestratorAgent", "handle_vendor_request", vendor_id="123"):
            # agent operation code
    """
    if _tracer:
        span_name = f"{agent_name}.{operation}"
        with _tracer.start_as_current_span(span_name) as span:
            span.set_attribute("agent.name", agent_name)
            span.set_attribute("agent.operation", operation)
            for key, value in attributes.items():
                span.set_attribute(f"agent.{key}", str(value))
            yield span
    else:
        yield None


def _record_agent_metric(
    agent_name: str,
    operation: str,
    execution_time: float,
    success: bool,
    error: Optional[str] = None,
    **custom_dimensions: Any
):
    """
    Record agent operation metrics
    
    Args:
        agent_name: Name of the agent
        operation: Operation name
        execution_time: Execution time in seconds
        success: Whether operation succeeded
        error: Error message if failed
        **custom_dimensions: Additional dimensions
    """
    if not settings.AGENT_METRICS_ENABLED:
        return
    
    # Log structured metrics
    metric_data = {
        "agent_name": agent_name,
        "operation": operation,
        "execution_time_ms": execution_time * 1000,
        "success": success,
        "timestamp": time.time(),
        **custom_dimensions
    }
    
    if error:
        metric_data["error"] = error
    
    # Store in metrics dict for potential export
    metric_key = f"{agent_name}.{operation}"
    if metric_key not in _metrics:
        _metrics[metric_key] = {
            "count": 0,
            "total_time": 0.0,
            "success_count": 0,
            "error_count": 0
        }
    
    _metrics[metric_key]["count"] += 1
    _metrics[metric_key]["total_time"] += execution_time
    if success:
        _metrics[metric_key]["success_count"] += 1
    else:
        _metrics[metric_key]["error_count"] += 1
    
    # Log as structured log for Application Insights ingestion
    log_level = logging.INFO if success else logging.ERROR
    logger.log(
        log_level,
        f"Agent metric: {agent_name}.{operation}",
        extra={
            "metric_type": "agent_operation",
            **metric_data
        }
    )


def track_llm_usage(
    agent_name: str,
    operation: str,
    tokens_used: int,
    model: str,
    cost_estimate: Optional[float] = None
):
    """
    Track LLM token usage and costs
    
    Args:
        agent_name: Name of the agent using LLM
        operation: Operation name
        tokens_used: Number of tokens used
        model: Model name
        cost_estimate: Estimated cost in USD
    """
    if not settings.AGENT_METRICS_ENABLED:
        return
    
    metric_data = {
        "metric_type": "llm_usage",
        "agent_name": agent_name,
        "operation": operation,
        "tokens_used": tokens_used,
        "model": model,
        "timestamp": time.time()
    }
    
    if cost_estimate:
        metric_data["cost_estimate_usd"] = cost_estimate
    
    logger.info(
        f"LLM usage: {agent_name}.{operation}",
        extra=metric_data
    )


def track_memory_operation(
    agent_name: str,
    operation: str,
    memory_type: str,
    success: bool,
    **custom_dimensions: Any
):
    """
    Track agent memory operations
    
    Args:
        agent_name: Name of the agent
        operation: Memory operation (read, write, delete)
        memory_type: Type of memory (user_memory, session_summary)
        success: Whether operation succeeded
        **custom_dimensions: Additional dimensions
    """
    if not settings.AGENT_METRICS_ENABLED:
        return
    
    metric_data = {
        "metric_type": "memory_operation",
        "agent_name": agent_name,
        "operation": operation,
        "memory_type": memory_type,
        "success": success,
        "timestamp": time.time(),
        **custom_dimensions
    }
    
    log_level = logging.INFO if success else logging.WARNING
    logger.log(
        log_level,
        f"Memory operation: {agent_name}.{operation}",
        extra=metric_data
    )


def get_agent_metrics() -> Dict[str, Any]:
    """
    Get aggregated agent metrics
    
    Returns:
        Dictionary of aggregated metrics
    """
    aggregated = {}
    
    for metric_key, stats in _metrics.items():
        avg_time = stats["total_time"] / stats["count"] if stats["count"] > 0 else 0.0
        success_rate = stats["success_count"] / stats["count"] if stats["count"] > 0 else 0.0
        
        aggregated[metric_key] = {
            "count": stats["count"],
            "avg_execution_time_ms": avg_time * 1000,
            "total_execution_time_ms": stats["total_time"] * 1000,
            "success_count": stats["success_count"],
            "error_count": stats["error_count"],
            "success_rate": success_rate
        }
    
    return aggregated


def log_agent_event(
    agent_name: str,
    event_type: str,
    message: str,
    level: int = logging.INFO,
    **extra_context: Any
):
    """
    Log agent event with structured context
    
    Args:
        agent_name: Name of the agent
        event_type: Type of event (delegation, decision, error, etc.)
        message: Event message
        level: Logging level
        **extra_context: Additional context data
    """
    logger.log(
        level,
        message,
        extra={
            "agent_name": agent_name,
            "event_type": event_type,
            **extra_context
        }
    )


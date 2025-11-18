"""
Structured Logging Configuration
JSON-formatted logs for Azure Application Insights
"""

import logging
import json
import sys
from datetime import datetime
from typing import Any, Dict


class StructuredFormatter(logging.Formatter):
    """
    Custom formatter that outputs JSON-structured logs
    Optimized for Azure Application Insights ingestion
    """
    
    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record as JSON
        """
        log_data = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # Add extra fields if present
        if hasattr(record, "context"):
            log_data["context"] = record.context
        
        return json.dumps(log_data)


class StructuredLogger:
    """
    Wrapper for structured logging with context support
    """
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
    
    def info(self, message: str, **context: Any) -> None:
        """Log info message with context"""
        extra = {"context": context} if context else {}
        self.logger.info(message, extra=extra)
    
    def warning(self, message: str, **context: Any) -> None:
        """Log warning message with context"""
        extra = {"context": context} if context else {}
        self.logger.warning(message, extra=extra)
    
    def error(self, message: str, error: Exception = None, **context: Any) -> None:
        """Log error message with context and exception"""
        if error:
            context["error_type"] = type(error).__name__
            context["error_message"] = str(error)
        extra = {"context": context} if context else {}
        self.logger.error(message, extra=extra, exc_info=error)
    
    def debug(self, message: str, **context: Any) -> None:
        """Log debug message with context"""
        extra = {"context": context} if context else {}
        self.logger.debug(message, extra=extra)


def setup_logging() -> None:
    """
    Configure application-wide logging
    """
    # Get root logger
    root_logger = logging.getLogger()
    
    # Clear existing handlers
    root_logger.handlers.clear()
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(StructuredFormatter())
    
    # Set log level from environment
    from app.core.config import settings
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    root_logger.setLevel(log_level)
    console_handler.setLevel(log_level)
    
    # Add handler
    root_logger.addHandler(console_handler)
    
    # Configure third-party loggers
    logging.getLogger("uvicorn").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("azure").setLevel(logging.WARNING)


"""
AGNO AgentOS Multi-Agent System
Specialized agents for vendor onboarding workflow
"""

from agno.agent import Agent, RunOutput
from agno.db.mongo import MongoDb
from agno.db.in_memory import InMemoryDb
from typing import Optional, List, Dict, Any
import logging

from app.core.config import settings
from app.core.monitoring import log_agent_event, track_memory_operation
from app.agents.cosmos_db_adapter import CosmosDbAdapter

logger = logging.getLogger(__name__)

# Global agent instances
_orchestrator = None
_vendor_intake = None
_authentication = None
_document_intel = None
_validation = None
_communication = None
_insights = None
_comprehensive_validation = None
_storage = None


async def initialize_agno_runtime():
    """
    Initialize AGNO runtime with Azure Cosmos storage
    Creates all agent instances with memory features enabled
    """
    global _orchestrator, _vendor_intake, _authentication
    global _document_intel, _validation, _communication, _insights, _comprehensive_validation, _storage
    
    try:
        # Initialize Cosmos DB NoSQL (SQL API) storage for agent memory
        # Use custom CosmosDbAdapter that works with existing Cosmos DB SQL API
        storage = None
        
        try:
            # Use Cosmos DB SQL API adapter for AGNO agents
            # This uses the same Cosmos DB account as the main application
            # Container names default to: agno_sessions, agno_memories, etc.
            storage = CosmosDbAdapter()
            
            logger.info("AGNO storage initialized with Azure Cosmos DB NoSQL (SQL API)")
            
        except Exception as cosmos_error:
            logger.warning(
                f"Failed to initialize Cosmos DB SQL API adapter: {str(cosmos_error)}. "
                "Falling back to in-memory database. Agent memories will not persist across restarts."
            )
            logger.info("Using InMemoryDb for AGNO agents (development mode)")
            storage = InMemoryDb()
        
        _storage = storage
        
        # Import and create agent instances with memory features
        from app.agents.orchestrator import OrchestratorAgent
        from app.agents.vendor_intake import VendorIntakeAgent
        from app.agents.authentication import AuthenticationAgent
        from app.agents.document_intel import DocumentIntelligenceAgent
        from app.agents.validation import ValidationAgent
        from app.agents.communication import CommunicationAgent
        from app.agents.insights import InsightsAgent
        from app.agents.comprehensive_validation import ComprehensiveValidationAgent
        
        # Create agents with memory configuration
        _orchestrator = OrchestratorAgent(
            db=storage,
            enable_user_memories=True,
            enable_session_summaries=True,
            tool_call_limit=10
        )
        _vendor_intake = VendorIntakeAgent(
            db=storage,
            enable_user_memories=True,
            enable_session_summaries=True,
            tool_call_limit=10
        )
        _authentication = AuthenticationAgent(
            db=storage,
            enable_user_memories=True,
            tool_call_limit=10
        )
        _document_intel = DocumentIntelligenceAgent(
            db=storage,
            enable_user_memories=True,
            tool_call_limit=10
        )
        _validation = ValidationAgent(
            db=storage,
            enable_user_memories=True,
            tool_call_limit=10,
            enable_web_search=settings.ENVIRONMENT == "production"  # Enable in production
        )
        _communication = CommunicationAgent(
            db=storage,
            enable_user_memories=True,
            enable_session_summaries=True,
            tool_call_limit=10
        )
        _insights = InsightsAgent(
            db=storage,
            enable_user_memories=True,
            tool_call_limit=10,
            enable_web_search=settings.ENVIRONMENT == "production"  # Enable in production
        )
        _comprehensive_validation = ComprehensiveValidationAgent(
            db=storage,
            enable_user_memories=True,
            tool_call_limit=10
        )
        
        # Set up agent references for orchestrator
        _orchestrator.set_agents(
            vendor_intake=_vendor_intake,
            authentication=_authentication,
            document_intel=_document_intel,
            validation=_validation,
            communication=_communication,
            insights=_insights
        )
        
        # Track agent initialization
        log_agent_event(
            agent_name="System",
            event_type="initialization",
            message="All AGNO agents initialized successfully with memory features",
            agent_count=7,
            memory_enabled=True,
            session_summaries_enabled=True
        )
        
        logger.info("All AGNO agents initialized successfully with memory features")
        
    except Exception as e:
        logger.error(f"Failed to initialize AGNO runtime: {str(e)}")
        raise


def get_orchestrator() -> Agent:
    """Get orchestrator agent instance"""
    if _orchestrator is None:
        raise RuntimeError("AGNO runtime not initialized")
    return _orchestrator


def get_vendor_intake_agent() -> Agent:
    """Get vendor intake agent instance"""
    if _vendor_intake is None:
        raise RuntimeError("AGNO runtime not initialized")
    return _vendor_intake


def get_authentication_agent() -> Agent:
    """Get authentication agent instance"""
    if _authentication is None:
        raise RuntimeError("AGNO runtime not initialized")
    return _authentication


def get_document_intel_agent() -> Agent:
    """Get document intelligence agent instance"""
    if _document_intel is None:
        raise RuntimeError("AGNO runtime not initialized")
    return _document_intel


def get_validation_agent() -> Agent:
    """Get validation agent instance"""
    if _validation is None:
        raise RuntimeError("AGNO runtime not initialized")
    return _validation


def get_communication_agent() -> Agent:
    """Get communication agent instance"""
    if _communication is None:
        raise RuntimeError("AGNO runtime not initialized")
    return _communication


def get_insights_agent() -> Agent:
    """Get insights agent instance"""
    if _insights is None:
        raise RuntimeError("AGNO runtime not initialized")
    return _insights


def get_comprehensive_validation_agent() -> Agent:
    """Get comprehensive validation agent instance"""
    if _comprehensive_validation is None:
        raise RuntimeError("AGNO runtime not initialized")
    return _comprehensive_validation


def get_storage():
    """Get shared storage instance"""
    if _storage is None:
        raise RuntimeError("AGNO runtime not initialized")
    return _storage


# Memory helper functions

def get_vendor_memories(vendor_id: str) -> List[Dict[str, Any]]:
    """
    Retrieve user memories for a vendor
    
    Args:
        vendor_id: Vendor ID (used as user_id)
    
    Returns:
        List of memory dictionaries
    """
    if _storage is None:
        logger.warning("AGNO storage not initialized")
        return []
    
    try:
        result = _storage.get_user_memories(user_id=vendor_id, deserialize=False)
        # Handle both return types: List[UserMemory] or Tuple[List[Dict], int]
        if isinstance(result, tuple):
            memories, _ = result
            return [mem if isinstance(mem, dict) else mem.model_dump() for mem in memories] if memories else []
        else:
            # Convert UserMemory objects to dicts if needed
            return [mem if isinstance(mem, dict) else mem.model_dump() for mem in result] if result else []
    except Exception as e:
        logger.error(f"Failed to retrieve vendor memories: {str(e)}")
        return []


def get_onboarding_session_summary(session_id: str) -> Optional[Dict[str, Any]]:
    """
    Retrieve session summary for an onboarding session
    
    Args:
        session_id: Session ID
    
    Returns:
        Session summary dictionary or None
    """
    if _storage is None:
        logger.warning("AGNO storage not initialized")
        return None
    
    try:
        from agno.db.base import SessionType
        session = _storage.get_session(
            session_id=session_id,
            session_type=SessionType.AGENT
        )
        if session and hasattr(session, 'summary'):
            return {
                "session_id": session_id,
                "summary": session.summary,
                "created_at": getattr(session, 'created_at', None),
                "updated_at": getattr(session, 'updated_at', None)
            }
        return None
    except Exception as e:
        logger.error(f"Failed to retrieve session summary: {str(e)}")
        return None


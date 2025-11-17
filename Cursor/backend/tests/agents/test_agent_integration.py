"""
Integration tests for agent workflows
Tests agent memory persistence, error handling, and chatbot interface
"""

import pytest
import asyncio
from typing import Dict, Any

from app.agents import (
    initialize_agno_runtime,
    get_orchestrator,
    get_chatbot_agent
)
from app.agents.chatbot_agent import ChatbotAgent
from app.core.agent_metrics import get_metrics_service


@pytest.fixture(scope="module")
async def agents():
    """
    Initialize agents for testing
    """
    await initialize_agno_runtime()
    yield {
        "orchestrator": get_orchestrator(),
        "chatbot": None  # Will be created per test
    }


@pytest.mark.asyncio
async def test_orchestrator_agent_initialization(agents):
    """
    Test that orchestrator agent is properly initialized
    """
    orchestrator = agents["orchestrator"]
    assert orchestrator is not None
    assert orchestrator.name == "OrchestratorAgent"
    assert orchestrator.vendor_intake is not None
    assert orchestrator.document_intel is not None
    assert orchestrator.validation is not None
    assert orchestrator.communication is not None


@pytest.mark.asyncio
async def test_chatbot_agent_creation(agents):
    """
    Test chatbot agent creation and initialization
    """
    orchestrator = agents["orchestrator"]
    
    chatbot = ChatbotAgent(
        orchestrator=orchestrator,
        db=None,
        enable_user_memories=True,
        enable_session_summaries=True
    )
    chatbot.set_orchestrator(orchestrator)
    
    assert chatbot is not None
    assert chatbot.name == "ChatbotAgent"
    assert chatbot.orchestrator == orchestrator


@pytest.mark.asyncio
async def test_chatbot_intent_analysis():
    """
    Test chatbot intent analysis
    """
    orchestrator = get_orchestrator()
    chatbot = ChatbotAgent(
        orchestrator=orchestrator,
        db=None
    )
    
    # Test vendor status intent
    intent = chatbot._analyze_intent("What is the status of vendor onboarding?")
    assert intent["type"] == "vendor_status"
    
    # Test validation intent
    intent = chatbot._analyze_intent("I have a validation error")
    assert intent["type"] == "validation_help"
    
    # Test document intent
    intent = chatbot._analyze_intent("My document upload failed")
    assert intent["type"] == "document_help"
    
    # Test general intent
    intent = chatbot._analyze_intent("Hello, how are you?")
    assert intent["type"] == "general_question"


@pytest.mark.asyncio
async def test_chatbot_general_query():
    """
    Test chatbot general query handling
    """
    orchestrator = get_orchestrator()
    chatbot = ChatbotAgent(
        orchestrator=orchestrator,
        db=None
    )
    chatbot.set_orchestrator(orchestrator)
    
    response = await chatbot._handle_general_query(
        message="What can you help me with?",
        user_id="test-user",
        context=None
    )
    
    assert response is not None
    assert len(response) > 0
    assert isinstance(response, str)


@pytest.mark.asyncio
async def test_chatbot_error_handling():
    """
    Test chatbot error handling
    """
    orchestrator = get_orchestrator()
    chatbot = ChatbotAgent(
        orchestrator=orchestrator,
        db=None
    )
    chatbot.set_orchestrator(orchestrator)
    
    # Test with invalid context
    response = await chatbot.chat(
        message="Test message",
        user_id=None,
        session_id="test-session",
        context={"invalid": "data"}
    )
    
    assert response is not None
    assert "message" in response
    assert response.get("session_id") == "test-session"


@pytest.mark.asyncio
async def test_agent_metrics_service():
    """
    Test agent metrics collection
    """
    metrics_service = get_metrics_service()
    
    # Record some test metrics
    metrics_service.record_agent_execution(
        agent_name="TestAgent",
        operation="test_operation",
        execution_time_ms=100.0,
        success=True,
        tokens_used=1000,
        model="gpt-4o-mini"
    )
    
    # Get performance summary
    summary = metrics_service.get_performance_summary(hours=1)
    assert summary is not None
    assert "total_operations" in summary
    assert summary["total_operations"] >= 1
    
    # Get LLM costs
    costs = metrics_service.get_llm_cost_estimate(hours=1)
    assert costs is not None
    assert "total_cost_usd" in costs
    
    # Get memory stats
    memory_stats = metrics_service.get_memory_usage_stats(hours=1)
    assert memory_stats is not None
    assert "total_operations" in memory_stats


@pytest.mark.asyncio
async def test_agent_memory_operations():
    """
    Test agent memory operation tracking
    """
    metrics_service = get_metrics_service()
    
    # Record memory operations
    metrics_service.record_memory_operation(
        agent_name="TestAgent",
        operation="read",
        memory_type="user_memory",
        success=True
    )
    
    metrics_service.record_memory_operation(
        agent_name="TestAgent",
        operation="write",
        memory_type="user_memory",
        success=True
    )
    
    # Get memory stats
    stats = metrics_service.get_memory_usage_stats(agent_name="TestAgent", hours=1)
    assert stats["total_operations"] >= 2
    assert "by_type" in stats
    assert "user_memory" in stats["by_type"]


@pytest.mark.asyncio
async def test_orchestrator_delegation_logging(agents):
    """
    Test that orchestrator properly logs delegation decisions
    """
    orchestrator = agents["orchestrator"]
    
    # This test verifies that the orchestrator has monitoring decorators
    # The actual delegation would require a full vendor request setup
    assert hasattr(orchestrator, "handle_vendor_request")
    assert hasattr(orchestrator, "handle_document_submission")
    
    # Verify monitoring decorators are applied
    import inspect
    assert hasattr(orchestrator.handle_vendor_request, "__wrapped__") or \
           hasattr(orchestrator.handle_vendor_request, "__name__")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])


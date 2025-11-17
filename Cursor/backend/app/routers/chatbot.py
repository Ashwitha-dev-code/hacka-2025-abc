"""
Chatbot API Router
Provides conversational interface to the agent system
"""

from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any, AsyncGenerator
import logging
import json

from app.core.config import settings
from app.agents.chatbot_agent import ChatbotAgent
from app.agents import (
    get_orchestrator,
    get_vendor_intake_agent,
    get_authentication_agent,
    get_document_intel_agent,
    get_validation_agent,
    get_communication_agent,
    get_insights_agent,
    get_comprehensive_validation_agent,
    get_storage
)

logger = logging.getLogger(__name__)

router = APIRouter()

# Global chatbot agent instance
_chatbot_agent: Optional[ChatbotAgent] = None


async def get_chatbot_agent() -> ChatbotAgent:
    """
    Get or create chatbot agent instance
    """
    global _chatbot_agent
    
    if _chatbot_agent is None:
        from app.agents import initialize_agno_runtime
        # Ensure agents are initialized
        try:
            await initialize_agno_runtime()
        except Exception as e:
            logger.warning(f"AGNO runtime initialization warning: {str(e)}")
            # May already be initialized, continue
        
        # Get shared storage
        try:
            storage = get_storage()
        except RuntimeError:
            logger.warning("Storage not available, chatbot will use in-memory storage")
            storage = None
        
        # Get all agents (all 8 specialized agents)
        orchestrator = get_orchestrator()
        vendor_intake = get_vendor_intake_agent()
        authentication = get_authentication_agent()
        document_intel = get_document_intel_agent()
        validation = get_validation_agent()
        communication = get_communication_agent()
        insights = get_insights_agent()
        comprehensive_validation = get_comprehensive_validation_agent()
        
        # Create chatbot agent with shared storage
        _chatbot_agent = ChatbotAgent(
            orchestrator=orchestrator,
            db=storage,  # Use shared storage for memories and sessions
            enable_user_memories=True,
            enable_session_summaries=True,
            enable_web_search=True  # Enable web search for chatbot
        )
        
        # Set orchestrator and all 8 specialized agents
        _chatbot_agent.set_orchestrator(orchestrator)
        _chatbot_agent.set_agents(
            vendor_intake=vendor_intake,
            authentication=authentication,
            document_intel=document_intel,
            validation=validation,
            communication=communication,
            insights=insights,
            comprehensive_validation=comprehensive_validation
        )
        
        logger.info("ChatbotAgent initialized with database connection and all 8 specialized agent references")
    
    return _chatbot_agent


class ChatMessage(BaseModel):
    """Chat message request model"""
    message: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    """Chat response model"""
    message: str
    intent: Optional[Dict[str, Any]] = None
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    error: Optional[str] = None


async def stream_chat_response(
    agent: ChatbotAgent,
    message: str,
    user_id: Optional[str],
    session_id: Optional[str],
    context: Optional[Dict[str, Any]]
) -> AsyncGenerator[str, None]:
    """
    Stream chat response chunk by chunk
    
    Args:
        agent: ChatbotAgent instance
        message: User message
        user_id: User ID
        session_id: Session ID
        context: Additional context
    
    Yields:
        Text chunks from agent response
    """
    try:
        # Get response from chatbot agent
        response = await agent.chat(
            message=message,
            user_id=user_id,
            session_id=session_id,
            context=context
        )
        
        # Stream the message in chunks
        message_text = response.get("message", "")
        
        # Split into chunks for streaming effect
        chunk_size = 50
        for i in range(0, len(message_text), chunk_size):
            chunk = message_text[i:i + chunk_size]
            yield f"data: {json.dumps({'content': chunk, 'done': False})}\n\n"
            # Small delay for streaming effect
            import asyncio
            await asyncio.sleep(0.05)
        
        # Send final chunk with metadata
        yield f"data: {json.dumps({'content': '', 'done': True, 'intent': response.get('intent'), 'session_id': session_id})}\n\n"
        
    except Exception as e:
        logger.error(f"Error streaming chat response: {str(e)}")
        error_msg = json.dumps({
            'content': f"Error: {str(e)}",
            'done': True,
            'error': str(e)
        })
        yield f"data: {error_msg}\n\n"


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatMessage,
    agent: ChatbotAgent = Depends(get_chatbot_agent)
):
    """
    Send a chat message and get response
    
    Args:
        request: Chat message request
        agent: ChatbotAgent instance
    
    Returns:
        Chat response
    """
    try:
        response = await agent.chat(
            message=request.message,
            user_id=request.user_id,
            session_id=request.session_id,
            context=request.context
        )
        
        return ChatResponse(
            message=response.get("message", ""),
            intent=response.get("intent"),
            session_id=response.get("session_id") or request.session_id,
            user_id=response.get("user_id") or request.user_id,
            error=response.get("error")
        )
        
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process chat message: {str(e)}"
        )


@router.post("/chat/stream")
async def chat_stream(
    request: ChatMessage,
    agent: ChatbotAgent = Depends(get_chatbot_agent)
):
    """
    Send a chat message and get streaming response
    
    Args:
        request: Chat message request
        agent: ChatbotAgent instance
    
    Returns:
        Streaming response with Server-Sent Events
    """
    try:
        return StreamingResponse(
            stream_chat_response(
                agent=agent,
                message=request.message,
                user_id=request.user_id,
                session_id=request.session_id,
                context=request.context
            ),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no"
            }
        )
        
    except Exception as e:
        logger.error(f"Chat stream error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to stream chat response: {str(e)}"
        )


@router.get("/chat/sessions/{session_id}")
async def get_session_history(
    session_id: str,
    agent: ChatbotAgent = Depends(get_chatbot_agent)
):
    """
    Get conversation history for a session
    
    Args:
        session_id: Session ID
        agent: ChatbotAgent instance
    
    Returns:
        Session history
    """
    try:
        # Retrieve session from agent storage
        if agent.db:
            from agno.db.base import SessionType
            try:
                # Check if db has async get_session method
                if hasattr(agent.db, 'get_session'):
                    session = agent.db.get_session(
                        session_id=session_id,
                        session_type=SessionType.AGENT,
                        deserialize=False
                    )
                    # Handle async if needed
                    if hasattr(session, '__await__'):
                        session = await session
                else:
                    session = None
            except Exception as e:
                logger.warning(f"Could not retrieve session: {str(e)}")
                session = None
            
            if session:
                return {
                    "session_id": session_id,
                    "history": session.get("messages", []) if isinstance(session, dict) else [],
                    "summary": session.get("summary") if isinstance(session, dict) else None
                }
        
        return {
            "session_id": session_id,
            "history": [],
            "summary": None
        }
        
    except Exception as e:
        logger.error(f"Error retrieving session history: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve session history: {str(e)}"
        )


@router.get("/chat/health")
async def chatbot_health():
    """
    Check chatbot service health
    """
    return {
        "status": "healthy",
        "service": "chatbot",
        "agent_available": _chatbot_agent is not None
    }


"""AI Agent Chat Endpoint - Refactored"""
from fastapi import HTTPException
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field, validator
from src.config import DEFAULT_TIMEZONE
import logging

logger = logging.getLogger(__name__)

# Import OpenAI client (primary)
try:
    from src.openai_client import chat_with_agent
    logger.info("Using OpenAI client for chat")
except ImportError as e:
    logger.error(f"Failed to import OpenAI client: {e}")
    def chat_with_agent(*args, **kwargs):
        return {
            'success': False,
            'response': 'AI Agent is not configured. Please set OPENAI_API_KEY.',
            'reasoning': 'AI Agent: OpenAI client not available.',
            'action': 'none',
            'action_data': {},
            'quick_actions': [],
            'schedule_updates': []
        }


class ChatMessage(BaseModel):
    role: str = Field(..., description="Message role: 'user' or 'assistant'")
    content: str = Field(..., min_length=1, description="Message content")
    
    @validator('role')
    def validate_role(cls, v):
        if v not in ['user', 'assistant']:
            raise ValueError("role must be 'user' or 'assistant'")
        return v


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=5000, description="User message")
    conversation_history: Optional[List[ChatMessage]] = Field(default=[], description="Previous conversation messages")
    tasks: Optional[List[Dict]] = Field(default=[], description="Current tasks")
    calendar_free: Optional[List[Dict]] = Field(default=[], description="Available calendar slots")
    habits: Optional[List[Dict]] = Field(default=[], description="Current habits")
    timezone: Optional[str] = Field(default=DEFAULT_TIMEZONE, description="User timezone")
    
    @validator('conversation_history')
    def validate_history(cls, v):
        if v and len(v) > 50:
            raise ValueError("conversation_history cannot exceed 50 messages")
        return v or []


class ChatResponse(BaseModel):
    success: bool
    response: str
    reasoning: str
    action: str
    action_data: Dict[str, Any] = {}
    quick_actions: List[str] = []
    schedule_updates: List[Dict] = []
    tagged_tasks: Optional[List[Dict]] = None
    deadline_analysis: Optional[Dict] = None
    email_template: Optional[Dict] = None


async def handle_chat(request: ChatRequest) -> ChatResponse:
    """
    AI Agent Chat Handler: Process conversational messages and route to agent functions
    
    Args:
        request: Chat request with message, history, tasks, calendar, and habits
        
    Returns:
        ChatResponse with AI response, reasoning, actions, and schedule updates
        
    Raises:
        HTTPException: If chat processing fails
    """
    try:
        logger.info(f"Processing chat request: message_length={len(request.message)}, "
                   f"history_length={len(request.conversation_history)}, "
                   f"tasks_count={len(request.tasks or [])}, "
                   f"calendar_slots={len(request.calendar_free or [])}")
        
        # Convert conversation history to dict format
        history = [
            {'role': msg.role, 'content': msg.content}
            for msg in (request.conversation_history or [])
        ]
        
        # Call chat agent
        result = chat_with_agent(
            user_message=request.message,
            conversation_history=history,
            tasks=request.tasks or [],
            calendar_free=request.calendar_free or [],
            habits=request.habits or [],
            timezone=request.timezone or DEFAULT_TIMEZONE
        )
        
        # Validate result structure
        if not isinstance(result, dict):
            logger.error(f"Invalid result type from chat_with_agent: {type(result)}")
            raise HTTPException(
                status_code=500,
                detail='AI Agent returned invalid response format'
            )
        
        # Convert to response model with defaults
        response = ChatResponse(
            success=result.get('success', False),
            response=result.get('response', 'I apologize, but I encountered an error.'),
            reasoning=result.get('reasoning', 'AI Agent: No reasoning provided.'),
            action=result.get('action', 'none'),
            action_data=result.get('action_data', {}),
            quick_actions=result.get('quick_actions', ['Schedule Tasks', 'Add Habit', 'View Calendar']),
            schedule_updates=result.get('schedule_updates', []),
            tagged_tasks=result.get('tagged_tasks'),
            deadline_analysis=result.get('deadline_analysis'),
            email_template=result.get('email_template')
        )
        
        logger.info(f"Chat request completed: success={response.success}, action={response.action}, "
                   f"schedule_updates={len(response.schedule_updates)}")
        
        return response
    
    except ValueError as e:
        logger.warning(f"Validation error in chat request: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f'Invalid request: {str(e)}'
        )
    
    except Exception as e:
        logger.error(f"Error processing chat request: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f'AI Agent chat error: {str(e)}'
        )

"""AI Agent API Server"""
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
import json
import logging
import os
from src.processor import process_schedule_request
from src.config import DEFAULT_TIMEZONE, OPENAI_API_KEY
from src.api.chat import handle_chat, ChatRequest, ChatResponse

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
	title='AI Agent Task Scheduler',
	description='Autonomous AI agent for task scheduling and habit management',
	version='1.0.0'
)

# Add CORS middleware
app.add_middleware(
	CORSMiddleware,
	allow_origins=["*"],  # In production, replace with specific origins
	allow_credentials=True,
	allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
	allow_headers=["*"],
	expose_headers=["*"],
)

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
	logger.info(f"{request.method} {request.url.path}")
	response = await call_next(request)
	logger.info(f"{request.method} {request.url.path} - {response.status_code}")
	return response

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
	logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
	return JSONResponse(
		status_code=500,
		content={"error": "Internal server error", "detail": str(exc)}
	)


class TaskInput(BaseModel):
	task_id: str
	description: str
	duration_minutes: int
	deadline_iso: Optional[str] = None
	importance: int = Field(default=50, ge=0, le=100)


class CalendarSlot(BaseModel):
	start_iso: str
	end_iso: str


class HabitInput(BaseModel):
	habit_id: str
	name: str
	duration_minutes: int
	end_goal: str
	importance_statement: str


class ScheduleRequest(BaseModel):
	tasks: List[TaskInput]
	calendar_free: List[CalendarSlot]
	habits: List[HabitInput] = []
	timezone: Optional[str] = DEFAULT_TIMEZONE


@app.post('/schedule', response_model=Dict[str, Any])
async def schedule_endpoint(request: ScheduleRequest):
	"""
	AI Agent Interface: Process schedule request and return optimized schedule
	"""
	try:
		# Convert Pydantic models to dicts
		input_data = {
			'tasks': [task.dict() for task in request.tasks],
			'calendar_free': [slot.dict() for slot in request.calendar_free],
			'habits': [habit.dict() for habit in (request.habits or [])],
			'timezone': request.timezone or DEFAULT_TIMEZONE
		}

		# Process with AI agent
		result = process_schedule_request(input_data)

		return result

	except Exception as e:
		raise HTTPException(
			status_code=500,
			detail=f'AI Agent error: {str(e)}'
		)


@app.post('/api/chat', response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
	"""
	AI Agent Chat Interface: Conversational interface for task scheduling and habit management
	Accepts natural language messages and routes to appropriate agent functions
	"""
	try:
		return await handle_chat(request)
	except Exception as e:
		raise HTTPException(
			status_code=500,
			detail=f'AI Agent chat error: {str(e)}'
		)


@app.get('/health')
async def health_check():
	"""
	Health check endpoint
	Returns backend status and OpenAI configuration status
	"""
	openai_configured = bool(OPENAI_API_KEY)
	
	return {
		'status': 'healthy',
		'agent': 'AI Task Scheduler Agent',
		'version': '1.0.0',
		'openai_configured': openai_configured,
		'services': {
			'openai': 'configured' if openai_configured else 'not_configured',
			'database': 'connected'  # Could add actual DB check if needed
		}
	}


if __name__ == '__main__':
	import uvicorn
	uvicorn.run(app, host='0.0.0.0', port=8000)


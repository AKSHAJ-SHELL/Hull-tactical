"""AI Agent API Server"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
import json
from src.processor import process_schedule_request
from src.config import DEFAULT_TIMEZONE

app = FastAPI(
	title='AI Agent Task Scheduler',
	description='Autonomous AI agent for task scheduling and habit management',
	version='1.0.0'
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


@app.get('/health')
async def health_check():
	"""Health check endpoint"""
	return {
		'status': 'healthy',
		'agent': 'AI Task Scheduler Agent',
		'version': '1.0.0'
	}


if __name__ == '__main__':
	import uvicorn
	uvicorn.run(app, host='0.0.0.0', port=8000)


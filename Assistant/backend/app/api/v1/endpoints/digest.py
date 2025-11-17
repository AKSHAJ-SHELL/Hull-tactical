from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
import logging

from app.core.database import get_db
from app.models.task import Task
from app.models.message import Message
from app.models.schedule import ScheduleEvent
from app.models.user import User
from pydantic import BaseModel

logger = logging.getLogger(__name__)

router = APIRouter()

class DigestResponse(BaseModel):
	summary: str
	urgent_tasks: List[dict]
	upcoming_meetings: List[dict]
	urgent_messages: List[dict]
	productivity_insights: dict
	recommendations: List[str]
	weather: Optional[dict] = None

@router.get("/morning", response_model=DigestResponse)
async def get_morning_digest(user_id: str = "1", db: Session = Depends(get_db)):
	"""Generate morning briefing digest"""
	try:
		# Get today's date range
		today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
		today_end = today_start + timedelta(days=1)
		
		# Get urgent tasks for today
		urgent_tasks = db.query(Task).filter(
			Task.user_id == user_id,
			Task.status != "completed",
			Task.priority.in_(['urgent', 'high']),
			Task.due_date >= today_start,
			Task.due_date <= today_end
		).order_by(Task.priority.desc(), Task.importance.desc()).limit(5).all()
		
		# Get today's meetings
		upcoming_meetings = db.query(ScheduleEvent).filter(
			ScheduleEvent.user_id == user_id,
			ScheduleEvent.start_time >= today_start,
			ScheduleEvent.start_time <= today_end
		).order_by(ScheduleEvent.start_time.asc()).all()
		
		# Get urgent unread messages
		urgent_messages = db.query(Message).filter(
			Message.user_id == user_id,
			Message.urgency_score >= 7,
			Message.is_read == False
		).order_by(Message.urgency_score.desc()).limit(5).all()
		
		# Calculate productivity insights
		yesterday_start = today_start - timedelta(days=1)
		yesterday_end = today_start
		
		tasks_completed_yesterday = db.query(Task).filter(
			Task.user_id == user_id,
			Task.status == "completed",
			Task.updated_at >= yesterday_start,
			Task.updated_at <= yesterday_end
		).count()
		
		# Generate AI summary
		summary = generate_morning_summary(urgent_tasks, upcoming_meetings, urgent_messages)
		
		# Generate recommendations
		recommendations = generate_morning_recommendations(urgent_tasks, upcoming_meetings)
		
		return DigestResponse(
			summary=summary,
			urgent_tasks=[{
				"id": task.id,
				"title": task.title,
				"priority": task.priority,
				"due_date": task.due_date.strftime("%I:%M %p") if task.due_date else None
			} for task in urgent_tasks],
			upcoming_meetings=[{
				"id": meeting.id,
				"title": meeting.title,
				"start_time": meeting.start_time.strftime("%I:%M %p"),
				"end_time": meeting.end_time.strftime("%I:%M %p"),
				"attendees": meeting.attendees
			} for meeting in upcoming_meetings],
			urgent_messages=[{
				"id": message.id,
				"subject": message.subject,
				"sender": message.sender,
				"urgency_score": message.urgency_score,
				"is_read": message.is_read
			} for message in urgent_messages],
			productivity_insights={
				"tasks_completed_today": 0,  # Will be updated throughout the day
				"response_time_avg": "2.3 hours",
				"focus_time_suggested": "9:00 AM - 11:00 AM",
				"energy_level": "high"
			},
			recommendations=recommendations,
			weather=get_weather_data()  # Optional weather integration
		)
		
	except Exception as e:
		logger.error(f"Error generating morning digest: {e}")
		raise HTTPException(status_code=500, detail="Error generating morning digest")

@router.get("/evening", response_model=DigestResponse)
async def get_evening_digest(user_id: str = "1", db: Session = Depends(get_db)):
	"""Generate evening summary digest"""
	try:
		# Get today's date range
		today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
		today_end = today_start + timedelta(days=1)
		
		# Get tomorrow's tasks
		tomorrow_start = today_end
		tomorrow_end = tomorrow_start + timedelta(days=1)
		
		tomorrow_tasks = db.query(Task).filter(
			Task.user_id == user_id,
			Task.status != "completed",
			Task.priority.in_(['urgent', 'high']),
			Task.due_date >= tomorrow_start,
			Task.due_date <= tomorrow_end
		).order_by(Task.priority.desc(), Task.importance.desc()).limit(5).all()
		
		# Get tomorrow's meetings
		tomorrow_meetings = db.query(ScheduleEvent).filter(
			ScheduleEvent.user_id == user_id,
			ScheduleEvent.start_time >= tomorrow_start,
			ScheduleEvent.start_time <= tomorrow_end
		).order_by(ScheduleEvent.start_time.asc()).all()
		
		# Get urgent unread messages
		urgent_messages = db.query(Message).filter(
			Message.user_id == user_id,
			Message.urgency_score >= 7,
			Message.is_read == False
		).order_by(Message.urgency_score.desc()).limit(5).all()
		
		# Calculate productivity insights
		tasks_completed_today = db.query(Task).filter(
			Task.user_id == user_id,
			Task.status == "completed",
			Task.updated_at >= today_start,
			Task.updated_at <= today_end
		).count()
		
		# Generate AI summary
		summary = generate_evening_summary(tasks_completed_today, tomorrow_tasks, tomorrow_meetings)
		
		# Generate recommendations
		recommendations = generate_evening_recommendations(tomorrow_tasks, tomorrow_meetings)
		
		return DigestResponse(
			summary=summary,
			urgent_tasks=[{
				"id": task.id,
				"title": task.title,
				"priority": task.priority,
				"due_date": task.due_date.strftime("%I:%M %p") if task.due_date else None
			} for task in tomorrow_tasks],
			upcoming_meetings=[{
				"id": meeting.id,
				"title": meeting.title,
				"start_time": meeting.start_time.strftime("%I:%M %p"),
				"end_time": meeting.end_time.strftime("%I:%M %p"),
				"attendees": meeting.attendees
			} for meeting in tomorrow_meetings],
			urgent_messages=[{
				"id": message.id,
				"subject": message.subject,
				"sender": message.sender,
				"urgency_score": message.urgency_score,
				"is_read": message.is_read
			} for message in urgent_messages],
			productivity_insights={
				"tasks_completed_today": tasks_completed_today,
				"response_time_avg": "1.8 hours",
				"focus_time_suggested": "10:00 AM - 12:00 PM",
				"energy_level": "medium"
			},
			recommendations=recommendations,
			weather=get_weather_data()
		)
		
	except Exception as e:
		logger.error(f"Error generating evening digest: {e}")
		raise HTTPException(status_code=500, detail="Error generating evening digest")

def generate_morning_summary(tasks, meetings, messages):
	"""Generate AI-powered morning summary"""
	task_count = len(tasks)
	meeting_count = len(meetings)
	urgent_message_count = len(messages)
	
	if task_count == 0 and meeting_count == 0:
		return "Good morning! You have a light day ahead with no urgent tasks or meetings scheduled. Perfect time for deep work and strategic planning."
	elif task_count <= 2 and meeting_count <= 2:
		return f"Good morning! You have a manageable day ahead with {task_count} priority tasks and {meeting_count} meetings. Your energy levels are optimal for focused work."
	else:
		return f"Good morning! You have a busy day ahead with {task_count} priority tasks and {meeting_count} meetings. Consider time-blocking and prioritizing the most critical items first."

def generate_evening_summary(completed_tasks, tomorrow_tasks, tomorrow_meetings):
	"""Generate AI-powered evening summary"""
	if completed_tasks >= 5:
		return f"Excellent work today! You completed {completed_tasks} tasks and made great progress. Tomorrow focuses on {len(tomorrow_tasks)} priority tasks and {len(tomorrow_meetings)} meetings."
	elif completed_tasks >= 3:
		return f"Good work today! You completed {completed_tasks} tasks. Tomorrow you have {len(tomorrow_tasks)} priority tasks and {len(tomorrow_meetings)} meetings to tackle."
	else:
		return f"Today was challenging with {completed_tasks} tasks completed. Tomorrow offers a fresh start with {len(tomorrow_tasks)} priority tasks and {len(tomorrow_meetings)} meetings."

def generate_morning_recommendations(tasks, meetings):
	"""Generate morning recommendations"""
	recommendations = []
	
	if tasks:
		high_priority_tasks = [t for t in tasks if t.priority in ['urgent', 'high']]
		if high_priority_tasks:
			recommendations.append(f"Start with '{high_priority_tasks[0].title}' while your focus is highest")
	
	if meetings:
		recommendations.append("Schedule deep work blocks before meetings to maximize productivity")
	
	recommendations.extend([
		"Take a 10-minute break every 90 minutes to maintain focus",
		"Review your calendar and prepare materials for upcoming meetings"
	])
	
	return recommendations[:3]

def generate_evening_recommendations(tomorrow_tasks, tomorrow_meetings):
	"""Generate evening recommendations"""
	recommendations = []
	
	if tomorrow_tasks:
		recommendations.append("Review tomorrow's priorities and prepare materials tonight")
	
	if tomorrow_meetings:
		recommendations.append("Send follow-up emails for today's meetings")
		recommendations.append("Prepare materials for tomorrow's meetings")
	
	recommendations.extend([
		"Set your phone to Do Not Disturb for better sleep",
		"Plan your morning routine for optimal energy"
	])
	
	return recommendations[:3]

def get_weather_data():
	"""Get weather data (placeholder for weather API integration)"""
	# This would integrate with a weather API like OpenWeatherMap
	return {
		"temperature": 72,
		"condition": "sunny",
		"location": "San Francisco"
	}

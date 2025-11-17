from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
import logging

from app.core.database import get_db
from app.models.task import Task
from app.models.message import Message
from app.models.schedule import ScheduleEvent
from pydantic import BaseModel

logger = logging.getLogger(__name__)

router = APIRouter()

class DeadlineItem(BaseModel):
	id: str
	title: str
	type: str
	deadline: str
	urgency: str
	description: Optional[str] = None
	sender: Optional[str] = None
	priority: Optional[str] = None
	status: Optional[str] = None

class DeadlineRadarResponse(BaseModel):
	items: List[DeadlineItem]
	total_count: int
	critical_count: int
	high_count: int
	medium_count: int

@router.get("/", response_model=DeadlineRadarResponse)
async def get_deadline_radar(user_id: str = "1", db: Session = Depends(get_db)):
	"""Get all items with approaching deadlines"""
	try:
		now = datetime.now()
		
		# Define time thresholds
		critical_threshold = now + timedelta(hours=24)  # Next 24 hours
		high_threshold = now + timedelta(days=3)         # Next 3 days
		medium_threshold = now + timedelta(days=7)       # Next 7 days
		
		deadline_items = []
		
		# Get tasks with approaching deadlines
		tasks = db.query(Task).filter(
			Task.user_id == user_id,
			Task.status != "completed",
			Task.due_date.isnot(None),
			Task.due_date <= medium_threshold
		).order_by(Task.due_date.asc()).all()
		
		for task in tasks:
			urgency = determine_urgency(task.due_date, now, critical_threshold, high_threshold)
			deadline_items.append(DeadlineItem(
				id=task.id,
				title=task.title,
				type="task",
				deadline=task.due_date.isoformat(),
				urgency=urgency,
				description=task.description,
				priority=task.priority,
				status=task.status
			))
		
		# Get messages with high urgency scores
		urgent_messages = db.query(Message).filter(
			Message.user_id == user_id,
			Message.urgency_score >= 7,
			Message.is_read == False
		).order_by(Message.urgency_score.desc()).limit(10).all()
		
		for message in urgent_messages:
			urgency = "critical" if message.urgency_score >= 9 else "high"
			deadline_items.append(DeadlineItem(
				id=message.id,
				title=message.subject,
				type="message",
				deadline=message.received_at.isoformat(),
				urgency=urgency,
				description=message.body[:100] + "..." if len(message.body) > 100 else message.body,
				sender=message.sender
			))
		
		# Get upcoming meetings
		upcoming_meetings = db.query(ScheduleEvent).filter(
			ScheduleEvent.user_id == user_id,
			ScheduleEvent.start_time >= now,
			ScheduleEvent.start_time <= medium_threshold
		).order_by(ScheduleEvent.start_time.asc()).all()
		
		for meeting in upcoming_meetings:
			urgency = determine_urgency(meeting.start_time, now, critical_threshold, high_threshold)
			deadline_items.append(DeadlineItem(
				id=meeting.id,
				title=meeting.title,
				type="meeting",
				deadline=meeting.start_time.isoformat(),
				urgency=urgency,
				description=meeting.description,
				sender="Meeting Organizer"
			))
		
		# Sort by urgency and deadline
		deadline_items.sort(key=lambda x: (
			{"critical": 0, "high": 1, "medium": 2, "low": 3}[x.urgency],
			x.deadline
		))
		
		# Count by urgency
		critical_count = len([item for item in deadline_items if item.urgency == "critical"])
		high_count = len([item for item in deadline_items if item.urgency == "high"])
		medium_count = len([item for item in deadline_items if item.urgency == "medium"])
		
		return DeadlineRadarResponse(
			items=deadline_items,
			total_count=len(deadline_items),
			critical_count=critical_count,
			high_count=high_count,
			medium_count=medium_count
		)
		
	except Exception as e:
		logger.error(f"Error getting deadline radar: {e}")
		raise HTTPException(status_code=500, detail="Error getting deadline radar")

@router.get("/overdue")
async def get_overdue_items(user_id: str = "1", db: Session = Depends(get_db)):
	"""Get all overdue items"""
	try:
		now = datetime.now()
		
		overdue_items = []
		
		# Get overdue tasks
		overdue_tasks = db.query(Task).filter(
			Task.user_id == user_id,
			Task.status != "completed",
			Task.due_date.isnot(None),
			Task.due_date < now
		).order_by(Task.due_date.asc()).all()
		
		for task in overdue_tasks:
			overdue_items.append({
				"id": task.id,
				"title": task.title,
				"type": "task",
				"deadline": task.due_date.isoformat(),
				"overdue_by": str(now - task.due_date),
				"priority": task.priority,
				"status": task.status
			})
		
		# Get overdue messages (unread for more than 24 hours with high urgency)
		yesterday = now - timedelta(days=1)
		overdue_messages = db.query(Message).filter(
			Message.user_id == user_id,
			Message.urgency_score >= 7,
			Message.is_read == False,
			Message.received_at < yesterday
		).order_by(Message.urgency_score.desc()).all()
		
		for message in overdue_messages:
			overdue_items.append({
				"id": message.id,
				"title": message.subject,
				"type": "message",
				"deadline": message.received_at.isoformat(),
				"overdue_by": str(now - message.received_at),
				"sender": message.sender,
				"urgency_score": message.urgency_score
			})
		
		return {
			"overdue_items": overdue_items,
			"count": len(overdue_items),
			"tasks_count": len(overdue_tasks),
			"messages_count": len(overdue_messages)
		}
		
	except Exception as e:
		logger.error(f"Error getting overdue items: {e}")
		raise HTTPException(status_code=500, detail="Error getting overdue items")

@router.get("/upcoming")
async def get_upcoming_deadlines(user_id: str = "1", days: int = 7, db: Session = Depends(get_db)):
	"""Get upcoming deadlines within specified days"""
	try:
		now = datetime.now()
		future_date = now + timedelta(days=days)
		
		upcoming_items = []
		
		# Get upcoming tasks
		upcoming_tasks = db.query(Task).filter(
			Task.user_id == user_id,
			Task.status != "completed",
			Task.due_date.isnot(None),
			Task.due_date >= now,
			Task.due_date <= future_date
		).order_by(Task.due_date.asc()).all()
		
		for task in upcoming_tasks:
			days_until = (task.due_date - now).days
			upcoming_items.append({
				"id": task.id,
				"title": task.title,
				"type": "task",
				"deadline": task.due_date.isoformat(),
				"days_until": days_until,
				"priority": task.priority,
				"status": task.status
			})
		
		# Get upcoming meetings
		upcoming_meetings = db.query(ScheduleEvent).filter(
			ScheduleEvent.user_id == user_id,
			ScheduleEvent.start_time >= now,
			ScheduleEvent.start_time <= future_date
		).order_by(ScheduleEvent.start_time.asc()).all()
		
		for meeting in upcoming_meetings:
			days_until = (meeting.start_time - now).days
			upcoming_items.append({
				"id": meeting.id,
				"title": meeting.title,
				"type": "meeting",
				"deadline": meeting.start_time.isoformat(),
				"days_until": days_until,
				"attendees": meeting.attendees
			})
		
		# Sort by deadline
		upcoming_items.sort(key=lambda x: x["deadline"])
		
		return {
			"upcoming_items": upcoming_items,
			"count": len(upcoming_items),
			"tasks_count": len(upcoming_tasks),
			"meetings_count": len(upcoming_meetings),
			"days_ahead": days
		}
		
	except Exception as e:
		logger.error(f"Error getting upcoming deadlines: {e}")
		raise HTTPException(status_code=500, detail="Error getting upcoming deadlines")

def determine_urgency(deadline: datetime, now: datetime, critical_threshold: datetime, high_threshold: datetime) -> str:
	"""Determine urgency level based on deadline"""
	if deadline <= critical_threshold:
		return "critical"
	elif deadline <= high_threshold:
		return "high"
	else:
		return "medium"

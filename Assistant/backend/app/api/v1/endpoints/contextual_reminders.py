from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class ReminderConditions(BaseModel):
	time_range: Optional[Dict[str, str]] = None
	days_of_week: Optional[List[int]] = None
	frequency: Optional[str] = None

class ContextualReminder(BaseModel):
	id: str
	title: str
	description: str
	trigger_type: str  # app, website, time, location
	trigger_value: str
	reminder_message: str
	is_active: bool
	created_at: str
	last_triggered: Optional[str] = None
	trigger_count: int
	priority: str  # low, medium, high
	category: str
	conditions: Optional[ReminderConditions] = None

class CreateReminderRequest(BaseModel):
	title: str
	description: str
	trigger_type: str
	trigger_value: str
	reminder_message: str
	priority: str = "medium"
	category: str = "work"
	is_active: bool = True
	conditions: Optional[ReminderConditions] = None

class AppActivity(BaseModel):
	app_name: str
	window_title: str
	url: Optional[str] = None
	timestamp: str
	duration: int

@router.get("/", response_model=List[ContextualReminder])
async def get_contextual_reminders():
	"""Get all contextual reminders"""
	try:
		# In a real implementation, this would fetch from database
		reminders = [
			ContextualReminder(
				id="reminder_1",
				title="Review Slack Messages",
				description="Check and respond to important Slack messages",
				trigger_type="app",
				trigger_value="Slack",
				reminder_message="You have unread messages in Slack. Take a moment to review them.",
				is_active=True,
				created_at="2024-12-10T09:00:00Z",
				last_triggered="2024-12-14T14:30:00Z",
				trigger_count=12,
				priority="medium",
				category="communication",
				conditions=ReminderConditions(
					time_range={"start": "09:00", "end": "17:00"},
					days_of_week=[1, 2, 3, 4, 5],
					frequency="daily"
				)
			),
			ContextualReminder(
				id="reminder_2",
				title="Update Project Status",
				description="Update project status when opening Jira",
				trigger_type="website",
				trigger_value="jira.company.com",
				reminder_message="Remember to update your project status in Jira.",
				is_active=True,
				created_at="2024-12-08T10:00:00Z",
				last_triggered="2024-12-13T11:15:00Z",
				trigger_count=8,
				priority="high",
				category="work",
				conditions=ReminderConditions(
					time_range={"start": "08:00", "end": "18:00"},
					days_of_week=[1, 2, 3, 4, 5],
					frequency="daily"
				)
			),
			ContextualReminder(
				id="reminder_3",
				title="Take a Break",
				description="Remind to take breaks during long coding sessions",
				trigger_type="app",
				trigger_value="Visual Studio Code",
				reminder_message="You've been coding for a while. Consider taking a 5-minute break.",
				is_active=True,
				created_at="2024-12-05T14:00:00Z",
				last_triggered="2024-12-14T16:45:00Z",
				trigger_count=25,
				priority="low",
				category="health",
				conditions=ReminderConditions(
					time_range={"start": "09:00", "end": "18:00"},
					days_of_week=[1, 2, 3, 4, 5],
					frequency="daily"
				)
			)
		]
		
		return reminders
		
	except Exception as e:
		logger.error(f"Error fetching contextual reminders: {e}")
		raise HTTPException(status_code=500, detail="Error fetching contextual reminders")

@router.post("/", response_model=ContextualReminder)
async def create_contextual_reminder(request: CreateReminderRequest):
	"""Create a new contextual reminder"""
	try:
		reminder_id = f"reminder_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
		
		reminder = ContextualReminder(
			id=reminder_id,
			title=request.title,
			description=request.description,
			trigger_type=request.trigger_type,
			trigger_value=request.trigger_value,
			reminder_message=request.reminder_message,
			is_active=request.is_active,
			created_at=datetime.now().isoformat(),
			trigger_count=0,
			priority=request.priority,
			category=request.category,
			conditions=request.conditions
		)
		
		logger.info(f"Created contextual reminder: {reminder_id}")
		return reminder
		
	except Exception as e:
		logger.error(f"Error creating contextual reminder: {e}")
		raise HTTPException(status_code=500, detail="Error creating contextual reminder")

@router.patch("/{reminder_id}", response_model=ContextualReminder)
async def update_contextual_reminder(reminder_id: str, updates: Dict[str, Any]):
	"""Update a contextual reminder"""
	try:
		# In a real implementation, this would update the database
		# For now, return a mock updated reminder
		updated_reminder = ContextualReminder(
			id=reminder_id,
			title=updates.get("title", "Updated Reminder"),
			description=updates.get("description", "Updated description"),
			trigger_type=updates.get("trigger_type", "app"),
			trigger_value=updates.get("trigger_value", "example"),
			reminder_message=updates.get("reminder_message", "Updated message"),
			is_active=updates.get("is_active", True),
			created_at="2024-12-10T09:00:00Z",
			last_triggered="2024-12-14T14:30:00Z",
			trigger_count=12,
			priority=updates.get("priority", "medium"),
			category=updates.get("category", "work"),
			conditions=updates.get("conditions")
		)
		
		logger.info(f"Updated contextual reminder: {reminder_id}")
		return updated_reminder
		
	except Exception as e:
		logger.error(f"Error updating contextual reminder: {e}")
		raise HTTPException(status_code=500, detail="Error updating contextual reminder")

@router.delete("/{reminder_id}")
async def delete_contextual_reminder(reminder_id: str):
	"""Delete a contextual reminder"""
	try:
		# In a real implementation, this would delete from database
		logger.info(f"Deleted contextual reminder: {reminder_id}")
		return {"message": "Reminder deleted successfully"}
		
	except Exception as e:
		logger.error(f"Error deleting contextual reminder: {e}")
		raise HTTPException(status_code=500, detail="Error deleting contextual reminder")

@router.get("/activity", response_model=List[AppActivity])
async def get_recent_activity():
	"""Get recent app and website activity"""
	try:
		# In a real implementation, this would:
		# 1. Query activity logs from the database
		# 2. Include app usage, website visits, and time spent
		# 3. Filter by user and time range
		
		activities = [
			AppActivity(
				app_name="Slack",
				window_title="AI Secretary Team - Slack",
				timestamp="2024-12-14T16:30:00Z",
				duration=1200
			),
			AppActivity(
				app_name="Visual Studio Code",
				window_title="Dashboard.tsx - AI Secretary",
				timestamp="2024-12-14T16:15:00Z",
				duration=900
			),
			AppActivity(
				app_name="Chrome",
				window_title="Gmail - Inbox",
				url="https://gmail.com",
				timestamp="2024-12-14T16:00:00Z",
				duration=600
			),
			AppActivity(
				app_name="Jira",
				window_title="Project Dashboard - Jira",
				url="https://jira.company.com",
				timestamp="2024-12-14T15:45:00Z",
				duration=1800
			),
			AppActivity(
				app_name="Figma",
				window_title="AI Secretary Design System",
				timestamp="2024-12-14T15:30:00Z",
				duration=2400
			)
		]
		
		return activities
		
	except Exception as e:
		logger.error(f"Error fetching recent activity: {e}")
		raise HTTPException(status_code=500, detail="Error fetching recent activity")

@router.post("/trigger")
async def trigger_reminder(reminder_id: str, context: Dict[str, Any]):
	"""Trigger a contextual reminder based on detected activity"""
	try:
		# In a real implementation, this would:
		# 1. Check if the reminder should be triggered based on conditions
		# 2. Send notification to the user
		# 3. Log the trigger event
		# 4. Update trigger count and last triggered time
		
		trigger_data = {
			"reminder_id": reminder_id,
			"context": context,
			"triggered_at": datetime.now().isoformat(),
			"notification_sent": True,
			"user_response": None
		}
		
		logger.info(f"Triggered contextual reminder: {reminder_id}")
		return trigger_data
		
	except Exception as e:
		logger.error(f"Error triggering reminder: {e}")
		raise HTTPException(status_code=500, detail="Error triggering reminder")

@router.post("/activity")
async def log_activity(activity: AppActivity):
	"""Log app or website activity"""
	try:
		# In a real implementation, this would:
		# 1. Store activity in the database
		# 2. Check for matching contextual reminders
		# 3. Trigger reminders if conditions are met
		
		activity_id = f"activity_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
		
		logger.info(f"Logged activity: {activity.app_name} - {activity.window_title}")
		
		return {
			"activity_id": activity_id,
			"logged_at": datetime.now().isoformat(),
			"reminders_checked": True
		}
		
	except Exception as e:
		logger.error(f"Error logging activity: {e}")
		raise HTTPException(status_code=500, detail="Error logging activity")

@router.get("/analytics")
async def get_reminder_analytics():
	"""Get analytics about contextual reminders"""
	try:
		# In a real implementation, this would calculate:
		# - Most triggered reminders
		# - Effectiveness by trigger type
		# - User response rates
		# - Activity patterns
		
		analytics = {
			"total_reminders": 15,
			"active_reminders": 12,
			"total_triggers": 156,
			"most_triggered": [
				{"title": "Take a Break", "count": 25},
				{"title": "Review Slack Messages", "count": 12},
				{"title": "Update Project Status", "count": 8}
			],
			"effectiveness_by_type": {
				"app": 0.78,
				"website": 0.65,
				"time": 0.82,
				"location": 0.45
			},
			"activity_patterns": {
				"most_active_apps": ["Visual Studio Code", "Slack", "Chrome"],
				"peak_hours": ["09:00-11:00", "14:00-16:00"],
				"average_session_duration": 1800
			}
		}
		
		return analytics
		
	except Exception as e:
		logger.error(f"Error fetching reminder analytics: {e}")
		raise HTTPException(status_code=500, detail="Error fetching reminder analytics")

@router.post("/permissions/request")
async def request_activity_permissions():
	"""Request permissions to monitor app and website activity"""
	try:
		# In a real implementation, this would:
		# 1. Request system-level permissions
		# 2. Handle permission responses
		# 3. Set up activity monitoring
		
		return {
			"permissions_requested": [
				"app_usage_monitoring",
				"website_visit_tracking",
				"notification_permissions"
			],
			"status": "pending_user_approval",
			"instructions": "Please grant the requested permissions in your system settings"
		}
		
	except Exception as e:
		logger.error(f"Error requesting permissions: {e}")
		raise HTTPException(status_code=500, detail="Error requesting permissions")

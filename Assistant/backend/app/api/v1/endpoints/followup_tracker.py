from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class SuggestedNudge(BaseModel):
	template: str
	tone: str  # friendly, professional, urgent
	timing: str
	personalized_content: str

class RelatedMeeting(BaseModel):
	id: str
	title: str
	date: str
	attendees: List[str]

class FollowUpItem(BaseModel):
	id: str
	message_id: str
	sender: str
	sender_email: str
	subject: str
	original_message: str
	sent_date: str
	days_since_sent: int
	urgency_score: int
	priority: str  # low, medium, high, urgent
	context: str
	suggested_nudge: SuggestedNudge
	last_follow_up: Optional[str] = None
	follow_up_count: int
	status: str  # pending, sent, replied, ignored
	related_meetings: Optional[List[RelatedMeeting]] = []

class SendFollowUpRequest(BaseModel):
	followup_id: str
	message: str
	tone: str

class ScheduleReminderRequest(BaseModel):
	followup_id: str
	remind_in_days: int

@router.get("/items", response_model=List[FollowUpItem])
async def get_followup_items():
	"""Get all follow-up items that need attention"""
	try:
		# In a real implementation, this would:
		# 1. Query messages that haven't been replied to
		# 2. Calculate urgency based on sender importance, message content, and time elapsed
		# 3. Generate AI-powered follow-up suggestions
		# 4. Check for related meetings or context
		
		items = [
			FollowUpItem(
				id="followup_1",
				message_id="msg_1",
				sender="Alice Johnson",
				sender_email="alice@techcorp.com",
				subject="Q4 Budget Approval Needed",
				original_message="Hi, I need your approval on the Q4 budget allocation for the engineering team. The proposal includes hiring 3 new developers and upgrading our infrastructure. Please review and let me know your thoughts by Friday.",
				sent_date="2024-12-10T10:00:00Z",
				days_since_sent=4,
				urgency_score=8,
				priority="high",
				context="Budget approval needed for Q4 planning",
				suggested_nudge=SuggestedNudge(
					template="friendly_reminder",
					tone="professional",
					timing="morning",
					personalized_content="Hi Alice, I wanted to follow up on the Q4 budget proposal you sent last week. I know you're busy with year-end planning, but I'd appreciate your review when you have a moment. The engineering team is eager to move forward with the hiring process."
				),
				follow_up_count=0,
				status="pending",
				related_meetings=[
					RelatedMeeting(
						id="meeting_1",
						title="Q4 Planning Review",
						date="2024-12-15",
						attendees=["Alice Johnson", "Bob Smith"]
					)
				]
			),
			FollowUpItem(
				id="followup_2",
				message_id="msg_2",
				sender="David Wilson",
				sender_email="david@clientcorp.com",
				subject="Project Alpha Status Update",
				original_message="Could you please provide an update on Project Alpha? Our stakeholders are asking about the timeline and we need to communicate the current status.",
				sent_date="2024-12-08T14:30:00Z",
				days_since_sent=6,
				urgency_score=7,
				priority="high",
				context="Client requesting project status update",
				suggested_nudge=SuggestedNudge(
					template="urgent_follow_up",
					tone="urgent",
					timing="immediate",
					personalized_content="Hi David, I apologize for the delay in responding to your Project Alpha status request. I'm preparing a comprehensive update that I'll send to you within the next 2 hours. Thank you for your patience."
				),
				follow_up_count=1,
				status="pending",
				related_meetings=[]
			),
			FollowUpItem(
				id="followup_3",
				message_id="msg_3",
				sender="Sarah Chen",
				sender_email="sarah@partner.com",
				subject="Partnership Proposal Review",
				original_message="I sent over the partnership proposal last week. Would love to discuss the terms and next steps when you have a chance to review it.",
				sent_date="2024-12-05T09:15:00Z",
				days_since_sent=9,
				urgency_score=5,
				priority="medium",
				context="Partnership opportunity discussion",
				suggested_nudge=SuggestedNudge(
					template="polite_follow_up",
					tone="friendly",
					timing="afternoon",
					personalized_content="Hi Sarah, I hope you're doing well! I wanted to follow up on the partnership proposal you shared. I've been reviewing the terms and would love to schedule a call to discuss the details. Are you available for a 30-minute call this week?"
				),
				follow_up_count=0,
				status="pending",
				related_meetings=[]
			)
		]
		
		return items
		
	except Exception as e:
		logger.error(f"Error fetching follow-up items: {e}")
		raise HTTPException(status_code=500, detail="Error fetching follow-up items")

@router.post("/send")
async def send_follow_up(request: SendFollowUpRequest):
	"""Send a follow-up message"""
	try:
		# In a real implementation, this would:
		# 1. Send the email through the appropriate service (Gmail, Outlook, etc.)
		# 2. Update the follow-up status in the database
		# 3. Log the interaction for tracking
		# 4. Schedule a reminder if no response is received
		
		followup_id = request.followup_id
		message = request.message
		tone = request.tone
		
		# Mock email sending
		email_sent = {
			"followup_id": followup_id,
			"message": message,
			"tone": tone,
			"sent_at": datetime.now().isoformat(),
			"status": "sent",
			"message_id": f"followup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
		}
		
		logger.info(f"Follow-up sent: {followup_id}")
		return email_sent
		
	except Exception as e:
		logger.error(f"Error sending follow-up: {e}")
		raise HTTPException(status_code=500, detail="Error sending follow-up")

@router.patch("/{followup_id}/replied")
async def mark_as_replied(followup_id: str):
	"""Mark a follow-up as replied to"""
	try:
		# In a real implementation, this would update the database
		
		return {
			"followup_id": followup_id,
			"status": "replied",
			"updated_at": datetime.now().isoformat()
		}
		
	except Exception as e:
		logger.error(f"Error marking follow-up as replied: {e}")
		raise HTTPException(status_code=500, detail="Error updating follow-up status")

@router.post("/schedule-reminder")
async def schedule_reminder(request: ScheduleReminderRequest):
	"""Schedule a reminder for a follow-up"""
	try:
		# In a real implementation, this would:
		# 1. Create a calendar event or task
		# 2. Set up email/SMS notifications
		# 3. Integrate with task management systems
		
		reminder_date = datetime.now() + timedelta(days=request.remind_in_days)
		
		reminder = {
			"followup_id": request.followup_id,
			"remind_in_days": request.remind_in_days,
			"reminder_date": reminder_date.isoformat(),
			"status": "scheduled",
			"created_at": datetime.now().isoformat()
		}
		
		logger.info(f"Reminder scheduled for follow-up {request.followup_id}")
		return reminder
		
	except Exception as e:
		logger.error(f"Error scheduling reminder: {e}")
		raise HTTPException(status_code=500, detail="Error scheduling reminder")

@router.get("/analytics")
async def get_followup_analytics():
	"""Get analytics about follow-up performance"""
	try:
		# In a real implementation, this would calculate:
		# - Response rates by sender type
		# - Average time to response
		# - Follow-up effectiveness
		# - Urgency accuracy
		
		analytics = {
			"total_followups": 45,
			"response_rate": 0.78,
			"average_response_time_hours": 24.5,
			"urgent_followups": 12,
			"overdue_followups": 8,
			"top_senders": [
				{"sender": "Alice Johnson", "count": 5},
				{"sender": "David Wilson", "count": 4},
				{"sender": "Sarah Chen", "count": 3}
			],
			"effectiveness_by_tone": {
				"professional": 0.82,
				"friendly": 0.75,
				"urgent": 0.90
			}
		}
		
		return analytics
		
	except Exception as e:
		logger.error(f"Error fetching follow-up analytics: {e}")
		raise HTTPException(status_code=500, detail="Error fetching follow-up analytics")

@router.post("/analyze-urgency")
async def analyze_message_urgency(message_content: str, sender_info: Dict[str, Any]):
	"""Analyze the urgency of a message to determine follow-up priority"""
	try:
		# In a real implementation, this would use AI/ML to:
		# 1. Analyze message content for urgency indicators
		# 2. Consider sender importance and relationship
		# 3. Factor in business context and deadlines
		# 4. Return urgency score and suggested follow-up timing
		
		urgency_score = 5  # Default
		
		# Simple keyword-based analysis
		urgency_keywords = {
			'urgent': 9, 'asap': 9, 'immediately': 9, 'critical': 8,
			'deadline': 7, 'important': 6, 'soon': 5, 'when possible': 3
		}
		
		message_lower = message_content.lower()
		for keyword, score in urgency_keywords.items():
			if keyword in message_lower:
				urgency_score = max(urgency_score, score)
		
		# Adjust based on sender importance
		if sender_info.get('is_client'):
			urgency_score += 1
		if sender_info.get('is_manager'):
			urgency_score += 1
		
		# Determine priority level
		if urgency_score >= 8:
			priority = "urgent"
		elif urgency_score >= 6:
			priority = "high"
		elif urgency_score >= 4:
			priority = "medium"
		else:
			priority = "low"
		
		# Suggest follow-up timing
		if urgency_score >= 8:
			follow_up_timing = "immediate"
		elif urgency_score >= 6:
			follow_up_timing = "within_24_hours"
		elif urgency_score >= 4:
			follow_up_timing = "within_3_days"
		else:
			follow_up_timing = "within_week"
		
		return {
			"urgency_score": urgency_score,
			"priority": priority,
			"follow_up_timing": follow_up_timing,
			"analysis": f"Message analyzed with urgency score {urgency_score}/10"
		}
		
	except Exception as e:
		logger.error(f"Error analyzing message urgency: {e}")
		raise HTTPException(status_code=500, detail="Error analyzing message urgency")

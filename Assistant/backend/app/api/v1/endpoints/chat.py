from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
from fastapi.responses import HTMLResponse
from typing import List, Dict, Any
import json
import asyncio
from datetime import datetime
import logging

from app.core.database import get_db
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.message import Message
from app.models.task import Task
from app.models.schedule import ScheduleEvent

logger = logging.getLogger(__name__)

router = APIRouter()

# WebSocket connection manager
class ConnectionManager:
	def __init__(self):
		self.active_connections: List[WebSocket] = []
		self.user_connections: Dict[str, WebSocket] = {}

	async def connect(self, websocket: WebSocket, user_id: str = None):
		await websocket.accept()
		self.active_connections.append(websocket)
		if user_id:
			self.user_connections[user_id] = websocket

	def disconnect(self, websocket: WebSocket, user_id: str = None):
		if websocket in self.active_connections:
			self.active_connections.remove(websocket)
		if user_id and user_id in self.user_connections:
			del self.user_connections[user_id]

	async def send_personal_message(self, message: str, websocket: WebSocket):
		await websocket.send_text(message)

	async def broadcast(self, message: str):
		for connection in self.active_connections:
			try:
				await connection.send_text(message)
			except:
				# Remove broken connections
				self.active_connections.remove(connection)

manager = ConnectionManager()

# AI Secretary conversation handler
class AISecretary:
	def __init__(self, db: Session):
		self.db = db
		self.context = {
			'user_preferences': {},
			'recent_tasks': [],
			'upcoming_meetings': [],
			'urgent_messages': []
		}

	async def process_message(self, user_message: str, user_id: str = None) -> Dict[str, Any]:
		"""Process user message and generate AI response"""
		
		# Load user context
		await self._load_user_context(user_id)
		
		# Parse user intent
		intent = await self._parse_intent(user_message)
		
		# Generate response based on intent
		response = await self._generate_response(intent, user_message)
		
		# Execute any actions if needed
		actions = await self._execute_actions(intent, user_message)
		
		return {
			'message': response,
			'intent': intent,
			'actions': actions,
			'timestamp': datetime.now().isoformat(),
			'suggestions': await self._get_suggestions(intent)
		}

	async def _load_user_context(self, user_id: str = None):
		"""Load user-specific context for better responses"""
		if not user_id:
			return
			
		try:
			# Get recent tasks
			recent_tasks = self.db.query(Task).filter(
				Task.user_id == user_id
			).order_by(Task.created_at.desc()).limit(5).all()
			
			# Get upcoming meetings
			upcoming_meetings = self.db.query(ScheduleEvent).filter(
				ScheduleEvent.user_id == user_id,
				ScheduleEvent.start_time >= datetime.now()
			).order_by(ScheduleEvent.start_time.asc()).limit(3).all()
			
			# Get urgent messages
			urgent_messages = self.db.query(Message).filter(
				Message.user_id == user_id,
				Message.urgency_score >= 7,
				Message.is_read == False
			).order_by(Message.urgency_score.desc()).limit(3).all()
			
			self.context.update({
				'recent_tasks': [task.title for task in recent_tasks],
				'upcoming_meetings': [meeting.title for meeting in upcoming_meetings],
				'urgent_messages': [msg.subject for msg in urgent_messages]
			})
		except Exception as e:
			logger.error(f"Error loading user context: {e}")

	async def _parse_intent(self, message: str) -> str:
		"""Parse user intent from message"""
		message_lower = message.lower()
		
		# Intent classification
		if any(word in message_lower for word in ['schedule', 'meeting', 'calendar', 'appointment']):
			return 'schedule'
		elif any(word in message_lower for word in ['task', 'todo', 'remind', 'deadline']):
			return 'task'
		elif any(word in message_lower for word in ['message', 'email', 'reply', 'inbox']):
			return 'message'
		elif any(word in message_lower for word in ['priority', 'urgent', 'important']):
			return 'priority'
		elif any(word in message_lower for word in ['summary', 'digest', 'overview']):
			return 'summary'
		elif any(word in message_lower for word in ['help', 'what can you do', 'features']):
			return 'help'
		else:
			return 'general'

	async def _generate_response(self, intent: str, message: str) -> str:
		"""Generate AI response based on intent"""
		
		if intent == 'schedule':
			return await self._handle_schedule_request(message)
		elif intent == 'task':
			return await self._handle_task_request(message)
		elif intent == 'message':
			return await self._handle_message_request(message)
		elif intent == 'priority':
			return await self._handle_priority_request(message)
		elif intent == 'summary':
			return await self._handle_summary_request(message)
		elif intent == 'help':
			return self._get_help_response()
		else:
			return await self._handle_general_request(message)

	async def _handle_schedule_request(self, message: str) -> str:
		"""Handle schedule-related requests"""
		if 'upcoming' in message.lower():
			meetings = self.context.get('upcoming_meetings', [])
			if meetings:
				return f"You have {len(meetings)} upcoming meetings: {', '.join(meetings[:3])}"
			else:
				return "You have no upcoming meetings scheduled."
		elif 'schedule' in message.lower() and 'meeting' in message.lower():
			return "I can help you schedule meetings! What's the meeting about and when would you like to schedule it?"
		else:
			return "I can help you with your schedule. What would you like to know about your upcoming meetings or calendar?"

	async def _handle_task_request(self, message: str) -> str:
		"""Handle task-related requests"""
		if 'add' in message.lower() or 'create' in message.lower():
			return "I can help you create a new task! What's the task and when is it due?"
		elif 'priority' in message.lower():
			return "I can help prioritize your tasks based on deadlines and importance. Would you like me to reorganize your task list?"
		else:
			tasks = self.context.get('recent_tasks', [])
			if tasks:
				return f"You have {len(tasks)} recent tasks: {', '.join(tasks[:3])}"
			else:
				return "You have no recent tasks. Would you like to create a new one?"

	async def _handle_message_request(self, message: str) -> str:
		"""Handle message-related requests"""
		urgent_messages = self.context.get('urgent_messages', [])
		if urgent_messages:
			return f"You have {len(urgent_messages)} urgent messages: {', '.join(urgent_messages[:2])}"
		else:
			return "Your inbox looks good! No urgent messages requiring immediate attention."

	async def _handle_priority_request(self, message: str) -> str:
		"""Handle priority-related requests"""
		return "I can help you prioritize tasks and messages based on urgency scores and deadlines. What would you like me to prioritize?"

	async def _handle_summary_request(self, message: str) -> str:
		"""Handle summary requests"""
		return "I can provide you with a daily digest of your tasks, messages, and schedule. Would you like a morning briefing or evening summary?"

	async def _handle_general_request(self, message: str) -> str:
		"""Handle general requests"""
		return "I'm your AI Secretary! I can help you manage your schedule, tasks, and messages. What would you like assistance with today?"

	def _get_help_response(self) -> str:
		"""Provide help information"""
		return """I'm your AI Secretary! Here's what I can help you with:

📅 **Schedule Management**: Schedule meetings, check availability, optimize your calendar
📋 **Task Management**: Create tasks, set priorities, track deadlines
📧 **Message Handling**: Manage emails, generate replies, flag urgent messages
🎯 **Priority Management**: Help prioritize tasks and messages
📊 **Daily Summaries**: Provide morning briefings and evening summaries
🤖 **Smart Suggestions**: Propose actions and optimizations

Just tell me what you need help with in natural language!"""

	async def _execute_actions(self, intent: str, message: str) -> List[Dict[str, Any]]:
		"""Execute actions based on user intent"""
		actions = []
		
		if intent == 'task' and ('add' in message.lower() or 'create' in message.lower()):
			actions.append({
				'type': 'create_task',
				'description': 'Create new task',
				'data': {'message': message}
			})
		elif intent == 'schedule' and 'meeting' in message.lower():
			actions.append({
				'type': 'schedule_meeting',
				'description': 'Schedule meeting',
				'data': {'message': message}
			})
		
		return actions

	async def _get_suggestions(self, intent: str) -> List[str]:
		"""Get contextual suggestions based on intent"""
		suggestions = {
			'schedule': [
				"Schedule a meeting",
				"Check my availability",
				"Optimize my calendar"
			],
			'task': [
				"Create a new task",
				"Show my task list",
				"Set task priorities"
			],
			'message': [
				"Check urgent messages",
				"Generate a reply",
				"Flag important emails"
			],
			'general': [
				"Show my daily summary",
				"Check my schedule",
				"Review my tasks"
			]
		}
		
		return suggestions.get(intent, suggestions['general'])

@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
	"""WebSocket endpoint for real-time chat"""
	await manager.connect(websocket, user_id)
	
	try:
		while True:
			# Receive message from client
			data = await websocket.receive_text()
			message_data = json.loads(data)
			
			# Process message with AI Secretary
			db = next(get_db())
			secretary = AISecretary(db)
			response = await secretary.process_message(message_data['message'], user_id)
			
			# Send response back to client
			await manager.send_personal_message(json.dumps(response), websocket)
			
	except WebSocketDisconnect:
		manager.disconnect(websocket, user_id)
	except Exception as e:
		logger.error(f"WebSocket error: {e}")
		manager.disconnect(websocket, user_id)

@router.post("/message")
async def send_message(message_data: Dict[str, str], db: Session = Depends(get_db)):
	"""Send a message to AI Secretary (HTTP fallback)"""
	try:
		secretary = AISecretary(db)
		response = await secretary.process_message(message_data['message'], message_data.get('user_id'))
		return response
	except Exception as e:
		logger.error(f"Error processing message: {e}")
		raise HTTPException(status_code=500, detail="Error processing message")

@router.get("/suggestions")
async def get_suggestions(user_id: str = None, db: Session = Depends(get_db)):
	"""Get contextual suggestions for the user"""
	try:
		secretary = AISecretary(db)
		await secretary._load_user_context(user_id)
		
		# Generate suggestions based on current context
		suggestions = []
		
		if secretary.context.get('urgent_messages'):
			suggestions.append("Review urgent messages")
		if secretary.context.get('upcoming_meetings'):
			suggestions.append("Prepare for upcoming meetings")
		if secretary.context.get('recent_tasks'):
			suggestions.append("Review recent tasks")
		
		# Default suggestions
		if not suggestions:
			suggestions = [
				"Check my daily summary",
				"Review my schedule",
				"Create a new task"
			]
		
		return {"suggestions": suggestions}
	except Exception as e:
		logger.error(f"Error getting suggestions: {e}")
		raise HTTPException(status_code=500, detail="Error getting suggestions")

@router.get("/context")
async def get_user_context(user_id: str = None, db: Session = Depends(get_db)):
	"""Get current user context"""
	try:
		secretary = AISecretary(db)
		await secretary._load_user_context(user_id)
		return {"context": secretary.context}
	except Exception as e:
		logger.error(f"Error getting context: {e}")
		raise HTTPException(status_code=500, detail="Error getting context")

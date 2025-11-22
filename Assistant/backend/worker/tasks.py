try:
	from .app import celery_app
except ImportError:
	# Handle case when running directly
	import sys
	import os
	sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
	from worker.app import celery_app

@celery_app.task
def example_task():
	"""Example Celery task"""
	return "Task completed successfully"

# Add your actual background tasks here
# Examples for AI Secretary:

@celery_app.task
def process_message_task(message_id: str):
	"""Process incoming message in background"""
	# Add your message processing logic here
	return f"Message {message_id} processed"

@celery_app.task
def schedule_reminder_task(reminder_id: str):
	"""Schedule reminder notification"""
	# Add your reminder scheduling logic here
	return f"Reminder {reminder_id} scheduled"

@celery_app.task
def generate_ai_response_task(conversation_id: str):
	"""Generate AI response for conversation"""
	# Add your AI response generation logic here
	return f"AI response generated for conversation {conversation_id}"

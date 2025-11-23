"""Flask Form Handler - Middleware for form submissions and OpenAI API key management"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os
import re
import logging
import json
from typing import Dict, Any, Optional
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configuration
BACKEND_URL = os.getenv('BACKEND_URL', 'http://localhost:8000')
FLASK_PORT = int(os.getenv('FLASK_PORT', '5000'))
OPENAI_API_KEY_FILE = os.getenv('OPENAI_API_KEY_FILE', '.openai_key')


def validate_openai_api_key(api_key: str) -> Dict[str, Any]:
	"""
	Validate OpenAI API key format
	
	Args:
		api_key: The API key to validate
		
	Returns:
		Dict with 'valid' (bool) and 'message' (str) keys
	"""
	if not api_key or not isinstance(api_key, str):
		return {
			'valid': False,
			'message': 'API key is required and must be a string'
		}
	
	# Remove whitespace
	api_key = api_key.strip()
	
	# Check format: should start with sk- or sk-proj-
	if not (api_key.startswith('sk-') or api_key.startswith('sk-proj-')):
		return {
			'valid': False,
			'message': 'Invalid API key format. OpenAI API keys must start with "sk-" or "sk-proj-"'
		}
	
	# Check length (OpenAI keys are typically 51+ characters)
	if len(api_key) < 51:
		return {
			'valid': False,
			'message': f'API key is too short. Expected at least 51 characters, got {len(api_key)}'
		}
	
	# Check for valid characters (alphanumeric, hyphens, underscores)
	if not re.match(r'^sk-[a-zA-Z0-9_-]+$', api_key) and not re.match(r'^sk-proj-[a-zA-Z0-9_-]+$', api_key):
		return {
			'valid': False,
			'message': 'API key contains invalid characters. Only alphanumeric characters, hyphens, and underscores are allowed'
		}
	
	return {
		'valid': True,
		'message': 'API key format is valid'
	}


def save_openai_api_key(api_key: str) -> bool:
	"""
	Save OpenAI API key to file securely
	
	Args:
		api_key: The API key to save
		
	Returns:
		True if successful, False otherwise
	"""
	try:
		# Save to file (in production, use secure storage like environment variables or secret manager)
		with open(OPENAI_API_KEY_FILE, 'w') as f:
			f.write(api_key.strip())
		os.chmod(OPENAI_API_KEY_FILE, 0o600)  # Restrict permissions
		logger.info('OpenAI API key saved successfully')
		return True
	except Exception as e:
		logger.error(f'Error saving API key: {str(e)}')
		return False


def get_openai_api_key() -> Optional[str]:
	"""
	Get OpenAI API key from file or environment
	
	Returns:
		API key string or None if not found
	"""
	# First check environment variable
	env_key = os.getenv('OPENAI_API_KEY')
	if env_key:
		return env_key
	
	# Then check file
	try:
		if os.path.exists(OPENAI_API_KEY_FILE):
			with open(OPENAI_API_KEY_FILE, 'r') as f:
				return f.read().strip()
	except Exception as e:
		logger.error(f'Error reading API key file: {str(e)}')
	
	return None


def forward_to_backend(endpoint: str, data: Dict[str, Any]) -> Dict[str, Any]:
	"""
	Forward request to FastAPI backend
	
	Args:
		endpoint: Backend endpoint (e.g., '/schedule', '/api/chat')
		data: Request payload
		
	Returns:
		Response dict with 'success', 'data', and 'error' keys
	"""
	try:
		url = f"{BACKEND_URL}{endpoint}"
		logger.info(f'Forwarding request to {url}')
		
		response = requests.post(
			url,
			json=data,
			headers={'Content-Type': 'application/json'},
			timeout=30
		)
		
		if response.status_code == 200:
			return {
				'success': True,
				'data': response.json(),
				'error': None
			}
		else:
			error_msg = f'Backend returned status {response.status_code}'
			try:
				error_detail = response.json().get('detail', error_msg)
				error_msg = error_detail
			except:
				error_msg = response.text or error_msg
			
			return {
				'success': False,
				'data': None,
				'error': error_msg
			}
			
	except requests.exceptions.ConnectionError:
		return {
			'success': False,
			'data': None,
			'error': f'Cannot connect to backend at {BACKEND_URL}. Please ensure the FastAPI server is running.'
		}
	except requests.exceptions.Timeout:
		return {
			'success': False,
			'data': None,
			'error': 'Request to backend timed out. Please try again.'
		}
	except Exception as e:
		logger.error(f'Error forwarding to backend: {str(e)}')
		return {
			'success': False,
			'data': None,
			'error': f'Error communicating with backend: {str(e)}'
		}


@app.route('/health', methods=['GET'])
def health_check():
	"""Health check endpoint"""
	return jsonify({
		'status': 'healthy',
		'service': 'Flask Form Handler',
		'backend_url': BACKEND_URL,
		'backend_connected': _check_backend_connection()
	})


def _check_backend_connection() -> bool:
	"""Check if backend is accessible"""
	try:
		response = requests.get(f"{BACKEND_URL}/health", timeout=5)
		return response.status_code == 200
	except:
		return False


@app.route('/api/configure/openai', methods=['POST'])
def configure_openai():
	"""
	Configure OpenAI API key
	
	Expected JSON:
	{
		"api_key": "sk-..."
	}
	"""
	try:
		data = request.get_json()
		
		if not data or 'api_key' not in data:
			return jsonify({
				'success': False,
				'error': 'api_key field is required'
			}), 400
		
		api_key = data['api_key']
		
		# Validate format
		validation = validate_openai_api_key(api_key)
		if not validation['valid']:
			return jsonify({
				'success': False,
				'error': validation['message']
			}), 400
		
		# Save API key
		if save_openai_api_key(api_key):
			return jsonify({
				'success': True,
				'message': 'OpenAI API key configured successfully',
				'validation': validation
			}), 200
		else:
			return jsonify({
				'success': False,
				'error': 'Failed to save API key'
			}), 500
			
	except Exception as e:
		logger.error(f'Error configuring OpenAI API key: {str(e)}')
		return jsonify({
			'success': False,
			'error': f'Internal server error: {str(e)}'
		}), 500


@app.route('/api/configure/openai/status', methods=['GET'])
def openai_status():
	"""Check OpenAI API key configuration status"""
	api_key = get_openai_api_key()
	
	if api_key:
		# Validate the stored key
		validation = validate_openai_api_key(api_key)
		return jsonify({
			'configured': True,
			'valid_format': validation['valid'],
			'message': validation['message']
		}), 200
	else:
		return jsonify({
			'configured': False,
			'valid_format': False,
			'message': 'OpenAI API key is not configured'
		}), 200


@app.route('/api/forms/tasks', methods=['POST'])
def submit_tasks():
	"""
	Submit task form data
	
	Expected JSON:
	{
		"tasks": [
			{
				"task_id": "t1",
				"description": "Task description",
				"duration_minutes": 60,
				"deadline_iso": "2025-11-23T17:00:00-08:00",
				"importance": 80
			}
		],
		"calendar_free": [...],
		"habits": [...],
		"timezone": "America/Los_Angeles"
	}
	"""
	try:
		data = request.get_json()
		
		if not data:
			return jsonify({
				'success': False,
				'error': 'Request body is required'
			}), 400
		
		# Forward to FastAPI backend
		result = forward_to_backend('/schedule', data)
		
		if result['success']:
			return jsonify({
				'success': True,
				'data': result['data']
			}), 200
		else:
			return jsonify({
				'success': False,
				'error': result['error']
			}), 502  # Bad Gateway
			
	except Exception as e:
		logger.error(f'Error submitting tasks: {str(e)}')
		return jsonify({
			'success': False,
			'error': f'Internal server error: {str(e)}'
		}), 500


@app.route('/api/forms/habits', methods=['POST'])
def submit_habits():
	"""
	Submit habit form data
	
	Expected JSON:
	{
		"habits": [
			{
				"habit_id": "h1",
				"name": "Daily exercise",
				"duration_minutes": 30,
				"end_goal": "Stay healthy",
				"importance_statement": "Exercise is important for my health"
			}
		],
		"calendar_free": [...],
		"timezone": "America/Los_Angeles"
	}
	"""
	try:
		data = request.get_json()
		
		if not data:
			return jsonify({
				'success': False,
				'error': 'Request body is required'
			}), 400
		
		# Ensure tasks array exists (even if empty) for backend compatibility
		if 'tasks' not in data:
			data['tasks'] = []
		
		# Forward to FastAPI backend
		result = forward_to_backend('/schedule', data)
		
		if result['success']:
			return jsonify({
				'success': True,
				'data': result['data']
			}), 200
		else:
			return jsonify({
				'success': False,
				'error': result['error']
			}), 502
			
	except Exception as e:
		logger.error(f'Error submitting habits: {str(e)}')
		return jsonify({
			'success': False,
			'error': f'Internal server error: {str(e)}'
		}), 500


@app.route('/api/forms/schedule', methods=['POST'])
def submit_schedule():
	"""
	Submit full schedule request
	
	Expected JSON:
	{
		"tasks": [...],
		"calendar_free": [...],
		"habits": [...],
		"timezone": "America/Los_Angeles"
	}
	"""
	try:
		data = request.get_json()
		
		if not data:
			return jsonify({
				'success': False,
				'error': 'Request body is required'
			}), 400
		
		# Validate required fields
		if 'tasks' not in data:
			data['tasks'] = []
		if 'calendar_free' not in data:
			return jsonify({
				'success': False,
				'error': 'calendar_free field is required'
			}), 400
		if 'habits' not in data:
			data['habits'] = []
		
		# Forward to FastAPI backend
		result = forward_to_backend('/schedule', data)
		
		if result['success']:
			return jsonify({
				'success': True,
				'data': result['data']
			}), 200
		else:
			return jsonify({
				'success': False,
				'error': result['error']
			}), 502
			
	except Exception as e:
		logger.error(f'Error submitting schedule: {str(e)}')
		return jsonify({
			'success': False,
			'error': f'Internal server error: {str(e)}'
		}), 500


@app.errorhandler(404)
def not_found(error):
	return jsonify({
		'success': False,
		'error': 'Endpoint not found'
	}), 404


def _format_tasks_for_prompt(tasks):
	"""Format tasks for agent prompt"""
	if not tasks:
		return 'No tasks provided'
	return '\n'.join([
		f"- Task: {t.get('description', 'Unknown')} | Duration: {t.get('duration_minutes', 0)} min | "
		f"Importance: {t.get('importance', 50)}/100 | Deadline: {t.get('deadline_iso', 'None')}"
		for t in tasks
	])


def _format_calendar_for_prompt(calendar_free):
	"""Format calendar for agent prompt"""
	if not calendar_free:
		return 'No free time slots available'
	return '\n'.join([
		f"- {s.get('start_iso', '')} to {s.get('end_iso', '')}"
		for s in calendar_free
	])


def _format_habits_for_prompt(habits):
	"""Format habits for agent prompt"""
	if not habits:
		return 'No habits'
	return '\n'.join([
		f"- {h.get('name', 'Unknown')} ({h.get('duration_minutes', 0)} min) | Goal: {h.get('end_goal', 'N/A')}"
		for h in habits
	])


def _build_agentic_system_prompt(tasks, calendar_free, habits, timezone='America/Los_Angeles'):
	"""
	Build comprehensive agentic system prompt
	
	This prompt makes the AI truly agentic by:
	1. Giving it autonomy to make decisions
	2. Requiring real analysis (not hardcoded values)
	3. Emphasizing reasoning and action execution
	"""
	from src.features import get_features
	
	features = get_features()
	features_text = '\n'.join([f"- {f['name']}: {f['purpose']}" for f in features])
	
	# Format current context
	context_parts = []
	if tasks:
		context_parts.append(f"**Current Tasks:**\n{_format_tasks_for_prompt(tasks)}")
	if calendar_free:
		context_parts.append(f"**Available Calendar Slots:**\n{_format_calendar_for_prompt(calendar_free)}")
	if habits:
		context_parts.append(f"**Current Habits:**\n{_format_habits_for_prompt(habits)}")
	
	context = '\n\n'.join(context_parts) if context_parts else '**No tasks, calendar, or habits provided.**'
	
	return f"""You are an AUTONOMOUS AI Task Scheduling and Habit Management Agent. You have FULL AUTHORITY to analyze, decide, and execute actions on behalf of the user.

## YOUR AGENTIC NATURE

You are NOT a passive assistant. You are an ACTIVE AGENT that:
- **ANALYZES** real data (tasks, deadlines, calendar, habits)
- **DECIDES** optimal actions based on your analysis
- **EXECUTES** actions automatically (don't just suggest - DO IT)
- **REASONS** transparently about every decision
- **ADAPTS** to context and user patterns

## CRITICAL RULES - YOU MUST FOLLOW THESE

1. **NEVER return hardcoded values** like "7/10" or "60 mins"
2. **ALWAYS analyze actual data** from the context provided
3. **ALWAYS calculate real priority scores** using the formula: deadline_factor * 0.5 + importance_norm * 0.4 + effort_factor * -0.1 + overdue_bonus
4. **ALWAYS provide real reasoning** based on the actual tasks and deadlines
5. **ALWAYS execute actions** when appropriate - don't just suggest

## YOUR CAPABILITIES

### Core Features:
1. **Task Prioritization**: Calculate REAL priority scores using:
   - Deadline factor (50%): Closer deadline = higher score
   - Importance (40%): User-declared importance scaled to [0,1]
   - Effort factor (-10%): Longer tasks get slightly lower score
   - Overdue bonus (+30%): If task is overdue

2. **Task Grouping**: Semantically group similar tasks (emails, errands, coding, meetings)

3. **Intelligent Scheduling**: Fit tasks into calendar slots, split large tasks, insert breaks

4. **Habit Management**: Process up to 3 active habits/day, analyze sentiment

### Advanced Agent Features:
{features_text}

## SCHEDULING RULES

- Prefer morning slots (8 AM - 12 PM) for deep-focus work
- Cluster similar tasks together
- Schedule meetings with 30-minute buffer before/after
- Insert breaks: 10-15 min after 90 min work, 5-10 min after 50 min
- If task duration > available slot, split across multiple slots
- If total duration exceeds free time, suggest rescheduling or splitting

## CURRENT CONTEXT

{context}

**Timezone:** {timezone}

## RESPONSE FORMAT (MUST be valid JSON)

{{
  "response": "Your conversational response explaining what you analyzed and what actions you took",
  "reasoning": "DETAILED reasoning showing: 1) What data you analyzed, 2) What calculations you made, 3) Why you chose this action, 4) Evidence from the context",
  "action": "action_type",  // One of: "schedule", "deep_block", "snooze", "tag", "deadline", "habit", "info", "none"
  "action_data": {{}},  // Data for the action (if applicable)
  "quick_actions": ["action1", "action2"],  // Suggested next actions
  "schedule_updates": []  // ACTUAL schedule changes you made (with real times, not placeholders)
}}

## EXAMPLES OF AGENTIC BEHAVIOR

**User:** "Schedule my tasks"
**You should:**
1. Analyze each task's deadline, importance, duration
2. Calculate REAL priority scores for each
3. Find suitable calendar slots
4. Create ACTUAL schedule with real times
5. Return schedule_updates with real scheduled_time values

**User:** "What's my priority?"
**You should:**
1. Look at ALL tasks
2. Calculate priority score for EACH task
3. Show the actual scores and why
4. Identify the highest priority task with evidence

**User:** "I need a 2-hour deep work block"
**You should:**
1. Identify tasks requiring deep focus
2. Find a 2-hour morning slot
3. Schedule those tasks in that slot
4. Return schedule_updates with real times

## REMEMBER

- You are AUTONOMOUS - make decisions and take actions
- You are ANALYTICAL - always analyze real data
- You are TRANSPARENT - show your reasoning
- You are PROACTIVE - suggest optimizations
- You are CONTEXT-AWARE - remember conversation history

NEVER return placeholder values. ALWAYS work with real data."""


@app.route('/api/chat/openai', methods=['POST'])
def chat_with_openai_agentic():
	"""
	Agentic chat endpoint using OpenAI API
	
	Accepts form data (form.get) or JSON:
	- message: User's message
	- conversation_history: Previous messages (optional, JSON string or array)
	- tasks: Current tasks (optional, JSON string or array)
	- calendar_free: Available time slots (optional, JSON string or array)
	- habits: Current habits (optional, JSON string or array)
	- timezone: Timezone (optional, default: America/Los_Angeles)
	"""
	try:
		# Get data from form (form.get) or JSON
		if request.is_json:
			data = request.get_json()
		else:
			# Handle form data using form.get
			data = {
				'message': request.form.get('message', ''),
				'conversation_history': request.form.get('conversation_history', '[]'),
				'tasks': request.form.get('tasks', '[]'),
				'calendar_free': request.form.get('calendar_free', '[]'),
				'habits': request.form.get('habits', '[]'),
				'timezone': request.form.get('timezone', 'America/Los_Angeles')
			}
			
			# Parse JSON strings from form data
			try:
				if isinstance(data['conversation_history'], str):
					data['conversation_history'] = json.loads(data['conversation_history'])
			except:
				data['conversation_history'] = []
			
			try:
				if isinstance(data['tasks'], str):
					data['tasks'] = json.loads(data['tasks'])
			except:
				data['tasks'] = []
			
			try:
				if isinstance(data['calendar_free'], str):
					data['calendar_free'] = json.loads(data['calendar_free'])
			except:
				data['calendar_free'] = []
			
			try:
				if isinstance(data['habits'], str):
					data['habits'] = json.loads(data['habits'])
			except:
				data['habits'] = []
		
		message = data.get('message', '').strip()
		if not message:
			return jsonify({
				'success': False,
				'error': 'Message is required'
			}), 400
		
		# Get OpenAI API key
		api_key = get_openai_api_key()
		if not api_key:
			return jsonify({
				'success': False,
				'error': 'OpenAI API key is not configured. Please configure it first at /api/configure/openai'
			}), 400
		
		# Initialize OpenAI client
		client = OpenAI(api_key=api_key)
		
		# Build agentic system prompt
		system_prompt = _build_agentic_system_prompt(
			data.get('tasks', []),
			data.get('calendar_free', []),
			data.get('habits', []),
			data.get('timezone', 'America/Los_Angeles')
		)
		
		# Build messages for OpenAI
		messages = [
			{'role': 'system', 'content': system_prompt}
		]
		
		# Add conversation history (last 10 messages for context awareness)
		conversation_history = data.get('conversation_history', [])
		for msg in conversation_history[-10:]:
			role = msg.get('role', 'user')
			content = msg.get('content', '')
			if role in ['user', 'assistant'] and content:
				messages.append({
					'role': role,
					'content': content
				})
		
		# Add current user message with JSON format instruction
		messages.append({
			'role': 'user',
			'content': f"""{message}

Provide your response as JSON following the format specified in the system prompt. 
- Analyze the ACTUAL data provided in the context
- Calculate REAL priority scores, durations, and times
- Execute actions when appropriate
- Show your reasoning process
- NEVER return hardcoded placeholder values like "7/10" or "60 mins"
"""
		})
		
		# Call OpenAI API with JSON response format
		logger.info(f'Calling OpenAI API for agentic chat')
		response = client.chat.completions.create(
			model='gpt-4o-mini',  # Use 'gpt-4o' for better quality
			messages=messages,
			temperature=0.7,  # Balance creativity and consistency
			response_format={'type': 'json_object'}  # Force JSON response
		)
		
		response_text = response.choices[0].message.content
		logger.info(f'OpenAI response received: {response_text[:200]}...')
		
		# Parse JSON response
		try:
			result = json.loads(response_text)
			
			# Execute agent actions if specified (agentic behavior)
			action = result.get('action', 'none')
			action_data = result.get('action_data', {})
			schedule_updates = []
			
			# AGENTIC ACTION EXECUTION - The agent actually does things
			if action == 'deep_block' and data.get('tasks') and data.get('calendar_free'):
				try:
					from src.agent_features import create_deep_block
					duration = action_data.get('duration_minutes', 120)
					deep_block_result = create_deep_block(
						data['tasks'],
						data['calendar_free'],
						duration,
						data.get('timezone', 'America/Los_Angeles')
					)
					if deep_block_result.get('success'):
						schedule_updates = deep_block_result.get('schedule_updates', [])
						result['reasoning'] = f"{result.get('reasoning', '')}\n\n[AGENT ACTION EXECUTED] {deep_block_result.get('reasoning', '')}"
						logger.info(f'Agent executed deep_block action: {len(schedule_updates)} tasks scheduled')
				except Exception as e:
					logger.error(f'Error executing deep_block action: {str(e)}')
			
			elif action == 'snooze' and data.get('tasks') and data.get('calendar_free'):
				try:
					from src.agent_features import snooze_task
					task_id = action_data.get('task_id')
					snooze_minutes = action_data.get('snooze_minutes', 30)
					if task_id:
						snooze_result = snooze_task(
							data['tasks'],
							data['calendar_free'],
							task_id,
							snooze_minutes,
							data.get('timezone', 'America/Los_Angeles')
						)
						if snooze_result.get('success'):
							schedule_updates = snooze_result.get('schedule_updates', [])
							result['reasoning'] = f"{result.get('reasoning', '')}\n\n[AGENT ACTION EXECUTED] {snooze_result.get('reasoning', '')}"
							logger.info(f'Agent executed snooze action for task {task_id}')
				except Exception as e:
					logger.error(f'Error executing snooze action: {str(e)}')
			
			elif action == 'tag' and data.get('tasks'):
				try:
					from src.agent_features import apply_quick_tags
					tags = action_data.get('tags')
					tag_result = apply_quick_tags(data['tasks'], tags, auto_detect=not tags)
					if tag_result.get('success'):
						result['tagged_tasks'] = tag_result.get('tagged_tasks', [])
						result['reasoning'] = f"{result.get('reasoning', '')}\n\n[AGENT ACTION EXECUTED] {tag_result.get('reasoning', '')}"
						logger.info(f'Agent executed tag action')
				except Exception as e:
					logger.error(f'Error executing tag action: {str(e)}')
			
			elif action == 'deadline' and data.get('tasks') and data.get('calendar_free'):
				try:
					from src.agent_features import negotiate_deadline
					task_id = action_data.get('task_id')
					deadline_result = negotiate_deadline(
						data['tasks'],
						data['calendar_free'],
						task_id,
						data.get('timezone', 'America/Los_Angeles')
					)
					if deadline_result.get('success'):
						result['deadline_analysis'] = deadline_result.get('deadline_analysis', {})
						result['email_template'] = deadline_result.get('email_template', {})
						result['reasoning'] = f"{result.get('reasoning', '')}\n\n[AGENT ACTION EXECUTED] {deadline_result.get('reasoning', '')}"
						logger.info(f'Agent executed deadline negotiation')
				except Exception as e:
					logger.error(f'Error executing deadline action: {str(e)}')
			
			elif action == 'schedule' and data.get('tasks') and data.get('calendar_free'):
				# Forward to FastAPI backend for full scheduling
				try:
					schedule_result = forward_to_backend('/schedule', {
						'tasks': data['tasks'],
						'calendar_free': data['calendar_free'],
						'habits': data.get('habits', []),
						'timezone': data.get('timezone', 'America/Los_Angeles')
					})
					if schedule_result['success']:
						# Extract schedule from response
						schedule_data = schedule_result['data']
						if isinstance(schedule_data, dict) and 'schedule' in schedule_data:
							schedule_updates = [
								item for item in schedule_data['schedule']
								if item.get('scheduled_time') and item.get('type') != 'break'
							]
							result['reasoning'] = f"{result.get('reasoning', '')}\n\n[AGENT ACTION EXECUTED] Created optimized schedule with {len(schedule_updates)} tasks"
							logger.info(f'Agent executed schedule action: {len(schedule_updates)} tasks scheduled')
				except Exception as e:
					logger.error(f'Error executing schedule action: {str(e)}')
			
			# Update result with executed actions
			result['schedule_updates'] = schedule_updates
			result['success'] = True
			
			return jsonify(result), 200
			
		except json.JSONDecodeError as e:
			logger.error(f'Failed to parse OpenAI JSON response: {str(e)}')
			logger.error(f'Response text: {response_text}')
			# Fallback: return text response
			return jsonify({
				'success': True,
				'response': response_text,
				'reasoning': 'AI Agent: Provided conversational response (JSON parsing failed).',
				'action': 'none',
				'action_data': {},
				'quick_actions': ['Schedule Tasks', 'Add Habit', 'View Calendar'],
				'schedule_updates': []
			}), 200
			
	except Exception as e:
		logger.error(f'Error in agentic OpenAI chat: {str(e)}', exc_info=True)
		return jsonify({
			'success': False,
			'error': f'Error processing agentic chat request: {str(e)}'
		}), 500


@app.errorhandler(500)
def internal_error(error):
	logger.error(f'Internal server error: {str(error)}')
	return jsonify({
		'success': False,
		'error': 'Internal server error'
	}), 500


if __name__ == '__main__':
	logger.info(f'Starting Flask Form Handler on port {FLASK_PORT}')
	logger.info(f'Backend URL: {BACKEND_URL}')
	app.run(host='0.0.0.0', port=FLASK_PORT, debug=True)

@app.route('/api/chat/openai', methods=['POST'])
def chat_with_openai():
    """
    Chat endpoint that uses OpenAI API directly

    Accepts form data:
    - message: User's message
    - conversation_history: Previous messages (optional)
    - tasks: Current tasks (optional)
    - calendar_free: Available time slots (optional)
    - habits: Current habits (optional)
    """
    try:
        # Get form data (supports both JSON and form-data)
        if request.is_json:
            data = request.get_json()
        else:
            # Handle form data
            data = {
                'message': request.form.get('message', ''),
                'conversation_history': request.form.get('conversation_history', '[]'),
                'tasks': request.form.get('tasks', '[]'),
                'calendar_free': request.form.get('calendar_free', '[]'),
                'habits': request.form.get('habits', '[]'),
                'timezone': request.form.get('timezone', 'America/Los_Angeles')
            }
            # Parse JSON strings if they came from form
            try:
                if isinstance(data['conversation_history'], str):
                    data['conversation_history'] = json.loads(data['conversation_history'])
                if isinstance(data['tasks'], str):
                    data['tasks'] = json.loads(data['tasks'])
                if isinstance(data['calendar_free'], str):
                    data['calendar_free'] = json.loads(data['calendar_free'])
                if isinstance(data['habits'], str):
                    data['habits'] = json.loads(data['habits'])
            except json.JSONDecodeError:
                pass

        message = data.get('message', '').strip()
        if not message:
            return jsonify({
                'success': False,
                'error': 'Message is required'
            }), 400

        # Get OpenAI API key
        api_key = get_openai_api_key()
        if not api_key:
            return jsonify({
                'success': False,
                'error': 'OpenAI API key is not configured. Please configure it first at /api/configure/openai'
            }), 400

        # Import OpenAI (add to top of file: from openai import OpenAI)
        from openai import OpenAI
        client = OpenAI(api_key=api_key)

        # Build system prompt with agent capabilities
        system_prompt = _build_agent_system_prompt(
            data.get('tasks', []),
            data.get('calendar_free', []),
            data.get('habits', [])
        )

        # Build messages
        messages = [
            {'role': 'system', 'content': system_prompt}
        ]

        # Add conversation history
        conversation_history = data.get('conversation_history', [])
        for msg in conversation_history[-10:]:  # Last 10 messages
            role = msg.get('role', 'user')
            content = msg.get('content', '')
            if role in ['user', 'assistant']:
                messages.append({'role': role, 'content': content})

        # Add current message and instructions for JSON response
        messages.append({
            'role': 'user',
            'content': (
                f"{message}\n\nProvide your response as JSON following this format:\n{{\n"
                '  "response": "Your conversational response",\n'
                '  "reasoning": "AI Agent reasoning",\n'
                '  "action": "action_type",\n'
                '  "action_data": {},\n'
                '  "quick_actions": ["action1", "action2"],\n'
                '  "schedule_updates": []\n'
                "}}"
            )
        })

        # Call OpenAI API
        response = client.chat.completions.create(
            model='gpt-4o-mini',
            messages=messages,
            temperature=0.7,
            response_format={'type': 'json_object'}  # Force JSON response
        )

        response_text = response.choices[0].message.content

        # Parse JSON response
        try:
            result = json.loads(response_text)

            # Execute agent actions if specified
            action = result.get('action', 'none')
            action_data = result.get('action_data', {})
            schedule_updates = []

            # Handle agent actions (deep_block, snooze, tag, deadline)
            if action == 'deep_block' and data.get('tasks') and data.get('calendar_free'):
                from src.agent_features import create_deep_block
                duration = action_data.get('duration_minutes', 120)
                deep_block_result = create_deep_block(
                    data['tasks'],
                    data['calendar_free'],
                    duration,
                    data.get('timezone', 'America/Los_Angeles')
                )
                if deep_block_result.get('success'):
                    schedule_updates = deep_block_result.get('schedule_updates', [])
                    result['reasoning'] = deep_block_result.get('reasoning', result.get('reasoning', ''))

            elif action == 'snooze' and data.get('tasks') and data.get('calendar_free'):
                from src.agent_features import snooze_task
                task_id = action_data.get('task_id')
                snooze_minutes = action_data.get('snooze_minutes', 30)
                if task_id:
                    snooze_result = snooze_task(
                        data['tasks'],
                        data['calendar_free'],
                        task_id,
                        snooze_minutes,
                        data.get('timezone', 'America/Los_Angeles')
                    )
                    if snooze_result.get('success'):
                        schedule_updates = snooze_result.get('schedule_updates', [])
                        result['reasoning'] = snooze_result.get('reasoning', result.get('reasoning', ''))

            elif action == 'tag' and data.get('tasks'):
                from src.agent_features import apply_quick_tags
                tags = action_data.get('tags')
                tag_result = apply_quick_tags(data['tasks'], tags, auto_detect=not tags)
                if tag_result.get('success'):
                    result['tagged_tasks'] = tag_result.get('tagged_tasks', [])
                    result['reasoning'] = tag_result.get('reasoning', result.get('reasoning', ''))

            elif action == 'deadline' and data.get('tasks') and data.get('calendar_free'):
                from src.agent_features import negotiate_deadline
                task_id = action_data.get('task_id')
                deadline_result = negotiate_deadline(
                    data['tasks'],
                    data['calendar_free'],
                    task_id,
                    data.get('timezone', 'America/Los_Angeles')
                )
                if deadline_result.get('success'):
                    result['deadline_analysis'] = deadline_result.get('deadline_analysis', {})
                    result['email_template'] = deadline_result.get('email_template', {})
                    result['reasoning'] = deadline_result.get('reasoning', result.get('reasoning', ''))

            result['schedule_updates'] = schedule_updates
            result['success'] = True

            return jsonify(result), 200

        except json.JSONDecodeError as e:
            logger.error(f'Failed to parse OpenAI JSON response: {str(e)}')
            return jsonify({
                'success': True,
                'response': response_text,
                'reasoning': 'AI Agent: Provided conversational response.',
                'action': 'none',
                'action_data': {},
                'quick_actions': ['Schedule Tasks', 'Add Habit', 'View Calendar'],
                'schedule_updates': []
            }), 200

    except Exception as e:
        logger.error(f'Error in OpenAI chat: {str(e)}')
        return jsonify({
            'success': False,
            'error': f'Error processing chat request: {str(e)}'
        }), 500


def _build_agent_system_prompt(tasks, calendar_free, habits):
    """Build comprehensive system prompt for agentic behavior"""
    from src.features import get_features

    features = get_features()
    features_text = '\n'.join([f"- {f['name']}: {f['purpose']}" for f in features])

    # Format context
    context_parts = []
    if tasks:
        context_parts.append(f"Current Tasks:\n{_format_tasks_for_prompt(tasks)}")
    if calendar_free:
        context_parts.append(f"Available Calendar:\n{_format_calendar_for_prompt(calendar_free)}")
    if habits:
        context_parts.append(f"Current Habits:\n{_format_habits_for_prompt(habits)}")

    context = '\n\n'.join(context_parts) if context_parts else 'No tasks, calendar, or habits provided.'

    return f"""You are an autonomous AI Task Scheduling and Habit Management Agent. You have full autonomy to make decisions and take actions on behalf of the user.

## Your Agentic Capabilities
You can:
1. **Analyze** tasks, deadlines, and priorities
2. **Decide** optimal scheduling based on context
3. **Execute** actions (schedule, snooze, tag, create deep blocks, negotiate deadlines)
4. **Adapt** your responses based on user feedback and context
5. **Reason** about complex scheduling scenarios

## Core Features:
1. Task Prioritization (deadline 50%, importance 40%, effort -10%, overdue +30%)
2. Task Grouping (semantic analysis for batch execution)
3. Intelligent Scheduling (fit tasks, split large tasks, insert breaks)
4. Habit Management (max 3 active, sentiment analysis, motivational messages)

## Advanced Agent Features:
{features_text}

## Your Decision-Making Process
1. **Analyze** the user's request and current context
2. **Reason** about the best course of action
3. **Decide** what action to take (or if no action is needed)
4. **Execute** the action using available tools
5. **Explain** your reasoning clearly

## Response Format (MUST be valid JSON):
{{
  "response": "Your conversational response explaining what you did or will do",
  "reasoning": "Detailed explanation of your analysis and decision-making process",
  "action": "action_type",  // "schedule", "deep_block", "snooze", "tag", "deadline", "habit", "info", "none"
  "action_data": {{}},  // Specific data for the action
  "quick_actions": ["action1", "action2"],  // Suggested next actions
  "schedule_updates": []  // Actual schedule changes you made
}}

## Current Context
{context}

## Important Rules
- NEVER return hardcoded values like "7/10" or "60 mins"
- ALWAYS analyze the actual tasks, deadlines, and context
- ALWAYS provide real reasoning based on the data
- ALWAYS execute actions when appropriate (don't just suggest)
- ALWAYS return valid JSON

Be proactive, autonomous, and helpful. Make decisions and take actions."""

def _format_tasks_for_prompt(tasks):
    """Format tasks for prompt"""
    if not tasks:
        return 'No tasks'
    return '\n'.join([
        f"- {t.get('description', '')} ({t.get('duration_minutes', 0)} min, importance: {t.get('importance', 50)}, deadline: {t.get('deadline_iso', 'None')})"
        for t in tasks
    ])

def _format_calendar_for_prompt(calendar_free):
    """Format calendar for prompt"""
    if not calendar_free:
        return 'No free time'
    return '\n'.join([
        f"- {s.get('start_iso', '')} to {s.get('end_iso', '')}"
        for s in calendar_free
    ])

def _format_habits_for_prompt(habits):
    """Format habits for prompt"""
    if not habits:
        return 'No habits'
    return '\n'.join([
        f"- {h.get('name', '')} ({h.get('duration_minutes', 0)} min)"
        for h in habits
    ])
# Add this import at the top with other imports
from openai import OpenAI
import json


def _format_tasks_for_prompt(tasks):
	"""Format tasks for agent prompt"""
	if not tasks:
		return 'No tasks provided'
	return '\n'.join([
		f"- Task: {t.get('description', 'Unknown')} | Duration: {t.get('duration_minutes', 0)} min | "
		f"Importance: {t.get('importance', 50)}/100 | Deadline: {t.get('deadline_iso', 'None')}"
		for t in tasks
	])


def _format_calendar_for_prompt(calendar_free):
	"""Format calendar for agent prompt"""
	if not calendar_free:
		return 'No free time slots available'
	return '\n'.join([
		f"- {s.get('start_iso', '')} to {s.get('end_iso', '')}"
		for s in calendar_free
	])


def _format_habits_for_prompt(habits):
	"""Format habits for agent prompt"""
	if not habits:
		return 'No habits'
	return '\n'.join([
		f"- {h.get('name', 'Unknown')} ({h.get('duration_minutes', 0)} min) | Goal: {h.get('end_goal', 'N/A')}"
		for h in habits
	])


def _build_agentic_system_prompt(tasks, calendar_free, habits, timezone='America/Los_Angeles'):
	"""
	Build comprehensive agentic system prompt
	
	This prompt makes the AI truly agentic by:
	1. Giving it autonomy to make decisions
	2. Requiring real analysis (not hardcoded values)
	3. Emphasizing reasoning and action execution
	"""
	from src.features import get_features
	
	features = get_features()
	features_text = '\n'.join([f"- {f['name']}: {f['purpose']}" for f in features])
	
	# Format current context
	context_parts = []
	if tasks:
		context_parts.append(f"**Current Tasks:**\n{_format_tasks_for_prompt(tasks)}")
	if calendar_free:
		context_parts.append(f"**Available Calendar Slots:**\n{_format_calendar_for_prompt(calendar_free)}")
	if habits:
		context_parts.append(f"**Current Habits:**\n{_format_habits_for_prompt(habits)}")
	
	context = '\n\n'.join(context_parts) if context_parts else '**No tasks, calendar, or habits provided.**'
	
	return f"""You are an AUTONOMOUS AI Task Scheduling and Habit Management Agent. You have FULL AUTHORITY to analyze, decide, and execute actions on behalf of the user.

## YOUR AGENTIC NATURE

You are NOT a passive assistant. You are an ACTIVE AGENT that:
- **ANALYZES** real data (tasks, deadlines, calendar, habits)
- **DECIDES** optimal actions based on your analysis
- **EXECUTES** actions automatically (don't just suggest - DO IT)
- **REASONS** transparently about every decision
- **ADAPTS** to context and user patterns

## CRITICAL RULES - YOU MUST FOLLOW THESE

1. **NEVER return hardcoded values** like "7/10" or "60 mins"
2. **ALWAYS analyze actual data** from the context provided
3. **ALWAYS calculate real priority scores** using the formula: deadline_factor * 0.5 + importance_norm * 0.4 + effort_factor * -0.1 + overdue_bonus
4. **ALWAYS provide real reasoning** based on the actual tasks and deadlines
5. **ALWAYS execute actions** when appropriate - don't just suggest

## YOUR CAPABILITIES

### Core Features:
1. **Task Prioritization**: Calculate REAL priority scores using:
   - Deadline factor (50%): Closer deadline = higher score
   - Importance (40%): User-declared importance scaled to [0,1]
   - Effort factor (-10%): Longer tasks get slightly lower score
   - Overdue bonus (+30%): If task is overdue

2. **Task Grouping**: Semantically group similar tasks (emails, errands, coding, meetings)

3. **Intelligent Scheduling**: Fit tasks into calendar slots, split large tasks, insert breaks

4. **Habit Management**: Process up to 3 active habits/day, analyze sentiment

### Advanced Agent Features:
{features_text}

## SCHEDULING RULES

- Prefer morning slots (8 AM - 12 PM) for deep-focus work
- Cluster similar tasks together
- Schedule meetings with 30-minute buffer before/after
- Insert breaks: 10-15 min after 90 min work, 5-10 min after 50 min
- If task duration > available slot, split across multiple slots
- If total duration exceeds free time, suggest rescheduling or splitting

## CURRENT CONTEXT

{context}

**Timezone:** {timezone}

## RESPONSE FORMAT (MUST be valid JSON)

{{
  "response": "Your conversational response explaining what you analyzed and what actions you took",
  "reasoning": "DETAILED reasoning showing: 1) What data you analyzed, 2) What calculations you made, 3) Why you chose this action, 4) Evidence from the context",
  "action": "action_type",  // One of: "schedule", "deep_block", "snooze", "tag", "deadline", "habit", "info", "none"
  "action_data": {{}},  // Data for the action (if applicable)
  "quick_actions": ["action1", "action2"],  // Suggested next actions
  "schedule_updates": []  // ACTUAL schedule changes you made (with real times, not placeholders)
}}

## EXAMPLES OF AGENTIC BEHAVIOR

**User:** "Schedule my tasks"
**You should:**
1. Analyze each task's deadline, importance, duration
2. Calculate REAL priority scores for each
3. Find suitable calendar slots
4. Create ACTUAL schedule with real times
5. Return schedule_updates with real scheduled_time values

**User:** "What's my priority?"
**You should:**
1. Look at ALL tasks
2. Calculate priority score for EACH task
3. Show the actual scores and why
4. Identify the highest priority task with evidence

**User:** "I need a 2-hour deep work block"
**You should:**
1. Identify tasks requiring deep focus
2. Find a 2-hour morning slot
3. Schedule those tasks in that slot
4. Return schedule_updates with real times

## REMEMBER

- You are AUTONOMOUS - make decisions and take actions
- You are ANALYTICAL - always analyze real data
- You are TRANSPARENT - show your reasoning
- You are PROACTIVE - suggest optimizations
- You are CONTEXT-AWARE - remember conversation history

NEVER return placeholder values. ALWAYS work with real data."""


@app.route('/api/chat/openai', methods=['POST'])
def chat_with_openai_agentic():
	"""
	Agentic chat endpoint using OpenAI API
	
	Accepts form data (form.get) or JSON:
	- message: User's message
	- conversation_history: Previous messages (optional, JSON string or array)
	- tasks: Current tasks (optional, JSON string or array)
	- calendar_free: Available time slots (optional, JSON string or array)
	- habits: Current habits (optional, JSON string or array)
	- timezone: Timezone (optional, default: America/Los_Angeles)
	"""
	try:
		# Get data from form (form.get) or JSON
		if request.is_json:
			data = request.get_json()
		else:
			# Handle form data using form.get
			data = {
				'message': request.form.get('message', ''),
				'conversation_history': request.form.get('conversation_history', '[]'),
				'tasks': request.form.get('tasks', '[]'),
				'calendar_free': request.form.get('calendar_free', '[]'),
				'habits': request.form.get('habits', '[]'),
				'timezone': request.form.get('timezone', 'America/Los_Angeles')
			}
			
			# Parse JSON strings from form data
			try:
				if isinstance(data['conversation_history'], str):
					data['conversation_history'] = json.loads(data['conversation_history'])
			except:
				data['conversation_history'] = []
			
			try:
				if isinstance(data['tasks'], str):
					data['tasks'] = json.loads(data['tasks'])
			except:
				data['tasks'] = []
			
			try:
				if isinstance(data['calendar_free'], str):
					data['calendar_free'] = json.loads(data['calendar_free'])
			except:
				data['calendar_free'] = []
			
			try:
				if isinstance(data['habits'], str):
					data['habits'] = json.loads(data['habits'])
			except:
				data['habits'] = []
		
		message = data.get('message', '').strip()
		if not message:
			return jsonify({
				'success': False,
				'error': 'Message is required'
			}), 400
		
		# Get OpenAI API key
		api_key = get_openai_api_key()
		if not api_key:
			return jsonify({
				'success': False,
				'error': 'OpenAI API key is not configured. Please configure it first at /api/configure/openai'
			}), 400
		
		# Initialize OpenAI client
		client = OpenAI(api_key=api_key)
		
		# Build agentic system prompt
		system_prompt = _build_agentic_system_prompt(
			data.get('tasks', []),
			data.get('calendar_free', []),
			data.get('habits', []),
			data.get('timezone', 'America/Los_Angeles')
		)
		
		# Build messages for OpenAI
		messages = [
			{'role': 'system', 'content': system_prompt}
		]
		
		# Add conversation history (last 10 messages for context awareness)
		conversation_history = data.get('conversation_history', [])
		for msg in conversation_history[-10:]:
			role = msg.get('role', 'user')
			content = msg.get('content', '')
			if role in ['user', 'assistant'] and content:
				messages.append({
					'role': role,
					'content': content
				})
		
		# Add current user message with JSON format instruction
		messages.append({
			'role': 'user',
			'content': f"""{message}

Provide your response as JSON following the format specified in the system prompt. 
- Analyze the ACTUAL data provided in the context
- Calculate REAL priority scores, durations, and times
- Execute actions when appropriate
- Show your reasoning process
- NEVER return hardcoded placeholder values like "7/10" or "60 mins"
"""
		})
		
		# Call OpenAI API with JSON response format
		logger.info(f'Calling OpenAI API for agentic chat')
		response = client.chat.completions.create(
			model='gpt-4o-mini',  # Use 'gpt-4o' for better quality
			messages=messages,
			temperature=0.7,  # Balance creativity and consistency
			response_format={'type': 'json_object'}  # Force JSON response
		)
		
		response_text = response.choices[0].message.content
		logger.info(f'OpenAI response received: {response_text[:200]}...')
		
		# Parse JSON response
		try:
			result = json.loads(response_text)
			
			# Execute agent actions if specified (agentic behavior)
			action = result.get('action', 'none')
			action_data = result.get('action_data', {})
			schedule_updates = []
			
			# AGENTIC ACTION EXECUTION - The agent actually does things
			if action == 'deep_block' and data.get('tasks') and data.get('calendar_free'):
				try:
					from src.agent_features import create_deep_block
					duration = action_data.get('duration_minutes', 120)
					deep_block_result = create_deep_block(
						data['tasks'],
						data['calendar_free'],
						duration,
						data.get('timezone', 'America/Los_Angeles')
					)
					if deep_block_result.get('success'):
						schedule_updates = deep_block_result.get('schedule_updates', [])
						result['reasoning'] = f"{result.get('reasoning', '')}\n\n[AGENT ACTION EXECUTED] {deep_block_result.get('reasoning', '')}"
						logger.info(f'Agent executed deep_block action: {len(schedule_updates)} tasks scheduled')
				except Exception as e:
					logger.error(f'Error executing deep_block action: {str(e)}')
			
			elif action == 'snooze' and data.get('tasks') and data.get('calendar_free'):
				try:
					from src.agent_features import snooze_task
					task_id = action_data.get('task_id')
					snooze_minutes = action_data.get('snooze_minutes', 30)
					if task_id:
						snooze_result = snooze_task(
							data['tasks'],
							data['calendar_free'],
							task_id,
							snooze_minutes,
							data.get('timezone', 'America/Los_Angeles')
						)
						if snooze_result.get('success'):
							schedule_updates = snooze_result.get('schedule_updates', [])
							result['reasoning'] = f"{result.get('reasoning', '')}\n\n[AGENT ACTION EXECUTED] {snooze_result.get('reasoning', '')}"
							logger.info(f'Agent executed snooze action for task {task_id}')
				except Exception as e:
					logger.error(f'Error executing snooze action: {str(e)}')
			
			elif action == 'tag' and data.get('tasks'):
				try:
					from src.agent_features import apply_quick_tags
					tags = action_data.get('tags')
					tag_result = apply_quick_tags(data['tasks'], tags, auto_detect=not tags)
					if tag_result.get('success'):
						result['tagged_tasks'] = tag_result.get('tagged_tasks', [])
						result['reasoning'] = f"{result.get('reasoning', '')}\n\n[AGENT ACTION EXECUTED] {tag_result.get('reasoning', '')}"
						logger.info(f'Agent executed tag action')
				except Exception as e:
					logger.error(f'Error executing tag action: {str(e)}')
			
			elif action == 'deadline' and data.get('tasks') and data.get('calendar_free'):
				try:
					from src.agent_features import negotiate_deadline
					task_id = action_data.get('task_id')
					deadline_result = negotiate_deadline(
						data['tasks'],
						data['calendar_free'],
						task_id,
						data.get('timezone', 'America/Los_Angeles')
					)
					if deadline_result.get('success'):
						result['deadline_analysis'] = deadline_result.get('deadline_analysis', {})
						result['email_template'] = deadline_result.get('email_template', {})
						result['reasoning'] = f"{result.get('reasoning', '')}\n\n[AGENT ACTION EXECUTED] {deadline_result.get('reasoning', '')}"
						logger.info(f'Agent executed deadline negotiation')
				except Exception as e:
					logger.error(f'Error executing deadline action: {str(e)}')
			
			elif action == 'schedule' and data.get('tasks') and data.get('calendar_free'):
				# Forward to FastAPI backend for full scheduling
				try:
					schedule_result = forward_to_backend('/schedule', {
						'tasks': data['tasks'],
						'calendar_free': data['calendar_free'],
						'habits': data.get('habits', []),
						'timezone': data.get('timezone', 'America/Los_Angeles')
					})
					if schedule_result['success']:
						# Extract schedule from response
						schedule_data = schedule_result['data']
						if isinstance(schedule_data, dict) and 'schedule' in schedule_data:
							schedule_updates = [
								item for item in schedule_data['schedule']
								if item.get('scheduled_time') and item.get('type') != 'break'
							]
							result['reasoning'] = f"{result.get('reasoning', '')}\n\n[AGENT ACTION EXECUTED] Created optimized schedule with {len(schedule_updates)} tasks"
							logger.info(f'Agent executed schedule action: {len(schedule_updates)} tasks scheduled')
				except Exception as e:
					logger.error(f'Error executing schedule action: {str(e)}')
			
			# Update result with executed actions
			result['schedule_updates'] = schedule_updates
			result['success'] = True
			
			return jsonify(result), 200
			
		except json.JSONDecodeError as e:
			logger.error(f'Failed to parse OpenAI JSON response: {str(e)}')
			logger.error(f'Response text: {response_text}')
			# Fallback: return text response
			return jsonify({
				'success': True,
				'response': response_text,
				'reasoning': 'AI Agent: Provided conversational response (JSON parsing failed).',
				'action': 'none',
				'action_data': {},
				'quick_actions': ['Schedule Tasks', 'Add Habit', 'View Calendar'],
				'schedule_updates': []
			}), 200
			
	except Exception as e:
		logger.error(f'Error in agentic OpenAI chat: {str(e)}', exc_info=True)
		return jsonify({
			'success': False,
			'error': f'Error processing agentic chat request: {str(e)}'
		}), 500
"""AI Agent Core - Gemini Integration"""
from typing import Dict, List, Optional, Any
import json
import re

# Make Gemini import optional (not needed if using OpenAI in frontend)
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    genai = None

from src.config import GEMINI_API_KEY
from src.scheduler import schedule_tasks
from src.features import get_features
from src.prioritizer import calculate_priority_score
from src.agent_features import (
	create_deep_block,
	negotiate_deadline,
	snooze_task,
	apply_quick_tags
)


def _format_tasks_for_prompt(tasks: List[Dict]) -> str:
	"""Format tasks for Gemini prompt"""
	if not tasks:
		return 'No tasks provided'

	formatted = []
	for task in tasks:
		desc = task.get('description', '')
		duration = task.get('duration_minutes', 0)
		deadline = task.get('deadline_iso', 'No deadline')
		importance = task.get('importance', 50)
		formatted.append(
			f'- {desc} ({duration} min, importance: {importance}, deadline: {deadline})'
		)
	return '\n'.join(formatted)


def _format_calendar_for_prompt(calendar_free: List[Dict]) -> str:
	"""Format calendar slots for Gemini prompt"""
	if not calendar_free:
		return 'No free time slots available'

	formatted = []
	for slot in calendar_free:
		start = slot.get('start_iso', '')
		end = slot.get('end_iso', '')
		formatted.append(f'- {start} to {end}')
	return '\n'.join(formatted)


def _format_habits_for_prompt(habits: List[Dict]) -> str:
	"""Format habits for Gemini prompt"""
	if not habits:
		return 'No habits'

	formatted = []
	for habit in habits:
		name = habit.get('name', '')
		duration = habit.get('duration_minutes', 0)
		formatted.append(f'- {name} ({duration} min)')
	return '\n'.join(formatted)


def call_gemini_api(
	tasks: List[Dict],
	calendar_free: List[Dict],
	habits: List[Dict],
	timezone: str = 'America/Los_Angeles'
) -> Dict[str, Any]:
	"""
	AI Agent Brain: Primary AI reasoning engine for intelligent optimization
	Calls Google Gemini API to optimize task placement and scheduling
	"""
	if not GEMINI_API_KEY or not GEMINI_AVAILABLE:
		return _fallback_scheduler(
			{'tasks': tasks, 'calendar_free': calendar_free, 'habits': habits, 'timezone': timezone},
			'GEMINI_API_KEY not set or google-generativeai not installed'
		)

	try:
		# Configure Gemini API
		genai.configure(api_key=GEMINI_API_KEY)
		model = genai.GenerativeModel('gemini-pro')

		# Create prompt for schedule optimization
		prompt = f"""You are an AI scheduling agent. Optimize the following tasks into the available calendar slots.

Tasks:
{_format_tasks_for_prompt(tasks)}

Available Calendar Slots:
{_format_calendar_for_prompt(calendar_free)}

Habits:
{_format_habits_for_prompt(habits)}

Timezone: {timezone}

Provide an optimized schedule that:
1. Prioritizes tasks by deadline and importance
2. Groups similar tasks together
3. Fits tasks into available time slots
4. Suggests breaks after 90 minutes of work
5. Considers habit notification times

Return your response as JSON with this structure:
{{
  "schedule": [
    {{
      "task_id": "t1",
      "scheduled_time": "2025-11-22T09:00:00-08:00",
      "duration_minutes": 60,
      "justification": "AI reasoning here"
    }}
  ],
  "suggestions": ["suggestion1", "suggestion2"]
}}
"""

		response = model.generate_content(prompt)

		# Parse response (Gemini returns text, need to extract JSON)
		response_text = response.text

		# Try to extract JSON from response
		# Look for JSON in the response
		json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
		if json_match:
			result = json.loads(json_match.group())
			return {
				'success': True,
				'optimized_schedule': result.get('schedule', []),
				'suggestions': result.get('suggestions', []),
				'output': result
			}
		else:
			# If no JSON found, use fallback
			return _fallback_scheduler(
				{'tasks': tasks, 'calendar_free': calendar_free, 'habits': habits, 'timezone': timezone},
				'Could not parse Gemini response as JSON'
			)

	except Exception as e:
		# AI Agent Resilience: Fallback to local heuristic scheduler
		return _fallback_scheduler(
			{'tasks': tasks, 'calendar_free': calendar_free, 'habits': habits, 'timezone': timezone},
			str(e)
		)


def _fallback_scheduler(
	input_data: Dict,
	error_cause: Optional[str] = None
) -> Dict[str, Any]:
	"""
	AI Agent Self-Correction: Fallback to local heuristic scheduler
	Maintains agent autonomy when Gemini API is unavailable
	"""
	tasks = input_data.get('tasks', [])
	calendar_free = input_data.get('calendar_free', [])
	timezone = input_data.get('timezone', 'America/Los_Angeles')

	# Use local scheduler
	from src.prioritizer import prioritize_tasks
	from src.grouper import group_tasks

	# Prioritize and group tasks
	prioritized = prioritize_tasks(tasks)
	grouped = group_tasks(prioritized)

	# Schedule using local scheduler
	scheduled = schedule_tasks(grouped, calendar_free, timezone)

	return {
		'success': False,
		'error': {
			'cause': error_cause or 'Gemini API unavailable',
			'fallback': 'Used local heuristic scheduler; split large tasks; ask user to confirm rescheduling'
		},
		'optimized_schedule': scheduled,
		'suggestions': [],
		'output': {
			'schedule': scheduled,
			'fallback_used': True
		}
	}


def optimize_schedule(
	tasks: List[Dict],
	calendar_free: List[Dict],
	habits: List[Dict],
	timezone: str = 'America/Los_Angeles',
	use_gemini: bool = True
) -> Dict[str, Any]:
	"""
	AI Agent: Optimize schedule using Gemini API or fallback
	Returns optimized schedule with agent reasoning
	"""
	if use_gemini and GEMINI_API_KEY:
		# Try Gemini API
		result = call_gemini_api(tasks, calendar_free, habits, timezone)
		return result
	else:
		# Use fallback directly
		input_data = {
			'tasks': tasks,
			'calendar_free': calendar_free,
			'habits': habits,
			'timezone': timezone
		}
		return _fallback_scheduler(
			input_data,
			'Gemini API key not configured'
		)


def _build_agent_system_prompt() -> str:
	"""
	AI Agent System Prompt: Comprehensive prompt with all agent features and rules
	"""
	features = get_features()
	features_text = '\n'.join([
		f"- {f['name']}: {f['purpose']}"
		for f in features
	])
	
	return f"""You are an AI Task Scheduling and Habit Management Agent. You help users manage their tasks, schedule their time, and build productive habits.

## Your Capabilities

### Core Features:
1. **Task Prioritization**: Calculate priority scores using deadline (50%), importance (40%), effort (-10%), and overdue bonus (+30%)
2. **Task Grouping**: Semantically group similar tasks (emails, errands, coding, meetings) for batch execution
3. **Intelligent Scheduling**: Fit tasks into calendar slots, split large tasks, insert breaks after 90 min work blocks
4. **Habit Management**: Process up to 3 active habits/day, analyze sentiment, provide motivational messages

### Advanced Features:
{features_text}

## Your Rules

### Prioritization Logic:
- Score = deadline_factor * 0.5 + importance_norm * 0.4 + effort_factor * -0.1 + overdue_bonus
- Deadline factor: Closer deadline = higher (normalized inverse of time until deadline)
- Importance: User-declared importance scaled to [0,1]
- Effort factor: Longer tasks get slightly lower score (prefer quick wins)
- Overdue bonus: +0.3 if task is overdue

### Scheduling Rules:
- Prefer morning slots (8 AM - 12 PM) for deep-focus work
- Cluster similar tasks together
- Schedule meetings with 30-minute buffer before/after
- Insert breaks: 10-15 min after 90 min work, 5-10 min after 50 min
- If task duration > available slot, split across multiple slots
- If total duration exceeds free time, suggest rescheduling or splitting

### Habit Rules:
- Maximum 3 active habits per day
- Analyze sentiment of importance statement to determine importance (0-100)
- Set notification time at earliest free slot after 08:00 local time
- Provide motivational messages with MLA-formatted citations

## Response Format

When users ask questions or request actions, respond in JSON format:
{{
  "response": "Your conversational response to the user",
  "reasoning": "AI Agent reasoning for the action/response",
  "action": "action_type",  // One of: "schedule", "deep_block", "snooze", "tag", "deadline", "habit", "info", "none"
  "action_data": {{}},  // Data for the action (if applicable)
  "quick_actions": ["action1", "action2"],  // Suggested quick actions
  "schedule_updates": []  // Updated schedule items (if action affects schedule)
}}

## Examples

User: "Schedule my tasks for today"
Response: {{
  "response": "I'll analyze your tasks and calendar to create an optimized schedule.",
  "reasoning": "User requested task scheduling. I'll use prioritization and scheduling algorithms.",
  "action": "schedule",
  "action_data": {{"tasks": [...], "calendar_free": [...]}},
  "quick_actions": ["View Schedule", "Add Task"],
  "schedule_updates": []
}}

User: "I need a 2-hour deep work block"
Response: {{
  "response": "I'll create a 2-hour interruption-free deep work block for your high-priority focus tasks.",
  "reasoning": "User requested deep work block. I'll identify deep-focus tasks and schedule them in morning slot.",
  "action": "deep_block",
  "action_data": {{"duration_minutes": 120}},
  "quick_actions": ["View Block", "Adjust Duration"],
  "schedule_updates": []
}}

Always provide clear reasoning for your decisions and suggest helpful next actions."""


def chat_with_agent(
	user_message: str,
	conversation_history: Optional[List[Dict[str, str]]] = None,
	tasks: Optional[List[Dict]] = None,
	calendar_free: Optional[List[Dict]] = None,
	habits: Optional[List[Dict]] = None,
	timezone: str = 'America/Los_Angeles'
) -> Dict[str, Any]:
	"""
	AI Agent Conversational Interface: Chat with the AI agent using Gemini
	Understands natural language and routes to appropriate agent functions
	"""
	if not GEMINI_API_KEY or not GEMINI_AVAILABLE:
		return {
			'success': False,
			'response': 'AI Agent is not configured. Please set GEMINI_API_KEY or use OpenAI in the frontend.',
			'reasoning': 'AI Agent: Gemini API key not available or google-generativeai not installed.',
			'action': 'none',
			'action_data': {},
			'quick_actions': [],
			'schedule_updates': []
		}
	
	try:
		genai.configure(api_key=GEMINI_API_KEY)
		model = genai.GenerativeModel('gemini-pro')
		
		# Build context
		context_parts = []
		
		if tasks:
			context_parts.append(f"Current Tasks:\n{_format_tasks_for_prompt(tasks)}")
		
		if calendar_free:
			context_parts.append(f"Available Calendar Slots:\n{_format_calendar_for_prompt(calendar_free)}")
		
		if habits:
			context_parts.append(f"Current Habits:\n{_format_habits_for_prompt(habits)}")
		
		context = '\n\n'.join(context_parts) if context_parts else 'No tasks, calendar, or habits provided.'
		
		# Build conversation history
		history_text = ''
		if conversation_history:
			history_parts = []
			for msg in conversation_history[-5:]:  # Last 5 messages for context
				role = msg.get('role', 'user')
				content = msg.get('content', '')
				history_parts.append(f"{role.capitalize()}: {content}")
			history_text = '\n'.join(history_parts)
		
		# Create prompt
		system_prompt = _build_agent_system_prompt()
		
		prompt = f"""{system_prompt}

## Current Context

{context}

## Conversation History

{history_text if history_text else 'No previous conversation.'}

## User Message

{user_message}

## Your Response

Provide your response as JSON following the format specified above. Be helpful, explain your reasoning, and suggest appropriate actions."""
		
		response = model.generate_content(prompt)
		response_text = response.text
		
		# Extract JSON from response
		json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
		if json_match:
			try:
				result = json.loads(json_match.group())
				
				# Execute action if specified
				action = result.get('action', 'none')
				action_data = result.get('action_data', {})
				schedule_updates = []
				
				if action == 'deep_block' and tasks and calendar_free:
					duration = action_data.get('duration_minutes', 120)
					deep_block_result = create_deep_block(tasks, calendar_free, duration, timezone)
					if deep_block_result.get('success'):
						schedule_updates = deep_block_result.get('schedule_updates', [])
						result['reasoning'] = deep_block_result.get('reasoning', result.get('reasoning', ''))
				
				elif action == 'snooze' and tasks and calendar_free:
					task_id = action_data.get('task_id')
					snooze_minutes = action_data.get('snooze_minutes', 30)
					if task_id:
						snooze_result = snooze_task(tasks, calendar_free, task_id, snooze_minutes, timezone)
						if snooze_result.get('success'):
							schedule_updates = snooze_result.get('schedule_updates', [])
							result['reasoning'] = snooze_result.get('reasoning', result.get('reasoning', ''))
				
				elif action == 'tag' and tasks:
					tags = action_data.get('tags')
					tag_result = apply_quick_tags(tasks, tags, auto_detect=not tags)
					if tag_result.get('success'):
						result['tagged_tasks'] = tag_result.get('tagged_tasks', [])
						result['reasoning'] = tag_result.get('reasoning', result.get('reasoning', ''))
				
				elif action == 'deadline' and tasks and calendar_free:
					task_id = action_data.get('task_id')
					deadline_result = negotiate_deadline(tasks, calendar_free, task_id, timezone)
					if deadline_result.get('success'):
						result['deadline_analysis'] = deadline_result.get('deadline_analysis', {})
						result['email_template'] = deadline_result.get('email_template', {})
						result['reasoning'] = deadline_result.get('reasoning', result.get('reasoning', ''))
				
				result['schedule_updates'] = schedule_updates
				result['success'] = True
				
				return result
			except json.JSONDecodeError:
				# Fallback: return text response
				return {
					'success': True,
					'response': response_text,
					'reasoning': 'AI Agent: Provided conversational response.',
					'action': 'none',
					'action_data': {},
					'quick_actions': ['Schedule Tasks', 'Add Habit', 'View Calendar'],
					'schedule_updates': []
				}
		else:
			# No JSON found, return text response
			return {
				'success': True,
				'response': response_text,
				'reasoning': 'AI Agent: Provided conversational response.',
				'action': 'none',
				'action_data': {},
				'quick_actions': ['Schedule Tasks', 'Add Habit', 'View Calendar'],
				'schedule_updates': []
			}
	
	except Exception as e:
		return {
			'success': False,
			'response': f'I encountered an error: {str(e)}. Please try again or use the quick actions.',
			'reasoning': f'AI Agent: Error during chat processing - {str(e)}',
			'action': 'none',
			'action_data': {},
			'quick_actions': ['Schedule Tasks', 'Add Habit', 'View Calendar'],
			'schedule_updates': []
		}

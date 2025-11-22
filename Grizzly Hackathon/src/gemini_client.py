"""AI Agent Core - Gemini Integration"""
from typing import Dict, List, Optional, Any
import json
import re
import google.generativeai as genai
from src.config import GEMINI_API_KEY
from src.scheduler import schedule_tasks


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
	if not GEMINI_API_KEY:
		return _fallback_scheduler(
			{'tasks': tasks, 'calendar_free': calendar_free, 'habits': habits, 'timezone': timezone},
			'GEMINI_API_KEY not set'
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

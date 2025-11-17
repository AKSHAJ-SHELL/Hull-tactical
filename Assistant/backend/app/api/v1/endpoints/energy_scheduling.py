from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime, time
import uuid
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class EnergyLevel(BaseModel):
	hour: int
	energy_score: float  # 0.0 to 1.0
	energy_type: str  # 'high', 'medium', 'low'
	optimal_task_types: List[str]

class TaskComplexity(BaseModel):
	task_id: str
	title: str
	description: str
	complexity_score: float  # 0.0 to 1.0
	task_type: str  # 'deep_work', 'light_task', 'meeting', 'admin'
	estimated_duration: int  # in minutes
	requires_focus: bool
	can_be_interrupted: bool
	deadline: Optional[datetime] = None
	priority: str  # 'low', 'medium', 'high', 'urgent'

class ScheduleOptimization(BaseModel):
	task_id: str
	suggested_time: datetime
	energy_match_score: float
	reasoning: str
	alternative_times: List[datetime]
	productivity_impact: float

class EnergyProfile(BaseModel):
	user_id: str
	profile_name: str
	energy_patterns: List[EnergyLevel]
	work_start_time: time
	work_end_time: time
	timezone: str
	created_at: datetime
	updated_at: datetime

class ProductivityMetrics(BaseModel):
	date: datetime
	total_tasks: int
	completed_tasks: int
	deep_work_hours: float
	light_task_hours: float
	meeting_hours: float
	productivity_score: float
	energy_efficiency: float

# Mock data for demonstration
mock_energy_patterns = [
	EnergyLevel(hour=6, energy_score=0.3, energy_type='low', optimal_task_types=['admin', 'light_task']),
	EnergyLevel(hour=7, energy_score=0.4, energy_type='low', optimal_task_types=['admin', 'light_task']),
	EnergyLevel(hour=8, energy_score=0.6, energy_type='medium', optimal_task_types=['light_task', 'meeting']),
	EnergyLevel(hour=9, energy_score=0.8, energy_type='high', optimal_task_types=['deep_work', 'meeting']),
	EnergyLevel(hour=10, energy_score=0.9, energy_type='high', optimal_task_types=['deep_work']),
	EnergyLevel(hour=11, energy_score=0.85, energy_type='high', optimal_task_types=['deep_work', 'meeting']),
	EnergyLevel(hour=12, energy_score=0.7, energy_type='medium', optimal_task_types=['light_task', 'meeting']),
	EnergyLevel(hour=13, energy_score=0.5, energy_type='low', optimal_task_types=['admin', 'light_task']),
	EnergyLevel(hour=14, energy_score=0.6, energy_type='medium', optimal_task_types=['light_task', 'meeting']),
	EnergyLevel(hour=15, energy_score=0.8, energy_type='high', optimal_task_types=['deep_work', 'meeting']),
	EnergyLevel(hour=16, energy_score=0.75, energy_type='high', optimal_task_types=['deep_work']),
	EnergyLevel(hour=17, energy_score=0.6, energy_type='medium', optimal_task_types=['light_task', 'meeting']),
	EnergyLevel(hour=18, energy_score=0.4, energy_type='low', optimal_task_types=['admin', 'light_task']),
	EnergyLevel(hour=19, energy_score=0.3, energy_type='low', optimal_task_types=['admin']),
]

mock_tasks = [
	TaskComplexity(
		task_id="task_1",
		title="Code Review",
		description="Review pull requests and provide feedback",
		complexity_score=0.8,
		task_type="deep_work",
		estimated_duration=60,
		requires_focus=True,
		can_be_interrupted=False,
		priority="high"
	),
	TaskComplexity(
		task_id="task_2",
		title="Team Standup",
		description="Daily team synchronization meeting",
		complexity_score=0.3,
		task_type="meeting",
		estimated_duration=30,
		requires_focus=False,
		can_be_interrupted=True,
		priority="medium"
	),
	TaskComplexity(
		task_id="task_3",
		title="Email Responses",
		description="Respond to client emails and inquiries",
		complexity_score=0.4,
		task_type="light_task",
		estimated_duration=45,
		requires_focus=False,
		can_be_interrupted=True,
		priority="medium"
	),
	TaskComplexity(
		task_id="task_4",
		title="System Architecture Design",
		description="Design new system architecture for scalability",
		complexity_score=0.9,
		task_type="deep_work",
		estimated_duration=120,
		requires_focus=True,
		can_be_interrupted=False,
		priority="high"
	),
	TaskComplexity(
		task_id="task_5",
		title="Update Documentation",
		description="Update API documentation and user guides",
		complexity_score=0.5,
		task_type="admin",
		estimated_duration=90,
		requires_focus=False,
		can_be_interrupted=True,
		priority="low"
	),
]

@router.get("/energy-profile", response_model=EnergyProfile)
async def get_energy_profile():
	"""Get user's energy profile"""
	try:
		profile = EnergyProfile(
			user_id="user_1",
			profile_name="Default Energy Profile",
			energy_patterns=mock_energy_patterns,
			work_start_time=time(9, 0),
			work_end_time=time(17, 0),
			timezone="America/New_York",
			created_at=datetime.now(),
			updated_at=datetime.now()
		)
		return profile
	except Exception as e:
		logger.error(f"Error fetching energy profile: {e}")
		raise HTTPException(status_code=500, detail="Error fetching energy profile")

@router.post("/optimize-schedule", response_model=List[ScheduleOptimization])
async def optimize_schedule(tasks: List[TaskComplexity]):
	"""Optimize task schedule based on energy levels"""
	try:
		optimizations = []
		
		for task in tasks:
			# Find optimal time slots based on task type and energy levels
			optimal_times = find_optimal_times(task, mock_energy_patterns)
			
			if optimal_times:
				best_time = optimal_times[0]
				energy_match_score = calculate_energy_match(task, best_time['energy_level'])
				
				optimization = ScheduleOptimization(
					task_id=task.task_id,
					suggested_time=best_time['datetime'],
					energy_match_score=energy_match_score,
					reasoning=generate_optimization_reasoning(task, best_time['energy_level']),
					alternative_times=[alt['datetime'] for alt in optimal_times[1:3]],  # Top 2 alternatives
					productivity_impact=calculate_productivity_impact(task, best_time['energy_level'])
				)
				optimizations.append(optimization)
		
		# Sort by energy match score (highest first)
		optimizations.sort(key=lambda x: x.energy_match_score, reverse=True)
		
		return optimizations
		
	except Exception as e:
		logger.error(f"Error optimizing schedule: {e}")
		raise HTTPException(status_code=500, detail="Error optimizing schedule")

@router.get("/tasks", response_model=List[TaskComplexity])
async def get_tasks():
	"""Get all tasks for scheduling optimization"""
	try:
		return mock_tasks
	except Exception as e:
		logger.error(f"Error fetching tasks: {e}")
		raise HTTPException(status_code=500, detail="Error fetching tasks")

@router.post("/analyze-task-complexity")
async def analyze_task_complexity(title: str, description: str):
	"""Analyze task complexity using AI"""
	try:
		# Simple keyword-based analysis (in production, use ML model)
		complexity_keywords = {
			'high': ['design', 'architecture', 'algorithm', 'optimize', 'refactor', 'debug', 'complex'],
			'medium': ['review', 'implement', 'update', 'modify', 'integrate', 'test'],
			'low': ['email', 'respond', 'update', 'document', 'organize', 'schedule']
		}
		
		text = f"{title} {description}".lower()
		
		complexity_score = 0.5  # Default medium
		task_type = "light_task"
		
		# Analyze complexity
		high_count = sum(1 for keyword in complexity_keywords['high'] if keyword in text)
		medium_count = sum(1 for keyword in complexity_keywords['medium'] if keyword in text)
		low_count = sum(1 for keyword in complexity_keywords['low'] if keyword in text)
		
		if high_count > medium_count and high_count > low_count:
			complexity_score = 0.8
			task_type = "deep_work"
		elif medium_count > low_count:
			complexity_score = 0.6
			task_type = "meeting" if 'meeting' in text else "light_task"
		else:
			complexity_score = 0.4
			task_type = "admin" if any(word in text for word in ['document', 'organize', 'schedule']) else "light_task"
		
		# Determine focus requirements
		requires_focus = complexity_score > 0.7 or 'focus' in text
		can_be_interrupted = complexity_score < 0.6 or 'meeting' in text
		
		# Estimate duration based on complexity
		estimated_duration = int(30 + (complexity_score * 90))  # 30-120 minutes
		
		return {
			"complexity_score": complexity_score,
			"task_type": task_type,
			"estimated_duration": estimated_duration,
			"requires_focus": requires_focus,
			"can_be_interrupted": can_be_interrupted,
			"analysis_confidence": 0.85
		}
		
	except Exception as e:
		logger.error(f"Error analyzing task complexity: {e}")
		raise HTTPException(status_code=500, detail="Error analyzing task complexity")

@router.get("/productivity-metrics", response_model=List[ProductivityMetrics])
async def get_productivity_metrics(days: int = 7):
	"""Get productivity metrics for the last N days"""
	try:
		metrics = []
		
		for i in range(days):
			date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
			date = date.replace(day=date.day - i)
			
			# Mock metrics (in production, calculate from actual data)
			metric = ProductivityMetrics(
				date=date,
				total_tasks=15 + (i * 2),
				completed_tasks=12 + (i * 2),
				deep_work_hours=4.5 + (i * 0.5),
				light_task_hours=3.0 + (i * 0.3),
				meeting_hours=2.0 + (i * 0.2),
				productivity_score=0.8 + (i * 0.02),
				energy_efficiency=0.75 + (i * 0.03)
			)
			metrics.append(metric)
		
		return metrics
		
	except Exception as e:
		logger.error(f"Error fetching productivity metrics: {e}")
		raise HTTPException(status_code=500, detail="Error fetching productivity metrics")

@router.post("/update-energy-profile")
async def update_energy_profile(profile: EnergyProfile):
	"""Update user's energy profile"""
	try:
		# In production, save to database
		logger.info(f"Updated energy profile for user {profile.user_id}")
		
		return {
			"message": "Energy profile updated successfully",
			"profile_id": profile.user_id,
			"updated_at": datetime.now()
		}
		
	except Exception as e:
		logger.error(f"Error updating energy profile: {e}")
		raise HTTPException(status_code=500, detail="Error updating energy profile")

@router.get("/energy-insights")
async def get_energy_insights():
	"""Get insights about energy patterns and recommendations"""
	try:
		# Analyze energy patterns
		high_energy_hours = [p.hour for p in mock_energy_patterns if p.energy_score > 0.8]
		low_energy_hours = [p.hour for p in mock_energy_patterns if p.energy_score < 0.5]
		
		insights = {
			"peak_energy_hours": high_energy_hours,
			"low_energy_hours": low_energy_hours,
			"recommendations": [
				"Schedule deep work tasks during peak energy hours (9-11 AM, 3-4 PM)",
				"Use low energy hours for administrative tasks and email responses",
				"Take breaks during energy dips to maintain productivity",
				"Consider adjusting work schedule to match natural energy patterns"
			],
			"optimal_deep_work_window": "9:00 AM - 11:00 AM",
			"optimal_meeting_window": "10:00 AM - 12:00 PM, 2:00 PM - 4:00 PM",
			"optimal_admin_window": "8:00 AM - 9:00 AM, 12:00 PM - 1:00 PM, 5:00 PM - 6:00 PM"
		}
		
		return insights
		
	except Exception as e:
		logger.error(f"Error fetching energy insights: {e}")
		raise HTTPException(status_code=500, detail="Error fetching energy insights")

def find_optimal_times(task: TaskComplexity, energy_patterns: List[EnergyLevel]) -> List[Dict]:
	"""Find optimal time slots for a task based on energy patterns"""
	optimal_times = []
	
	for pattern in energy_patterns:
		# Check if task type matches optimal task types for this energy level
		if task.task_type in pattern.optimal_task_types:
			# Create datetime for today at this hour
			today = datetime.now().replace(hour=pattern.hour, minute=0, second=0, microsecond=0)
			
			# Calculate match score
			match_score = pattern.energy_score * 0.7 + (1.0 if task.task_type in pattern.optimal_task_types else 0.0) * 0.3
			
			optimal_times.append({
				'datetime': today,
				'energy_level': pattern,
				'match_score': match_score
			})
	
	# Sort by match score (highest first)
	optimal_times.sort(key=lambda x: x['match_score'], reverse=True)
	
	return optimal_times

def calculate_energy_match(task: TaskComplexity, energy_level: EnergyLevel) -> float:
	"""Calculate how well a task matches an energy level"""
	base_match = energy_level.energy_score
	
	# Adjust based on task requirements
	if task.requires_focus and energy_level.energy_type == 'high':
		base_match += 0.2
	elif task.requires_focus and energy_level.energy_type == 'low':
		base_match -= 0.3
	
	if task.can_be_interrupted and energy_level.energy_type == 'medium':
		base_match += 0.1
	
	return min(max(base_match, 0.0), 1.0)

def generate_optimization_reasoning(task: TaskComplexity, energy_level: EnergyLevel) -> str:
	"""Generate human-readable reasoning for schedule optimization"""
	reasons = []
	
	if energy_level.energy_type == 'high':
		reasons.append("High energy period - ideal for focused work")
	elif energy_level.energy_type == 'medium':
		reasons.append("Moderate energy - good for meetings and light tasks")
	else:
		reasons.append("Low energy period - suitable for administrative tasks")
	
	if task.task_type in energy_level.optimal_task_types:
		reasons.append(f"Task type '{task.task_type}' matches optimal energy pattern")
	
	if task.requires_focus and energy_level.energy_score > 0.8:
		reasons.append("High focus requirement matches high energy level")
	
	return "; ".join(reasons)

def calculate_productivity_impact(task: TaskComplexity, energy_level: EnergyLevel) -> float:
	"""Calculate expected productivity impact of scheduling task at this time"""
	base_impact = energy_level.energy_score
	
	# Adjust based on task complexity
	if task.complexity_score > 0.7 and energy_level.energy_type == 'high':
		base_impact += 0.2
	elif task.complexity_score < 0.5 and energy_level.energy_type == 'low':
		base_impact += 0.1
	
	return min(max(base_impact, 0.0), 1.0)

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime, timedelta
import uuid
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class Meeting(BaseModel):
	id: str
	title: str
	description: str
	start_time: datetime
	end_time: datetime
	attendees: List[str]
	location: Optional[str] = None
	meeting_type: str  # 'internal', 'external', 'client', 'team'
	priority: str  # 'low', 'medium', 'high', 'urgent'
	organizer: str
	status: str  # 'scheduled', 'confirmed', 'cancelled', 'completed'
	recurring: bool = False
	recurring_pattern: Optional[str] = None

class Conflict(BaseModel):
	id: str
	conflict_type: str  # 'overlap', 'double_booking', 'travel_time', 'resource_conflict'
	meeting_ids: List[str]
	severity: str  # 'low', 'medium', 'high', 'critical'
	description: str
	detected_at: datetime
	resolution_status: str  # 'pending', 'resolved', 'ignored'
	resolution_suggestions: List[str]

class ResolutionSuggestion(BaseModel):
	id: str
	conflict_id: str
	suggestion_type: str  # 'reschedule', 'shorten', 'merge', 'cancel', 'virtual'
	description: str
	impact_score: float  # 0.0 to 1.0 (higher = better)
	affected_meetings: List[str]
	new_times: Optional[List[datetime]] = None
	reasoning: str

class ScheduleBlock(BaseModel):
	start_time: datetime
	end_time: datetime
	block_type: str  # 'meeting', 'focus_time', 'break', 'travel'
	title: str
	description: Optional[str] = None
	attendees: Optional[List[str]] = None

# Mock data for demonstration
mock_meetings = [
	Meeting(
		id="meeting_1",
		title="Team Standup",
		description="Daily team synchronization",
		start_time=datetime.now().replace(hour=9, minute=0, second=0, microsecond=0),
		end_time=datetime.now().replace(hour=9, minute=30, second=0, microsecond=0),
		attendees=["user1", "user2", "user3"],
		meeting_type="internal",
		priority="medium",
		organizer="user1",
		status="scheduled"
	),
	Meeting(
		id="meeting_2",
		title="Client Presentation",
		description="Present quarterly results to client",
		start_time=datetime.now().replace(hour=10, minute=0, second=0, microsecond=0),
		end_time=datetime.now().replace(hour=11, minute=0, second=0, microsecond=0),
		attendees=["user1", "client1", "client2"],
		meeting_type="external",
		priority="high",
		organizer="user1",
		status="scheduled"
	),
	Meeting(
		id="meeting_3",
		title="Project Review",
		description="Review project progress and blockers",
		start_time=datetime.now().replace(hour=10, minute=30, second=0, microsecond=0),
		end_time=datetime.now().replace(hour=11, minute=30, second=0, microsecond=0),
		attendees=["user1", "user4", "user5"],
		meeting_type="internal",
		priority="high",
		organizer="user4",
		status="scheduled"
	),
	Meeting(
		id="meeting_4",
		title="Lunch Meeting",
		description="Business lunch with potential partner",
		start_time=datetime.now().replace(hour=12, minute=0, second=0, microsecond=0),
		end_time=datetime.now().replace(hour=13, minute=30, second=0, microsecond=0),
		attendees=["user1", "partner1"],
		meeting_type="external",
		priority="medium",
		organizer="user1",
		status="scheduled"
	),
	Meeting(
		id="meeting_5",
		title="Code Review Session",
		description="Review pull requests and provide feedback",
		start_time=datetime.now().replace(hour=14, minute=0, second=0, microsecond=0),
		end_time=datetime.now().replace(hour=15, minute=0, second=0, microsecond=0),
		attendees=["user1", "user2", "user6"],
		meeting_type="internal",
		priority="medium",
		organizer="user2",
		status="scheduled"
	),
]

mock_conflicts: List[Conflict] = []

@router.get("/meetings", response_model=List[Meeting])
async def get_meetings():
	"""Get all meetings"""
	try:
		return mock_meetings
	except Exception as e:
		logger.error(f"Error fetching meetings: {e}")
		raise HTTPException(status_code=500, detail="Error fetching meetings")

@router.post("/detect-conflicts")
async def detect_conflicts():
	"""Detect scheduling conflicts in meetings"""
	try:
		conflicts = []
		
		# Sort meetings by start time
		sorted_meetings = sorted(mock_meetings, key=lambda m: m.start_time)
		
		# Check for overlaps
		for i in range(len(sorted_meetings)):
			for j in range(i + 1, len(sorted_meetings)):
				meeting1 = sorted_meetings[i]
				meeting2 = sorted_meetings[j]
				
				# Check if meetings overlap
				if meeting1.end_time > meeting2.start_time and meeting1.start_time < meeting2.end_time:
					# Check if same attendee
					common_attendees = set(meeting1.attendees) & set(meeting2.attendees)
					
					if common_attendees:
						conflict = Conflict(
							id=str(uuid.uuid4()),
							conflict_type="overlap",
							meeting_ids=[meeting1.id, meeting2.id],
							severity=calculate_conflict_severity(meeting1, meeting2),
							description=f"Meeting overlap detected between '{meeting1.title}' and '{meeting2.title}'",
							detected_at=datetime.now(),
							resolution_status="pending",
							resolution_suggestions=[]
						)
						conflicts.append(conflict)
		
		# Update global conflicts list
		global mock_conflicts
		mock_conflicts = conflicts
		
		logger.info(f"Detected {len(conflicts)} conflicts")
		
		return {
			"conflicts_detected": len(conflicts),
			"conflicts": conflicts,
			"message": f"Found {len(conflicts)} scheduling conflicts"
		}
		
	except Exception as e:
		logger.error(f"Error detecting conflicts: {e}")
		raise HTTPException(status_code=500, detail="Error detecting conflicts")

@router.get("/conflicts", response_model=List[Conflict])
async def get_conflicts():
	"""Get all detected conflicts"""
	try:
		return mock_conflicts
	except Exception as e:
		logger.error(f"Error fetching conflicts: {e}")
		raise HTTPException(status_code=500, detail="Error fetching conflicts")

@router.post("/resolve-conflict/{conflict_id}")
async def resolve_conflict(conflict_id: str, resolution_type: str, new_times: Optional[List[datetime]] = None):
	"""Resolve a specific conflict"""
	try:
		conflict = next((c for c in mock_conflicts if c.id == conflict_id), None)
		if not conflict:
			raise HTTPException(status_code=404, detail="Conflict not found")
		
		# Apply resolution based on type
		if resolution_type == "reschedule":
			if new_times and len(new_times) >= len(conflict.meeting_ids):
				# Update meeting times
				for i, meeting_id in enumerate(conflict.meeting_ids):
					meeting = next((m for m in mock_meetings if m.id == meeting_id), None)
					if meeting and i < len(new_times):
						# Calculate duration
						duration = meeting.end_time - meeting.start_time
						meeting.start_time = new_times[i]
						meeting.end_time = new_times[i] + duration
		
		elif resolution_type == "shorten":
			# Shorten meetings to avoid overlap
			for meeting_id in conflict.meeting_ids:
				meeting = next((m for m in mock_meetings if m.id == meeting_id), None)
				if meeting:
					# Reduce meeting duration by 15 minutes
					meeting.end_time = meeting.end_time - timedelta(minutes=15)
		
		elif resolution_type == "cancel":
			# Cancel one of the meetings (lowest priority)
			meetings_in_conflict = [m for m in mock_meetings if m.id in conflict.meeting_ids]
			if meetings_in_conflict:
				lowest_priority_meeting = min(meetings_in_conflict, key=lambda m: priority_to_score(m.priority))
				lowest_priority_meeting.status = "cancelled"
		
		# Update conflict status
		conflict.resolution_status = "resolved"
		
		logger.info(f"Resolved conflict {conflict_id} using {resolution_type}")
		
		return {
			"message": f"Conflict resolved using {resolution_type}",
			"conflict_id": conflict_id,
			"resolution_type": resolution_type
		}
		
	except Exception as e:
		logger.error(f"Error resolving conflict: {e}")
		raise HTTPException(status_code=500, detail="Error resolving conflict")

@router.get("/conflict/{conflict_id}/suggestions", response_model=List[ResolutionSuggestion])
async def get_resolution_suggestions(conflict_id: str):
	"""Get resolution suggestions for a specific conflict"""
	try:
		conflict = next((c for c in mock_conflicts if c.id == conflict_id), None)
		if not conflict:
			raise HTTPException(status_code=404, detail="Conflict not found")
		
		suggestions = []
		
		# Get meetings involved in conflict
		meetings_in_conflict = [m for m in mock_meetings if m.id in conflict.meeting_ids]
		
		if len(meetings_in_conflict) >= 2:
			meeting1, meeting2 = meetings_in_conflict[0], meetings_in_conflict[1]
			
			# Suggestion 1: Reschedule one meeting
			suggestions.append(ResolutionSuggestion(
				id=str(uuid.uuid4()),
				conflict_id=conflict_id,
				suggestion_type="reschedule",
				description=f"Reschedule '{meeting2.title}' to avoid overlap",
				impact_score=0.8,
				affected_meetings=[meeting2.id],
				new_times=[meeting1.end_time + timedelta(minutes=15)],
				reasoning="Minimal disruption by moving the second meeting after the first"
			))
			
			# Suggestion 2: Shorten both meetings
			suggestions.append(ResolutionSuggestion(
				id=str(uuid.uuid4()),
				conflict_id=conflict_id,
				suggestion_type="shorten",
				description="Shorten both meetings by 15 minutes",
				impact_score=0.6,
				affected_meetings=conflict.meeting_ids,
				reasoning="Reduces overlap while maintaining meeting objectives"
			))
			
			# Suggestion 3: Cancel lower priority meeting
			lower_priority_meeting = min(meetings_in_conflict, key=lambda m: priority_to_score(m.priority))
			suggestions.append(ResolutionSuggestion(
				id=str(uuid.uuid4()),
				conflict_id=conflict_id,
				suggestion_type="cancel",
				description=f"Cancel '{lower_priority_meeting.title}' (lower priority)",
				impact_score=0.4,
				affected_meetings=[lower_priority_meeting.id],
				reasoning="Eliminates conflict by removing lower priority meeting"
			))
			
			# Suggestion 4: Merge meetings if similar purpose
			if meeting1.meeting_type == meeting2.meeting_type:
				suggestions.append(ResolutionSuggestion(
					id=str(uuid.uuid4()),
					conflict_id=conflict_id,
					suggestion_type="merge",
					description=f"Merge '{meeting1.title}' and '{meeting2.title}' into single meeting",
					impact_score=0.7,
					affected_meetings=conflict.meeting_ids,
					new_times=[meeting1.start_time],
					reasoning="Combines similar meetings to reduce scheduling conflicts"
				))
		
		# Sort by impact score (highest first)
		suggestions.sort(key=lambda x: x.impact_score, reverse=True)
		
		return suggestions
		
	except Exception as e:
		logger.error(f"Error generating resolution suggestions: {e}")
		raise HTTPException(status_code=500, detail="Error generating resolution suggestions")

@router.get("/schedule-blocks", response_model=List[ScheduleBlock])
async def get_schedule_blocks():
	"""Get schedule blocks for visualization"""
	try:
		blocks = []
		
		for meeting in mock_meetings:
			if meeting.status == "scheduled":
				blocks.append(ScheduleBlock(
					start_time=meeting.start_time,
					end_time=meeting.end_time,
					block_type="meeting",
					title=meeting.title,
					description=meeting.description,
					attendees=meeting.attendees
				))
		
		# Add focus time blocks
		focus_times = [
			ScheduleBlock(
				start_time=datetime.now().replace(hour=9, minute=30, second=0, microsecond=0),
				end_time=datetime.now().replace(hour=10, minute=0, second=0, microsecond=0),
				block_type="focus_time",
				title="Deep Work",
				description="Focused work session"
			),
			ScheduleBlock(
				start_time=datetime.now().replace(hour=15, minute=0, second=0, microsecond=0),
				end_time=datetime.now().replace(hour=16, minute=0, second=0, microsecond=0),
				block_type="focus_time",
				title="Code Development",
				description="Development work"
			)
		]
		
		blocks.extend(focus_times)
		
		# Sort by start time
		blocks.sort(key=lambda b: b.start_time)
		
		return blocks
		
	except Exception as e:
		logger.error(f"Error fetching schedule blocks: {e}")
		raise HTTPException(status_code=500, detail="Error fetching schedule blocks")

@router.post("/add-meeting")
async def add_meeting(meeting: Meeting):
	"""Add a new meeting"""
	try:
		meeting.id = str(uuid.uuid4())
		mock_meetings.append(meeting)
		
		# Automatically detect conflicts after adding
		await detect_conflicts()
		
		logger.info(f"Added meeting: {meeting.title}")
		
		return {
			"message": "Meeting added successfully",
			"meeting_id": meeting.id,
			"conflicts_detected": len(mock_conflicts)
		}
		
	except Exception as e:
		logger.error(f"Error adding meeting: {e}")
		raise HTTPException(status_code=500, detail="Error adding meeting")

@router.get("/analytics/conflict-stats")
async def get_conflict_analytics():
	"""Get conflict resolution analytics"""
	try:
		total_conflicts = len(mock_conflicts)
		resolved_conflicts = len([c for c in mock_conflicts if c.resolution_status == "resolved"])
		pending_conflicts = len([c for c in mock_conflicts if c.resolution_status == "pending"])
		
		# Conflict types distribution
		conflict_types = {}
		for conflict in mock_conflicts:
			conflict_types[conflict.conflict_type] = conflict_types.get(conflict.conflict_type, 0) + 1
		
		# Severity distribution
		severity_distribution = {}
		for conflict in mock_conflicts:
			severity_distribution[conflict.severity] = severity_distribution.get(conflict.severity, 0) + 1
		
		return {
			"total_conflicts": total_conflicts,
			"resolved_conflicts": resolved_conflicts,
			"pending_conflicts": pending_conflicts,
			"resolution_rate": (resolved_conflicts / total_conflicts * 100) if total_conflicts > 0 else 0,
			"conflict_types": conflict_types,
			"severity_distribution": severity_distribution,
			"average_resolution_time": "2.5 hours"  # Mock data
		}
		
	except Exception as e:
		logger.error(f"Error fetching conflict analytics: {e}")
		raise HTTPException(status_code=500, detail="Error fetching conflict analytics")

def calculate_conflict_severity(meeting1: Meeting, meeting2: Meeting) -> str:
	"""Calculate conflict severity based on meeting properties"""
	# Check priorities
	priority1_score = priority_to_score(meeting1.priority)
	priority2_score = priority_to_score(meeting2.priority)
	
	# Check meeting types
	external_meetings = sum(1 for m in [meeting1, meeting2] if m.meeting_type == "external")
	
	# Calculate severity
	if external_meetings > 0 or (priority1_score >= 3 and priority2_score >= 3):
		return "critical"
	elif priority1_score >= 2 or priority2_score >= 2:
		return "high"
	elif priority1_score >= 1 or priority2_score >= 1:
		return "medium"
	else:
		return "low"

def priority_to_score(priority: str) -> int:
	"""Convert priority string to numeric score"""
	priority_map = {
		"low": 0,
		"medium": 1,
		"high": 2,
		"urgent": 3
	}
	return priority_map.get(priority, 0)

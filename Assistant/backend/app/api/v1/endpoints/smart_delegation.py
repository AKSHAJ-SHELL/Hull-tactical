from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime
import uuid
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class TeamMember(BaseModel):
	id: str
	name: str
	email: str
	role: str
	skills: List[str]
	workload: float  # 0.0 to 1.0
	availability: str  # 'available', 'busy', 'unavailable'
	timezone: str
	preferred_working_hours: Dict[str, str]  # {'start': '09:00', 'end': '17:00'}
	performance_score: float  # 0.0 to 1.0
	last_active: datetime
	projects: List[str]

class DelegationSuggestion(BaseModel):
	task_id: str
	suggested_member: TeamMember
	confidence_score: float  # 0.0 to 1.0
	reasoning: str
	estimated_completion_time: str
	workload_impact: float
	skill_match_score: float
	availability_score: float

class DelegationRequest(BaseModel):
	task_id: str
	task_title: str
	task_description: str
	required_skills: List[str]
	priority: str  # 'low', 'medium', 'high', 'urgent'
	estimated_duration: int  # in hours
	deadline: Optional[datetime] = None
	preferred_timezone: Optional[str] = None
	exclude_members: Optional[List[str]] = None

class DelegationHistory(BaseModel):
	id: str
	task_id: str
	delegated_to: str
	delegated_by: str
	delegated_at: datetime
	status: str  # 'pending', 'accepted', 'rejected', 'completed'
	feedback: Optional[str] = None
	completion_time: Optional[datetime] = None

# Mock data for demonstration
mock_team_members = [
	TeamMember(
		id="member_1",
		name="Sarah Johnson",
		email="sarah.johnson@company.com",
		role="Senior Developer",
		skills=["Python", "React", "AWS", "Machine Learning", "API Development"],
		workload=0.3,
		availability="available",
		timezone="America/New_York",
		preferred_working_hours={"start": "09:00", "end": "17:00"},
		performance_score=0.92,
		last_active=datetime.now(),
		projects=["AI Secretary", "Data Pipeline"]
	),
	TeamMember(
		id="member_2",
		name="Mike Chen",
		email="mike.chen@company.com",
		role="Frontend Developer",
		skills=["React", "TypeScript", "Next.js", "UI/UX", "TailwindCSS"],
		workload=0.7,
		availability="busy",
		timezone="America/Los_Angeles",
		preferred_working_hours={"start": "10:00", "end": "18:00"},
		performance_score=0.88,
		last_active=datetime.now(),
		projects=["AI Secretary", "Mobile App"]
	),
	TeamMember(
		id="member_3",
		name="Emily Rodriguez",
		email="emily.rodriguez@company.com",
		role="DevOps Engineer",
		skills=["Docker", "Kubernetes", "AWS", "CI/CD", "Monitoring"],
		workload=0.4,
		availability="available",
		timezone="Europe/London",
		preferred_working_hours={"start": "08:00", "end": "16:00"},
		performance_score=0.95,
		last_active=datetime.now(),
		projects=["Infrastructure", "AI Secretary"]
	),
	TeamMember(
		id="member_4",
		name="David Kim",
		email="david.kim@company.com",
		role="Data Scientist",
		skills=["Python", "Machine Learning", "Data Analysis", "SQL", "Statistics"],
		workload=0.6,
		availability="available",
		timezone="Asia/Tokyo",
		preferred_working_hours={"start": "09:00", "end": "17:00"},
		performance_score=0.89,
		last_active=datetime.now(),
		projects=["ML Models", "Analytics"]
	),
	TeamMember(
		id="member_5",
		name="Lisa Thompson",
		email="lisa.thompson@company.com",
		role="Product Manager",
		skills=["Project Management", "Agile", "User Research", "Strategy", "Communication"],
		workload=0.5,
		availability="available",
		timezone="America/New_York",
		preferred_working_hours={"start": "09:00", "end": "17:00"},
		performance_score=0.91,
		last_active=datetime.now(),
		projects=["AI Secretary", "Product Roadmap"]
	)
]

delegation_history: List[DelegationHistory] = []

@router.get("/team-members", response_model=List[TeamMember])
async def get_team_members():
	"""Get all team members"""
	try:
		return mock_team_members
	except Exception as e:
		logger.error(f"Error fetching team members: {e}")
		raise HTTPException(status_code=500, detail="Error fetching team members")

@router.post("/suggest-delegation", response_model=List[DelegationSuggestion])
async def suggest_delegation(request: DelegationRequest):
	"""Suggest team members for task delegation"""
	try:
		suggestions = []
		
		for member in mock_team_members:
			# Skip excluded members
			if request.exclude_members and member.id in request.exclude_members:
				continue
			
			# Calculate skill match score
			skill_match_score = calculate_skill_match(member.skills, request.required_skills)
			
			# Calculate availability score
			availability_score = calculate_availability_score(member, request)
			
			# Calculate workload impact
			workload_impact = calculate_workload_impact(member, request)
			
			# Calculate overall confidence score
			confidence_score = (
				skill_match_score * 0.4 +
				availability_score * 0.3 +
				(1 - workload_impact) * 0.2 +
				member.performance_score * 0.1
			)
			
			# Generate reasoning
			reasoning = generate_reasoning(member, request, skill_match_score, availability_score, workload_impact)
			
			# Estimate completion time
			estimated_completion_time = estimate_completion_time(member, request)
			
			suggestion = DelegationSuggestion(
				task_id=request.task_id,
				suggested_member=member,
				confidence_score=confidence_score,
				reasoning=reasoning,
				estimated_completion_time=estimated_completion_time,
				workload_impact=workload_impact,
				skill_match_score=skill_match_score,
				availability_score=availability_score
			)
			
			suggestions.append(suggestion)
		
		# Sort by confidence score (highest first)
		suggestions.sort(key=lambda x: x.confidence_score, reverse=True)
		
		# Return top 3 suggestions
		return suggestions[:3]
		
	except Exception as e:
		logger.error(f"Error generating delegation suggestions: {e}")
		raise HTTPException(status_code=500, detail="Error generating delegation suggestions")

@router.post("/delegate-task")
async def delegate_task(task_id: str, member_id: str, delegated_by: str):
	"""Delegate a task to a team member"""
	try:
		# Find the member
		member = next((m for m in mock_team_members if m.id == member_id), None)
		if not member:
			raise HTTPException(status_code=404, detail="Team member not found")
		
		# Create delegation record
		delegation = DelegationHistory(
			id=str(uuid.uuid4()),
			task_id=task_id,
			delegated_to=member_id,
			delegated_by=delegated_by,
			delegated_at=datetime.now(),
			status="pending"
		)
		
		delegation_history.append(delegation)
		
		logger.info(f"Task {task_id} delegated to {member.name}")
		
		return {
			"message": f"Task successfully delegated to {member.name}",
			"delegation_id": delegation.id,
			"member": member.name,
			"status": "pending"
		}
		
	except Exception as e:
		logger.error(f"Error delegating task: {e}")
		raise HTTPException(status_code=500, detail="Error delegating task")

@router.get("/delegation-history", response_model=List[DelegationHistory])
async def get_delegation_history():
	"""Get delegation history"""
	try:
		return delegation_history
	except Exception as e:
		logger.error(f"Error fetching delegation history: {e}")
		raise HTTPException(status_code=500, detail="Error fetching delegation history")

@router.patch("/delegation/{delegation_id}/status")
async def update_delegation_status(delegation_id: str, status: str, feedback: Optional[str] = None):
	"""Update delegation status"""
	try:
		delegation = next((d for d in delegation_history if d.id == delegation_id), None)
		if not delegation:
			raise HTTPException(status_code=404, detail="Delegation not found")
		
		delegation.status = status
		if feedback:
			delegation.feedback = feedback
		if status == "completed":
			delegation.completion_time = datetime.now()
		
		logger.info(f"Delegation {delegation_id} status updated to {status}")
		
		return {
			"message": f"Delegation status updated to {status}",
			"delegation_id": delegation_id,
			"status": status
		}
		
	except Exception as e:
		logger.error(f"Error updating delegation status: {e}")
		raise HTTPException(status_code=500, detail="Error updating delegation status")

@router.get("/member/{member_id}/workload")
async def get_member_workload(member_id: str):
	"""Get member's current workload"""
	try:
		member = next((m for m in mock_team_members if m.id == member_id), None)
		if not member:
			raise HTTPException(status_code=404, detail="Team member not found")
		
		# Calculate current tasks
		current_tasks = len([d for d in delegation_history if d.delegated_to == member_id and d.status in ["pending", "accepted"]])
		
		return {
			"member_id": member_id,
			"member_name": member.name,
			"workload_percentage": member.workload * 100,
			"current_tasks": current_tasks,
			"availability": member.availability,
			"performance_score": member.performance_score
		}
		
	except Exception as e:
		logger.error(f"Error fetching member workload: {e}")
		raise HTTPException(status_code=500, detail="Error fetching member workload")

def calculate_skill_match(member_skills: List[str], required_skills: List[str]) -> float:
	"""Calculate skill match score between member and required skills"""
	if not required_skills:
		return 1.0
	
	matched_skills = len(set(member_skills) & set(required_skills))
	return matched_skills / len(required_skills)

def calculate_availability_score(member: TeamMember, request: DelegationRequest) -> float:
	"""Calculate availability score for delegation"""
	base_score = 1.0 if member.availability == "available" else 0.5 if member.availability == "busy" else 0.0
	
	# Adjust based on workload
	workload_factor = 1.0 - member.workload
	
	# Adjust based on timezone if specified
	timezone_factor = 1.0
	if request.preferred_timezone and request.preferred_timezone != member.timezone:
		timezone_factor = 0.8
	
	return base_score * workload_factor * timezone_factor

def calculate_workload_impact(member: TeamMember, request: DelegationRequest) -> float:
	"""Calculate workload impact of delegating this task"""
	# Estimate task complexity based on duration
	task_complexity = min(request.estimated_duration / 40.0, 1.0)  # Normalize to 40 hours max
	
	# Current workload + task complexity
	new_workload = member.workload + task_complexity
	
	# Return impact (0.0 = no impact, 1.0 = overloaded)
	return min(new_workload, 1.0)

def generate_reasoning(member: TeamMember, request: DelegationRequest, skill_match: float, availability: float, workload_impact: float) -> str:
	"""Generate human-readable reasoning for delegation suggestion"""
	reasons = []
	
	if skill_match >= 0.8:
		reasons.append(f"Excellent skill match ({skill_match:.0%})")
	elif skill_match >= 0.6:
		reasons.append(f"Good skill match ({skill_match:.0%})")
	
	if availability >= 0.8:
		reasons.append("Highly available")
	elif availability >= 0.6:
		reasons.append("Moderately available")
	
	if workload_impact <= 0.3:
		reasons.append("Low workload impact")
	elif workload_impact <= 0.6:
		reasons.append("Moderate workload impact")
	
	if member.performance_score >= 0.9:
		reasons.append("High performer")
	elif member.performance_score >= 0.8:
		reasons.append("Good performer")
	
	return "; ".join(reasons) if reasons else "Suitable for delegation"

def estimate_completion_time(member: TeamMember, request: DelegationRequest) -> str:
	"""Estimate completion time based on member's performance and task duration"""
	# Base completion time
	base_hours = request.estimated_duration
	
	# Adjust based on performance score
	performance_factor = 1.0 - (member.performance_score - 0.8) * 0.5  # High performers complete faster
	
	# Adjust based on workload
	workload_factor = 1.0 + member.workload * 0.5  # Higher workload = slower completion
	
	estimated_hours = base_hours * performance_factor * workload_factor
	
	if estimated_hours <= 1:
		return "Less than 1 hour"
	elif estimated_hours <= 4:
		return f"{estimated_hours:.1f} hours"
	elif estimated_hours <= 24:
		return f"{estimated_hours/8:.1f} days"
	else:
		return f"{estimated_hours/8:.1f} days"

@router.get("/analytics/delegation-stats")
async def get_delegation_analytics():
	"""Get delegation analytics and statistics"""
	try:
		total_delegations = len(delegation_history)
		completed_delegations = len([d for d in delegation_history if d.status == "completed"])
		pending_delegations = len([d for d in delegation_history if d.status == "pending"])
		rejected_delegations = len([d for d in delegation_history if d.status == "rejected"])
		
		# Calculate success rate
		success_rate = (completed_delegations / total_delegations * 100) if total_delegations > 0 else 0
		
		# Most delegated member
		member_delegation_counts = {}
		for delegation in delegation_history:
			member_delegation_counts[delegation.delegated_to] = member_delegation_counts.get(delegation.delegated_to, 0) + 1
		
		most_delegated_member = max(member_delegation_counts.items(), key=lambda x: x[1]) if member_delegation_counts else None
		
		return {
			"total_delegations": total_delegations,
			"completed_delegations": completed_delegations,
			"pending_delegations": pending_delegations,
			"rejected_delegations": rejected_delegations,
			"success_rate": round(success_rate, 2),
			"most_delegated_member": {
				"member_id": most_delegated_member[0] if most_delegated_member else None,
				"delegation_count": most_delegated_member[1] if most_delegated_member else 0
			},
			"team_utilization": sum(member.workload for member in mock_team_members) / len(mock_team_members) * 100
		}
		
	except Exception as e:
		logger.error(f"Error fetching delegation analytics: {e}")
		raise HTTPException(status_code=500, detail="Error fetching delegation analytics")

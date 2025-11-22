from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class TaskAnalysisRequest(BaseModel):
	title: str
	description: str
	category: str

class TaskAnalysisResponse(BaseModel):
	importance: int
	priority: str
	estimated_duration: int
	tags: List[str]
	reasoning: str

@router.get("/")
async def get_ml_models():
	"""Get ML models"""
	return {"models": ["summarization", "urgency_classifier", "schedule_optimizer"]}

@router.post("/predict")
async def predict():
	"""Make ML prediction"""
	return {"prediction": "result"}

@router.post("/analyze-task", response_model=TaskAnalysisResponse)
async def analyze_task(request: TaskAnalysisRequest):
	"""Analyze task content and provide AI suggestions"""
	try:
		# Simple keyword-based analysis (can be enhanced with actual ML models)
		title = request.title.lower()
		description = request.description.lower()
		
		# Analyze urgency keywords
		urgency_keywords = {
			'urgent': 9, 'asap': 9, 'immediately': 9, 'critical': 8,
			'important': 7, 'deadline': 7, 'priority': 6, 'soon': 5
		}
		
		importance = 5  # Default
		for keyword, score in urgency_keywords.items():
			if keyword in title or keyword in description:
				importance = max(importance, score)
		
		# Determine priority level
		if importance >= 8:
			priority = 'urgent'
		elif importance >= 6:
			priority = 'high'
		elif importance >= 4:
			priority = 'medium'
		else:
			priority = 'low'
		
		# Estimate duration based on keywords
		duration_keywords = {
			'quick': 15, 'brief': 15, 'short': 20,
			'detailed': 120, 'comprehensive': 180, 'thorough': 90,
			'meeting': 60, 'call': 30, 'email': 10
		}
		
		estimated_duration = 30  # Default
		for keyword, duration in duration_keywords.items():
			if keyword in title or keyword in description:
				estimated_duration = duration
				break
		
		# Extract suggested tags
		tag_keywords = [
			'meeting', 'email', 'call', 'review', 'create', 'update', 
			'fix', 'research', 'analysis', 'report', 'presentation'
		]
		
		suggested_tags = []
		for keyword in tag_keywords:
			if keyword in title or keyword in description:
				suggested_tags.append(keyword)
		
		# Generate reasoning
		reasoning = f"Based on analysis of '{request.title}', I suggest {priority} priority with {estimated_duration} minutes duration. "
		if suggested_tags:
			reasoning += f"Detected keywords: {', '.join(suggested_tags[:3])}. "
		reasoning += f"Importance score: {importance}/10 based on urgency indicators."
		
		return TaskAnalysisResponse(
			importance=importance,
			priority=priority,
			estimated_duration=estimated_duration,
			tags=suggested_tags,
			reasoning=reasoning
		)
		
	except Exception as e:
		logger.error(f"Error analyzing task: {e}")
		raise HTTPException(status_code=500, detail="Error analyzing task")

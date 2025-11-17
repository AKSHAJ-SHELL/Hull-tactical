from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import logging

from app.core.database import get_db
from app.models.task import Task
from app.models.user import User
from pydantic import BaseModel

logger = logging.getLogger(__name__)

router = APIRouter()

class TaskCreate(BaseModel):
	title: str
	description: Optional[str] = ""
	importance: int = 5
	due_date: Optional[str] = None
	estimated_duration: int = 30
	tags: List[str] = []
	category: str = "work"
	priority: str = "medium"
	user_id: str = "1"
	status: str = "pending"

class TaskResponse(BaseModel):
	id: str
	title: str
	description: str
	importance: int
	due_date: Optional[str]
	estimated_duration: int
	tags: List[str]
	category: str
	priority: str
	status: str
	created_at: str
	updated_at: str

	class Config:
		from_attributes = True

class TaskUpdate(BaseModel):
	title: Optional[str] = None
	description: Optional[str] = None
	importance: Optional[int] = None
	due_date: Optional[str] = None
	estimated_duration: Optional[int] = None
	tags: Optional[List[str]] = None
	category: Optional[str] = None
	priority: Optional[str] = None
	status: Optional[str] = None

@router.get("/", response_model=List[TaskResponse])
async def get_tasks(
	user_id: Optional[str] = None,
	status: Optional[str] = None,
	priority: Optional[str] = None,
	category: Optional[str] = None,
	db: Session = Depends(get_db)
):
	"""Get all tasks with optional filtering"""
	try:
		query = db.query(Task)
		
		if user_id:
			query = query.filter(Task.user_id == user_id)
		if status:
			query = query.filter(Task.status == status)
		if priority:
			query = query.filter(Task.priority == priority)
		if category:
			query = query.filter(Task.category == category)
		
		tasks = query.order_by(Task.created_at.desc()).all()
		return tasks
	except Exception as e:
		logger.error(f"Error fetching tasks: {e}")
		raise HTTPException(status_code=500, detail="Error fetching tasks")

@router.post("/", response_model=TaskResponse)
async def create_task(task_data: TaskCreate, db: Session = Depends(get_db)):
	"""Create a new task"""
	try:
		# Create task object
		task = Task(
			title=task_data.title,
			description=task_data.description,
			importance=task_data.importance,
			due_date=datetime.fromisoformat(task_data.due_date.replace('Z', '+00:00')) if task_data.due_date else None,
			estimated_duration=task_data.estimated_duration,
			tags=task_data.tags,
			category=task_data.category,
			priority=task_data.priority,
			user_id=task_data.user_id,
			status=task_data.status,
			created_at=datetime.now(),
			updated_at=datetime.now()
		)
		
		db.add(task)
		db.commit()
		db.refresh(task)
		
		logger.info(f"Created task: {task.title} for user {task.user_id}")
		return task
	except Exception as e:
		logger.error(f"Error creating task: {e}")
		db.rollback()
		raise HTTPException(status_code=500, detail="Error creating task")

@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: str, db: Session = Depends(get_db)):
	"""Get a specific task by ID"""
	try:
		task = db.query(Task).filter(Task.id == task_id).first()
		if not task:
			raise HTTPException(status_code=404, detail="Task not found")
		return task
	except HTTPException:
		raise
	except Exception as e:
		logger.error(f"Error fetching task {task_id}: {e}")
		raise HTTPException(status_code=500, detail="Error fetching task")

@router.patch("/{task_id}", response_model=TaskResponse)
async def update_task(task_id: str, task_data: TaskUpdate, db: Session = Depends(get_db)):
	"""Update a specific task"""
	try:
		task = db.query(Task).filter(Task.id == task_id).first()
		if not task:
			raise HTTPException(status_code=404, detail="Task not found")
		
		# Update fields
		update_data = task_data.dict(exclude_unset=True)
		for field, value in update_data.items():
			if field == 'due_date' and value:
				setattr(task, field, datetime.fromisoformat(value.replace('Z', '+00:00')))
			else:
				setattr(task, field, value)
		
		task.updated_at = datetime.now()
		
		db.commit()
		db.refresh(task)
		
		logger.info(f"Updated task: {task.title}")
		return task
	except HTTPException:
		raise
	except Exception as e:
		logger.error(f"Error updating task {task_id}: {e}")
		db.rollback()
		raise HTTPException(status_code=500, detail="Error updating task")

@router.delete("/{task_id}")
async def delete_task(task_id: str, db: Session = Depends(get_db)):
	"""Delete a specific task"""
	try:
		task = db.query(Task).filter(Task.id == task_id).first()
		if not task:
			raise HTTPException(status_code=404, detail="Task not found")
		
		db.delete(task)
		db.commit()
		
		logger.info(f"Deleted task: {task.title}")
		return {"message": "Task deleted successfully"}
	except HTTPException:
		raise
	except Exception as e:
		logger.error(f"Error deleting task {task_id}: {e}")
		db.rollback()
		raise HTTPException(status_code=500, detail="Error deleting task")

@router.patch("/{task_id}/complete")
async def complete_task(task_id: str, db: Session = Depends(get_db)):
	"""Mark a task as completed"""
	try:
		task = db.query(Task).filter(Task.id == task_id).first()
		if not task:
			raise HTTPException(status_code=404, detail="Task not found")
		
		task.status = "completed"
		task.updated_at = datetime.now()
		
		db.commit()
		db.refresh(task)
		
		logger.info(f"Completed task: {task.title}")
		return {"message": "Task completed successfully", "task": task}
	except HTTPException:
		raise
	except Exception as e:
		logger.error(f"Error completing task {task_id}: {e}")
		db.rollback()
		raise HTTPException(status_code=500, detail="Error completing task")

@router.get("/user/{user_id}/priority")
async def get_priority_tasks(user_id: str, db: Session = Depends(get_db)):
	"""Get tasks ordered by priority and importance"""
	try:
		tasks = db.query(Task).filter(
			Task.user_id == user_id,
			Task.status != "completed"
		).order_by(
			Task.priority.desc(),
			Task.importance.desc(),
			Task.due_date.asc()
		).all()
		
		return {"tasks": tasks, "count": len(tasks)}
	except Exception as e:
		logger.error(f"Error fetching priority tasks for user {user_id}: {e}")
		raise HTTPException(status_code=500, detail="Error fetching priority tasks")

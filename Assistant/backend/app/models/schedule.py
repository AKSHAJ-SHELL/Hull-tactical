from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from app.core.database import Base

class Schedule(Base):
	"""Schedule and calendar events"""
	__tablename__ = 'schedules'
	
	id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
	user_id = Column(String, ForeignKey('users.id'), nullable=False)
	title = Column(String, nullable=False)
	description = Column(Text)
	start_time = Column(DateTime, nullable=False)
	end_time = Column(DateTime, nullable=False)
	location = Column(String)
	attendees = Column(JSON)  # List of email addresses
	is_recurring = Column(Boolean, default=False)
	recurrence_pattern = Column(String)  # daily, weekly, monthly
	priority = Column(Integer, default=1)  # 1-5
	status = Column(String, default='scheduled')  # scheduled, completed, cancelled
	source = Column(String)  # manual, ai_generated, imported
	created_at = Column(DateTime, default=func.now())
	updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
	
	# Relationships
	user = relationship('User', back_populates='schedules')

class Task(Base):
	"""Tasks and to-do items"""
	__tablename__ = 'tasks'
	
	id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
	user_id = Column(String, ForeignKey('users.id'), nullable=False)
	title = Column(String, nullable=False)
	description = Column(Text)
	priority = Column(Integer, default=1)  # 1-5
	status = Column(String, default='pending')  # pending, in_progress, completed, cancelled
	due_date = Column(DateTime)
	estimated_duration = Column(Integer)  # minutes
	actual_duration = Column(Integer)  # minutes
	tags = Column(JSON)  # List of tags
	dependencies = Column(JSON)  # List of task IDs
	created_at = Column(DateTime, default=func.now())
	updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
	completed_at = Column(DateTime)
	
	# Relationships
	user = relationship('User', back_populates='tasks')

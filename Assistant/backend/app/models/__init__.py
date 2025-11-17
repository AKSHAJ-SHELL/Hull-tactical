from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey, JSON, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import uuid

# Import Base from database module to ensure consistency
from app.core.database import Base

class User(Base):
	"""User model with MFA and security features"""
	__tablename__ = 'users'
	
	id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
	email = Column(String, unique=True, index=True, nullable=False)
	hashed_password = Column(String, nullable=False)
	full_name = Column(String, nullable=False)
	is_active = Column(Boolean, default=True)
	is_verified = Column(Boolean, default=False)
	mfa_enabled = Column(Boolean, default=False)
	mfa_secret = Column(String)
	created_at = Column(DateTime, default=func.now())
	updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
	last_login = Column(DateTime)
	failed_login_attempts = Column(Integer, default=0)
	locked_until = Column(DateTime)
	
	# Relationships
	messages = relationship('Message', back_populates='user')
	schedules = relationship('Schedule', back_populates='user')
	tasks = relationship('Task', back_populates='user')
	audit_logs = relationship('AuditLog', back_populates='user')

class Message(Base):
	"""Message model for emails, LinkedIn, Slack, SMS"""
	__tablename__ = 'messages'
	
	id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
	user_id = Column(String, ForeignKey('users.id'), nullable=False)
	source = Column(String, nullable=False)  # gmail, linkedin, slack, sms
	source_id = Column(String, nullable=False)  # External ID
	subject = Column(String)
	body = Column(Text)
	sender = Column(String)
	recipient = Column(String)
	received_at = Column(DateTime, nullable=False)
	processed_at = Column(DateTime)
	urgency_score = Column(Float)  # 1-10
	urgency_feedback = Column(Float)  # User feedback
	is_read = Column(Boolean, default=False)
	is_archived = Column(Boolean, default=False)
	summary = Column(Text)
	citations = Column(JSON)  # Sources for summary
	message_metadata = Column(JSON)  # Additional data
	created_at = Column(DateTime, default=func.now())
	updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
	
	# Relationships
	user = relationship('User', back_populates='messages')
	replies = relationship('Reply', back_populates='message')

class Reply(Base):
	"""Draft replies to messages"""
	__tablename__ = 'replies'
	
	id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
	message_id = Column(String, ForeignKey('messages.id'), nullable=False)
	content = Column(Text, nullable=False)
	is_draft = Column(Boolean, default=True)
	sent_at = Column(DateTime)
	created_at = Column(DateTime, default=func.now())
	updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
	
	# Relationships
	message = relationship('Message', back_populates='replies')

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

class MLModel(Base):
	"""ML model registry"""
	__tablename__ = 'ml_models'
	
	id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
	name = Column(String, nullable=False)
	version = Column(String, nullable=False)
	model_type = Column(String, nullable=False)  # summarization, urgency, scheduling
	model_path = Column(String, nullable=False)
	metrics = Column(JSON)  # Performance metrics
	parameters = Column(JSON)  # Model parameters
	training_data_hash = Column(String)
	is_active = Column(Boolean, default=False)
	created_at = Column(DateTime, default=func.now())
	updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
	
	# Relationships
	predictions = relationship('MLPrediction', back_populates='model')

class MLPrediction(Base):
	"""ML model predictions and feedback"""
	__tablename__ = 'ml_predictions'
	
	id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
	model_id = Column(String, ForeignKey('ml_models.id'), nullable=False)
	input_data = Column(JSON, nullable=False)
	prediction = Column(JSON, nullable=False)
	confidence = Column(Float)
	user_feedback = Column(Float)  # User rating
	is_correct = Column(Boolean)
	created_at = Column(DateTime, default=func.now())
	
	# Relationships
	model = relationship('MLModel', back_populates='predictions')

class AuditLog(Base):
	"""Audit log for security and compliance"""
	__tablename__ = 'audit_logs'
	
	id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
	user_id = Column(String, ForeignKey('users.id'))
	action = Column(String, nullable=False)
	resource = Column(String, nullable=False)
	resource_id = Column(String)
	ip_address = Column(String)
	user_agent = Column(String)
	request_data = Column(JSON)
	response_status = Column(Integer)
	created_at = Column(DateTime, default=func.now())
	
	# Relationships
	user = relationship('User', back_populates='audit_logs')

class Connector(Base):
	"""External service connectors"""
	__tablename__ = 'connectors'
	
	id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
	user_id = Column(String, ForeignKey('users.id'), nullable=False)
	service = Column(String, nullable=False)  # gmail, linkedin, slack, sms
	credentials = Column(JSON)  # Encrypted credentials
	is_active = Column(Boolean, default=True)
	last_sync = Column(DateTime)
	sync_frequency = Column(Integer, default=300)  # seconds
	created_at = Column(DateTime, default=func.now())
	updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
	
	# Relationships
	user = relationship('User')

class SecurityEvent(Base):
	"""Security events and incidents"""
	__tablename__ = 'security_events'
	
	id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
	event_type = Column(String, nullable=False)  # login_failure, suspicious_activity, etc.
	severity = Column(String, nullable=False)  # low, medium, high, critical
	description = Column(Text, nullable=False)
	ip_address = Column(String)
	user_agent = Column(String)
	user_id = Column(String, ForeignKey('users.id'))
	event_metadata = Column(JSON)
	resolved = Column(Boolean, default=False)
	resolved_at = Column(DateTime)
	resolved_by = Column(String)
	created_at = Column(DateTime, default=func.now())
	
	# Relationships
	user = relationship('User')

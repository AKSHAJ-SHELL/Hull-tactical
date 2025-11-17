from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey, JSON, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from app.core.database import Base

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
	task_metadata = Column(JSON)
	resolved = Column(Boolean, default=False)
	resolved_at = Column(DateTime)
	resolved_by = Column(String)
	created_at = Column(DateTime, default=func.now())
	
	# Relationships
	user = relationship('User')

from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey, JSON, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from app.core.database import Base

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

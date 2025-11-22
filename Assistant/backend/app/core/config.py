from pydantic_settings import BaseSettings
from typing import List, Optional
import os

class Settings(BaseSettings):
	"""Application settings"""
	
	# Environment
	ENVIRONMENT: str = 'development'
	DEBUG: bool = True
	
	# Database
	DATABASE_URL: str = 'postgresql://postgres:postgres@localhost:5432/ai_secretary'
	
	# Redis
	REDIS_URL: str = 'redis://localhost:6379'
	
	# MinIO/S3
	MINIO_ENDPOINT: str = 'localhost:9000'
	MINIO_ACCESS_KEY: str = 'minioadmin'
	MINIO_SECRET_KEY: str = 'minioadmin123'
	MINIO_BUCKET: str = 'ai-secretary'
	
	# Security
	SECRET_KEY: str = 'your-secret-key-change-in-production'
	ALGORITHM: str = 'HS256'
	ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
	REFRESH_TOKEN_EXPIRE_DAYS: int = 7
	
	# CORS
	CORS_ORIGINS: List[str] = ['http://localhost:3000', 'http://localhost:3010']
	ALLOWED_HOSTS: List[str] = ['localhost', '127.0.0.1']
	
	# Rate Limiting
	RATE_LIMIT_REQUESTS: int = 100
	RATE_LIMIT_WINDOW: int = 60  # seconds
	
	# ML Service
	ML_SERVICE_URL: str = 'http://localhost:8001'
	
	# External APIs
	GMAIL_CLIENT_ID: Optional[str] = None
	GMAIL_CLIENT_SECRET: Optional[str] = None
	LINKEDIN_CLIENT_ID: Optional[str] = None
	LINKEDIN_CLIENT_SECRET: Optional[str] = None
	SLACK_CLIENT_ID: Optional[str] = None
	SLACK_CLIENT_SECRET: Optional[str] = None
	
	# Encryption
	ENCRYPTION_KEY: str = 'your-encryption-key-change-in-production'
	
	# Monitoring
	JAEGER_ENDPOINT: Optional[str] = None
	PROMETHEUS_PORT: int = 9090
	
	class Config:
		env_file = '.env'
		case_sensitive = True

settings = Settings()

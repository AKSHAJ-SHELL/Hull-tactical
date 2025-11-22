from pydantic_settings import BaseSettings
from typing import List, Optional
import os

class Settings(BaseSettings):
	"""ML Service settings"""
	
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
	MINIO_BUCKET: str = 'ai-secretary-ml'
	
	# ML Configuration
	MODEL_REGISTRY_PATH: str = './models'
	MLFLOW_TRACKING_URI: str = 'http://localhost:5000'
	WANDB_PROJECT: str = 'ai-secretary'
	
	# Model Settings
	MAX_SEQUENCE_LENGTH: int = 512
	BATCH_SIZE: int = 16
	LEARNING_RATE: float = 2e-5
	NUM_EPOCHS: int = 3
	
	# CORS
	CORS_ORIGINS: List[str] = ['http://localhost:3000', 'http://localhost:3010']
	ALLOWED_HOSTS: List[str] = ['localhost', '127.0.0.1']
	
	# Rate Limiting
	RATE_LIMIT_REQUESTS: int = 50
	RATE_LIMIT_WINDOW: int = 60  # seconds
	
	# External APIs
	OPENAI_API_KEY: Optional[str] = None
	HUGGINGFACE_API_KEY: Optional[str] = None
	
	# Monitoring
	JAEGER_ENDPOINT: Optional[str] = None
	PROMETHEUS_PORT: int = 9091
	
	class Config:
		env_file = '.env'
		case_sensitive = True

settings = Settings()

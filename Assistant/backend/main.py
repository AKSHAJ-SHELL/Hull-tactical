from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from contextlib import asynccontextmanager
import structlog
import uvicorn

from app.core.config import settings
from app.core.database import init_db
from app.core.security import verify_token
from app.api.v1.api import api_router
from app.core.middleware import (
	SecurityHeadersMiddleware,
	RateLimitMiddleware,
	AuditLogMiddleware,
	ErrorHandlingMiddleware
)

logger = structlog.get_logger()

@asynccontextmanager
async def lifespan(app: FastAPI):
	"""Application lifespan events"""
	logger.info('Starting AI Secretary API')
	await init_db()
	logger.info('Database initialized')
	yield
	logger.info('Shutting down AI Secretary API')

def create_app() -> FastAPI:
	"""Create and configure FastAPI application"""
	
	app = FastAPI(
		title='AI Secretary API',
		description='Intelligent personal assistant with ML capabilities',
		version='1.0.0',
		docs_url='/docs' if settings.ENVIRONMENT != 'production' else None,
		redoc_url='/redoc' if settings.ENVIRONMENT != 'production' else None,
		lifespan=lifespan
	)

	# Security middleware
	app.add_middleware(
		TrustedHostMiddleware,
		allowed_hosts=settings.ALLOWED_HOSTS
	)
	
	app.add_middleware(
		CORSMiddleware,
		allow_origins=settings.CORS_ORIGINS,
		allow_credentials=True,
		allow_methods=['*'],
		allow_headers=['*']
	)
	
	app.add_middleware(SecurityHeadersMiddleware)
	app.add_middleware(RateLimitMiddleware)
	app.add_middleware(AuditLogMiddleware)
	app.add_middleware(ErrorHandlingMiddleware)

	# Include API routes
	app.include_router(api_router, prefix='/api/v1')

	@app.get('/health')
	async def health_check():
		"""Health check endpoint"""
		return {'status': 'healthy', 'version': '1.0.0'}

	return app

app = create_app()

if __name__ == '__main__':
	uvicorn.run(
		'main:app',
		host='0.0.0.0',
		port=8000,
		reload=settings.ENVIRONMENT == 'development',
		log_level='info'
	)

from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import structlog

from app.core.config import settings

logger = structlog.get_logger()

# Create database engine
engine = create_engine(
	settings.DATABASE_URL,
	poolclass=StaticPool,
	pool_pre_ping=True,
	echo=settings.DEBUG
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create base class for models
Base = declarative_base()

# Metadata for migrations
metadata = MetaData()

async def init_db():
	"""Initialize database tables"""
	try:
		# Import all models to ensure they're registered
		from app.models import User, Message, Schedule, Task, AuditLog
		
		# Create all tables
		Base.metadata.create_all(bind=engine)
		logger.info('Database tables created successfully')
	except Exception as e:
		logger.error('Failed to initialize database', error=str(e))
		raise

def get_db():
	"""Dependency to get database session"""
	db = SessionLocal()
	try:
		yield db
	finally:
		db.close()

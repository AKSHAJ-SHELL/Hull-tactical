from datetime import datetime, timedelta
from typing import Optional, Union
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import structlog

from app.core.config import settings

logger = structlog.get_logger()

# Password hashing
pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

# JWT token scheme
security = HTTPBearer()

def verify_password(plain_password: str, hashed_password: str) -> bool:
	"""Verify a password against its hash"""
	return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
	"""Hash a password"""
	# Debug: log password length
	logger.info('Hashing password', password_length=len(password), password_bytes=len(password.encode('utf-8')))
	
	# Ensure password is not longer than 72 bytes for bcrypt
	if len(password.encode('utf-8')) > 72:
		logger.warning('Password too long, truncating', original_length=len(password.encode('utf-8')))
		password = password[:72]
	
	return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
	"""Create JWT access token"""
	to_encode = data.copy()
	if expires_delta:
		expire = datetime.utcnow() + expires_delta
	else:
		expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
	
	to_encode.update({'exp': expire, 'type': 'access'})
	encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
	return encoded_jwt

def create_refresh_token(data: dict) -> str:
	"""Create JWT refresh token"""
	to_encode = data.copy()
	expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
	to_encode.update({'exp': expire, 'type': 'refresh'})
	encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
	return encoded_jwt

def verify_token(token: str) -> dict:
	"""Verify and decode JWT token"""
	try:
		payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
		return payload
	except JWTError as e:
		logger.warning('Token verification failed', error=str(e))
		raise HTTPException(
			status_code=status.HTTP_401_UNAUTHORIZED,
			detail='Could not validate credentials',
			headers={'WWW-Authenticate': 'Bearer'}
		)

async def get_current_user(
	credentials: HTTPAuthorizationCredentials = Depends(security)
) -> dict:
	"""Get current authenticated user from token"""
	token = credentials.credentials
	payload = verify_token(token)
	
	user_id: str = payload.get('sub')
	if user_id is None:
		raise HTTPException(
			status_code=status.HTTP_401_UNAUTHORIZED,
			detail='Could not validate credentials',
			headers={'WWW-Authenticate': 'Bearer'}
		)
	
	return {'user_id': user_id, 'email': payload.get('email')}

def encrypt_data(data: str) -> str:
	"""Encrypt sensitive data"""
	from cryptography.fernet import Fernet
	key = settings.ENCRYPTION_KEY.encode()[:32].ljust(32, b'0')
	f = Fernet(key)
	return f.encrypt(data.encode()).decode()

def decrypt_data(encrypted_data: str) -> str:
	"""Decrypt sensitive data"""
	from cryptography.fernet import Fernet
	key = settings.ENCRYPTION_KEY.encode()[:32].ljust(32, b'0')
	f = Fernet(key)
	return f.decrypt(encrypted_data.encode()).decode()

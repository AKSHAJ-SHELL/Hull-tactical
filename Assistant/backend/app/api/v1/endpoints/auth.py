from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import structlog

from app.core.database import get_db
from app.core.security import (
	verify_password, get_password_hash, create_access_token,
	create_refresh_token, verify_token, get_current_user
)
from app.models.user import User

logger = structlog.get_logger()
router = APIRouter()
security = HTTPBearer()

# Pydantic models
class UserCreate(BaseModel):
	email: str
	password: str
	full_name: str

class UserLogin(BaseModel):
	email: str
	password: str

class Token(BaseModel):
	access_token: str
	refresh_token: str
	token_type: str = 'bearer'

class UserResponse(BaseModel):
	id: str
	email: str
	full_name: str
	is_active: bool
	is_verified: bool
	mfa_enabled: bool

	class Config:
		from_attributes = True

@router.post('/register', response_model=UserResponse)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
	"""Register a new user"""
	
	# Check if user already exists
	existing_user = db.query(User).filter(User.email == user_data.email).first()
	if existing_user:
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail='Email already registered'
		)
	
	# Create new user
	hashed_password = get_password_hash(user_data.password)
	user = User(
		email=user_data.email,
		hashed_password=hashed_password,
		full_name=user_data.full_name
	)
	
	db.add(user)
	db.commit()
	db.refresh(user)
	
	logger.info('User registered', user_id=user.id, email=user.email)
	
	return user

@router.post('/login', response_model=Token)
async def login(login_data: UserLogin, db: Session = Depends(get_db)):
	"""Login user and return tokens"""
	
	# Find user
	user = db.query(User).filter(User.email == login_data.email).first()
	if not user or not verify_password(login_data.password, user.hashed_password):
		# Increment failed login attempts
		if user:
			user.failed_login_attempts += 1
			db.commit()
		
		logger.warning('Login failed', email=login_data.email)
		raise HTTPException(
			status_code=status.HTTP_401_UNAUTHORIZED,
			detail='Incorrect email or password'
		)
	
	# Check if account is locked
	if user.locked_until and user.locked_until > datetime.utcnow():
		raise HTTPException(
			status_code=status.HTTP_423_LOCKED,
			detail='Account is locked due to too many failed attempts'
		)
	
	# Reset failed attempts on successful login
	user.failed_login_attempts = 0
	user.last_login = datetime.utcnow()
	db.commit()
	
	# Create tokens
	access_token = create_access_token(data={'sub': user.id, 'email': user.email})
	refresh_token = create_refresh_token(data={'sub': user.id})
	
	logger.info('User logged in', user_id=user.id, email=user.email)
	
	return {
		'access_token': access_token,
		'refresh_token': refresh_token,
		'token_type': 'bearer'
	}

@router.post('/refresh', response_model=Token)
async def refresh_token(refresh_token: str, db: Session = Depends(get_db)):
	"""Refresh access token using refresh token"""
	
	try:
		payload = verify_token(refresh_token)
		if payload.get('type') != 'refresh':
			raise HTTPException(
				status_code=status.HTTP_401_UNAUTHORIZED,
				detail='Invalid token type'
			)
		
		user_id = payload.get('sub')
		user = db.query(User).filter(User.id == user_id).first()
		if not user:
			raise HTTPException(
				status_code=status.HTTP_401_UNAUTHORIZED,
				detail='User not found'
			)
		
		# Create new tokens
		access_token = create_access_token(data={'sub': user.id, 'email': user.email})
		new_refresh_token = create_refresh_token(data={'sub': user.id})
		
		return {
			'access_token': access_token,
			'refresh_token': new_refresh_token,
			'token_type': 'bearer'
		}
		
	except Exception as e:
		logger.warning('Token refresh failed', error=str(e))
		raise HTTPException(
			status_code=status.HTTP_401_UNAUTHORIZED,
			detail='Invalid refresh token'
		)

@router.get('/me', response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
	"""Get current user information"""
	
	user = db.query(User).filter(User.id == current_user['user_id']).first()
	if not user:
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail='User not found'
		)
	
	return user

@router.post('/logout')
async def logout(current_user: dict = Depends(get_current_user)):
	"""Logout user (client should discard tokens)"""
	
	logger.info('User logged out', user_id=current_user['user_id'])
	return {'message': 'Successfully logged out'}

@router.post('/enable-mfa')
async def enable_mfa(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
	"""Enable MFA for user"""
	
	user = db.query(User).filter(User.id == current_user['user_id']).first()
	if not user:
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail='User not found'
		)
	
	# Generate MFA secret (in production, use proper TOTP library)
	import secrets
	mfa_secret = secrets.token_hex(16)
	
	user.mfa_enabled = True
	user.mfa_secret = mfa_secret
	db.commit()
	
	logger.info('MFA enabled', user_id=user.id)
	
	return {
		'message': 'MFA enabled successfully',
		'secret': mfa_secret  # In production, show QR code instead
	}

@router.post('/verify-mfa')
async def verify_mfa(
	mfa_code: str,
	current_user: dict = Depends(get_current_user),
	db: Session = Depends(get_db)
):
	"""Verify MFA code"""
	
	user = db.query(User).filter(User.id == current_user['user_id']).first()
	if not user or not user.mfa_enabled:
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail='MFA not enabled'
		)
	
	# In production, verify TOTP code
	# For now, just check if code matches secret
	if mfa_code == user.mfa_secret:
		return {'message': 'MFA verified successfully'}
	else:
		raise HTTPException(
			status_code=status.HTTP_401_UNAUTHORIZED,
			detail='Invalid MFA code'
		)

@router.post('/test')
async def test_endpoint():
	"""Test endpoint to debug issues"""
	try:
		# Test password hashing
		test_password = "test123"
		hashed = get_password_hash(test_password)
		
		# Test password verification
		is_valid = verify_password(test_password, hashed)
		
		return {
			'message': 'Test successful',
			'password_length': len(test_password),
			'password_bytes': len(test_password.encode('utf-8')),
			'hash_length': len(hashed),
			'verification_result': is_valid
		}
	except Exception as e:
		logger.error('Test endpoint failed', error=str(e))
		raise HTTPException(
			status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
			detail=f'Test failed: {str(e)}'
		)

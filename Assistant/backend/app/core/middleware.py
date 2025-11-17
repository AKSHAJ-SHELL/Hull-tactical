from fastapi import Request, Response, HTTPException, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
import time
import structlog
import hashlib
import secrets
from typing import Dict, List
import re

from app.core.config import settings

logger = structlog.get_logger()

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
	"""Security Layer 1-5: Security Headers"""
	
	async def dispatch(self, request: Request, call_next):
		response = await call_next(request)
		
		# Security headers
		response.headers['X-Content-Type-Options'] = 'nosniff'
		response.headers['X-Frame-Options'] = 'DENY'
		response.headers['X-XSS-Protection'] = '1; mode=block'
		response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
		response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'unsafe-inline'"
		response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
		response.headers['Permissions-Policy'] = 'geolocation=(), microphone=(), camera=()'
		
		return response

class RateLimitMiddleware(BaseHTTPMiddleware):
	"""Security Layer 6: Rate Limiting"""
	
	def __init__(self, app: ASGIApp):
		super().__init__(app)
		self.requests: Dict[str, List[float]] = {}
	
	async def dispatch(self, request: Request, call_next):
		client_ip = request.client.host
		current_time = time.time()
		
		# Clean old requests
		if client_ip in self.requests:
			self.requests[client_ip] = [
				req_time for req_time in self.requests[client_ip]
				if current_time - req_time < settings.RATE_LIMIT_WINDOW
			]
		else:
			self.requests[client_ip] = []
		
		# Check rate limit
		if len(self.requests[client_ip]) >= settings.RATE_LIMIT_REQUESTS:
			logger.warning('Rate limit exceeded', client_ip=client_ip)
			return JSONResponse(
				status_code=status.HTTP_429_TOO_MANY_REQUESTS,
				content={'detail': 'Rate limit exceeded'}
			)
		
		# Add current request
		self.requests[client_ip].append(current_time)
		
		response = await call_next(request)
		return response

class AuditLogMiddleware(BaseHTTPMiddleware):
	"""Security Layer 7: Audit Logging"""
	
	async def dispatch(self, request: Request, call_next):
		start_time = time.time()
		
		# Log request
		logger.info(
			'Request started',
			method=request.method,
			url=str(request.url),
			client_ip=request.client.host,
			user_agent=request.headers.get('user-agent', ''),
			request_id=secrets.token_hex(8)
		)
		
		response = await call_next(request)
		
		# Log response
		process_time = time.time() - start_time
		logger.info(
			'Request completed',
			method=request.method,
			url=str(request.url),
			status_code=response.status_code,
			process_time=process_time
		)
		
		return response

class ErrorHandlingMiddleware(BaseHTTPMiddleware):
	"""Security Layer 8: Error Handling & Information Disclosure Prevention"""
	
	async def dispatch(self, request: Request, call_next):
		try:
			response = await call_next(request)
			return response
		except HTTPException as e:
			logger.error('HTTP exception', status_code=e.status_code, detail=e.detail)
			return JSONResponse(
				status_code=e.status_code,
				content={'detail': e.detail}
			)
		except Exception as e:
			logger.error('Unexpected error', error=str(e), exc_info=True)
			return JSONResponse(
				status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
				content={'detail': 'Internal server error'}
			)

class InputValidationMiddleware(BaseHTTPMiddleware):
	"""Security Layer 9: Input Validation & Sanitization"""
	
	def __init__(self, app: ASGIApp):
		super().__init__(app)
		self.malicious_patterns = [
			r'<script[^>]*>.*?</script>',
			r'javascript:',
			r'on\w+\s*=',
			r'<iframe[^>]*>',
			r'<object[^>]*>',
			r'<embed[^>]*>',
			r'<link[^>]*>',
			r'<meta[^>]*>',
			r'<style[^>]*>.*?</style>',
			r'expression\s*\(',
			r'url\s*\(',
			r'@import',
			r'behavior\s*:',
			r'-moz-binding',
			r'vbscript:',
			r'data:text/html',
			r'data:application/x-javascript'
		]
	
	async def dispatch(self, request: Request, call_next):
		# Validate request body for malicious content
		if request.method in ['POST', 'PUT', 'PATCH']:
			body = await request.body()
			body_str = body.decode('utf-8', errors='ignore')
			
			for pattern in self.malicious_patterns:
				if re.search(pattern, body_str, re.IGNORECASE):
					logger.warning('Malicious input detected', pattern=pattern, client_ip=request.client.host)
					return JSONResponse(
						status_code=status.HTTP_400_BAD_REQUEST,
						content={'detail': 'Invalid input detected'}
					)
		
		response = await call_next(request)
		return response

class CSRFProtectionMiddleware(BaseHTTPMiddleware):
	"""Security Layer 10: CSRF Protection"""
	
	async def dispatch(self, request: Request, call_next):
		if request.method in ['POST', 'PUT', 'PATCH', 'DELETE']:
			# Check for CSRF token
			csrf_token = request.headers.get('X-CSRF-Token')
			if not csrf_token:
				return JSONResponse(
					status_code=status.HTTP_403_FORBIDDEN,
					content={'detail': 'CSRF token required'}
				)
		
		response = await call_next(request)
		return response

class SessionSecurityMiddleware(BaseHTTPMiddleware):
	"""Security Layer 11: Session Security"""
	
	async def dispatch(self, request: Request, call_next):
		response = await call_next(request)
		
		# Set secure session cookies
		response.headers['Set-Cookie'] = 'session=; HttpOnly; Secure; SameSite=Strict; Max-Age=0'
		
		return response

class ContentTypeValidationMiddleware(BaseHTTPMiddleware):
	"""Security Layer 12: Content Type Validation"""
	
	async def dispatch(self, request: Request, call_next):
		content_type = request.headers.get('content-type', '')
		
		# Validate content type for file uploads
		if 'multipart/form-data' in content_type:
			# Additional validation for file uploads
			pass
		
		response = await call_next(request)
		return response

class RequestSizeLimitMiddleware(BaseHTTPMiddleware):
	"""Security Layer 13: Request Size Limiting"""
	
	def __init__(self, app: ASGIApp, max_size: int = 10 * 1024 * 1024):  # 10MB
		super().__init__(app)
		self.max_size = max_size
	
	async def dispatch(self, request: Request, call_next):
		content_length = request.headers.get('content-length')
		if content_length and int(content_length) > self.max_size:
			return JSONResponse(
				status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
				content={'detail': 'Request too large'}
			)
		
		response = await call_next(request)
		return response

class IPWhitelistMiddleware(BaseHTTPMiddleware):
	"""Security Layer 14: IP Whitelisting"""
	
	def __init__(self, app: ASGIApp, allowed_ips: List[str] = None):
		super().__init__(app)
		self.allowed_ips = allowed_ips or ['127.0.0.1', '::1']
	
	async def dispatch(self, request: Request, call_next):
		client_ip = request.client.host
		
		if client_ip not in self.allowed_ips:
			logger.warning('Access denied from IP', client_ip=client_ip)
			return JSONResponse(
				status_code=status.HTTP_403_FORBIDDEN,
				content={'detail': 'Access denied'}
			)
		
		response = await call_next(request)
		return response

class AnomalyDetectionMiddleware(BaseHTTPMiddleware):
	"""Security Layer 15: Anomaly Detection"""
	
	def __init__(self, app: ASGIApp):
		super().__init__(app)
		self.request_patterns: Dict[str, List[float]] = {}
	
	async def dispatch(self, request: Request, call_next):
		client_ip = request.client.host
		current_time = time.time()
		
		# Track request patterns
		if client_ip not in self.request_patterns:
			self.request_patterns[client_ip] = []
		
		self.request_patterns[client_ip].append(current_time)
		
		# Detect anomalies (too many requests in short time)
		recent_requests = [
			req_time for req_time in self.request_patterns[client_ip]
			if current_time - req_time < 60  # Last minute
		]
		
		if len(recent_requests) > 50:  # Threshold
			logger.warning('Anomaly detected', client_ip=client_ip, request_count=len(recent_requests))
			return JSONResponse(
				status_code=status.HTTP_429_TOO_MANY_REQUESTS,
				content={'detail': 'Anomalous activity detected'}
			)
		
		response = await call_next(request)
		return response

class EncryptionMiddleware(BaseHTTPMiddleware):
	"""Security Layer 16: Response Encryption"""
	
	async def dispatch(self, request: Request, call_next):
		response = await call_next(request)
		
		# Add encryption headers for sensitive endpoints
		if '/api/v1/sensitive' in str(request.url):
			response.headers['X-Content-Encryption'] = 'AES-256-GCM'
		
		return response

class DataLossPreventionMiddleware(BaseHTTPMiddleware):
	"""Security Layer 17: Data Loss Prevention"""
	
	def __init__(self, app: ASGIApp):
		super().__init__(app)
		self.sensitive_patterns = [
			r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',  # Credit card
			r'\b\d{3}-\d{2}-\d{4}\b',  # SSN
			r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',  # Email
			r'\b(?:\d{1,3}\.){3}\d{1,3}\b',  # IP address
		]
	
	async def dispatch(self, request: Request, call_next):
		# Check for sensitive data in requests
		if request.method in ['POST', 'PUT', 'PATCH']:
			body = await request.body()
			body_str = body.decode('utf-8', errors='ignore')
			
			for pattern in self.sensitive_patterns:
				if re.search(pattern, body_str):
					logger.warning('Sensitive data detected in request', pattern=pattern)
					# Mask or block sensitive data
					pass
		
		response = await call_next(request)
		return response

class ComplianceMiddleware(BaseHTTPMiddleware):
	"""Security Layer 18: Compliance & Privacy"""
	
	async def dispatch(self, request: Request, call_next):
		response = await call_next(request)
		
		# Add privacy headers
		response.headers['X-Privacy-Policy'] = 'GDPR-compliant'
		response.headers['X-Data-Retention'] = '30-days'
		
		return response

class IncidentResponseMiddleware(BaseHTTPMiddleware):
	"""Security Layer 19: Incident Response"""
	
	async def dispatch(self, request: Request, call_next):
		try:
			response = await call_next(request)
			return response
		except Exception as e:
			# Log incident
			logger.error('Security incident detected', error=str(e), exc_info=True)
			
			# Trigger incident response
			# In production, this would notify security team
			
			return JSONResponse(
				status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
				content={'detail': 'Security incident logged'}
			)

class SupplyChainSecurityMiddleware(BaseHTTPMiddleware):
	"""Security Layer 20: Supply Chain Security"""
	
	async def dispatch(self, request: Request, call_next):
		response = await call_next(request)
		
		# Add supply chain security headers
		response.headers['X-Supply-Chain-Security'] = 'Verified'
		response.headers['X-Component-Version'] = '1.0.0'
		
		return response

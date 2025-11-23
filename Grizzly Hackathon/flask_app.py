"""Flask Form Handler - Middleware for form submissions and OpenAI API key management"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os
import re
import logging
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configuration
BACKEND_URL = os.getenv('BACKEND_URL', 'http://localhost:8000')
FLASK_PORT = int(os.getenv('FLASK_PORT', '5000'))
OPENAI_API_KEY_FILE = os.getenv('OPENAI_API_KEY_FILE', '.openai_key')


def validate_openai_api_key(api_key: str) -> Dict[str, Any]:
	"""
	Validate OpenAI API key format
	
	Args:
		api_key: The API key to validate
		
	Returns:
		Dict with 'valid' (bool) and 'message' (str) keys
	"""
	if not api_key or not isinstance(api_key, str):
		return {
			'valid': False,
			'message': 'API key is required and must be a string'
		}
	
	# Remove whitespace
	api_key = api_key.strip()
	
	# Check format: should start with sk- or sk-proj-
	if not (api_key.startswith('sk-') or api_key.startswith('sk-proj-')):
		return {
			'valid': False,
			'message': 'Invalid API key format. OpenAI API keys must start with "sk-" or "sk-proj-"'
		}
	
	# Check length (OpenAI keys are typically 51+ characters)
	if len(api_key) < 51:
		return {
			'valid': False,
			'message': f'API key is too short. Expected at least 51 characters, got {len(api_key)}'
		}
	
	# Check for valid characters (alphanumeric, hyphens, underscores)
	if not re.match(r'^sk-[a-zA-Z0-9_-]+$', api_key) and not re.match(r'^sk-proj-[a-zA-Z0-9_-]+$', api_key):
		return {
			'valid': False,
			'message': 'API key contains invalid characters. Only alphanumeric characters, hyphens, and underscores are allowed'
		}
	
	return {
		'valid': True,
		'message': 'API key format is valid'
	}


def save_openai_api_key(api_key: str) -> bool:
	"""
	Save OpenAI API key to file securely
	
	Args:
		api_key: The API key to save
		
	Returns:
		True if successful, False otherwise
	"""
	try:
		# Save to file (in production, use secure storage like environment variables or secret manager)
		with open(OPENAI_API_KEY_FILE, 'w') as f:
			f.write(api_key.strip())
		os.chmod(OPENAI_API_KEY_FILE, 0o600)  # Restrict permissions
		logger.info('OpenAI API key saved successfully')
		return True
	except Exception as e:
		logger.error(f'Error saving API key: {str(e)}')
		return False


def get_openai_api_key() -> Optional[str]:
	"""
	Get OpenAI API key from file or environment
	
	Returns:
		API key string or None if not found
	"""
	# First check environment variable
	env_key = os.getenv('OPENAI_API_KEY')
	if env_key:
		return env_key
	
	# Then check file
	try:
		if os.path.exists(OPENAI_API_KEY_FILE):
			with open(OPENAI_API_KEY_FILE, 'r') as f:
				return f.read().strip()
	except Exception as e:
		logger.error(f'Error reading API key file: {str(e)}')
	
	return None


def forward_to_backend(endpoint: str, data: Dict[str, Any]) -> Dict[str, Any]:
	"""
	Forward request to FastAPI backend
	
	Args:
		endpoint: Backend endpoint (e.g., '/schedule', '/api/chat')
		data: Request payload
		
	Returns:
		Response dict with 'success', 'data', and 'error' keys
	"""
	try:
		url = f"{BACKEND_URL}{endpoint}"
		logger.info(f'Forwarding request to {url}')
		
		response = requests.post(
			url,
			json=data,
			headers={'Content-Type': 'application/json'},
			timeout=30
		)
		
		if response.status_code == 200:
			return {
				'success': True,
				'data': response.json(),
				'error': None
			}
		else:
			error_msg = f'Backend returned status {response.status_code}'
			try:
				error_detail = response.json().get('detail', error_msg)
				error_msg = error_detail
			except:
				error_msg = response.text or error_msg
			
			return {
				'success': False,
				'data': None,
				'error': error_msg
			}
			
	except requests.exceptions.ConnectionError:
		return {
			'success': False,
			'data': None,
			'error': f'Cannot connect to backend at {BACKEND_URL}. Please ensure the FastAPI server is running.'
		}
	except requests.exceptions.Timeout:
		return {
			'success': False,
			'data': None,
			'error': 'Request to backend timed out. Please try again.'
		}
	except Exception as e:
		logger.error(f'Error forwarding to backend: {str(e)}')
		return {
			'success': False,
			'data': None,
			'error': f'Error communicating with backend: {str(e)}'
		}


@app.route('/health', methods=['GET'])
def health_check():
	"""Health check endpoint"""
	return jsonify({
		'status': 'healthy',
		'service': 'Flask Form Handler',
		'backend_url': BACKEND_URL,
		'backend_connected': _check_backend_connection()
	})


def _check_backend_connection() -> bool:
	"""Check if backend is accessible"""
	try:
		response = requests.get(f"{BACKEND_URL}/health", timeout=5)
		return response.status_code == 200
	except:
		return False


@app.route('/api/configure/openai', methods=['POST'])
def configure_openai():
	"""
	Configure OpenAI API key
	
	Expected JSON:
	{
		"api_key": "sk-..."
	}
	"""
	try:
		data = request.get_json()
		
		if not data or 'api_key' not in data:
			return jsonify({
				'success': False,
				'error': 'api_key field is required'
			}), 400
		
		api_key = data['api_key']
		
		# Validate format
		validation = validate_openai_api_key(api_key)
		if not validation['valid']:
			return jsonify({
				'success': False,
				'error': validation['message']
			}), 400
		
		# Save API key
		if save_openai_api_key(api_key):
			return jsonify({
				'success': True,
				'message': 'OpenAI API key configured successfully',
				'validation': validation
			}), 200
		else:
			return jsonify({
				'success': False,
				'error': 'Failed to save API key'
			}), 500
			
	except Exception as e:
		logger.error(f'Error configuring OpenAI API key: {str(e)}')
		return jsonify({
			'success': False,
			'error': f'Internal server error: {str(e)}'
		}), 500


@app.route('/api/configure/openai/status', methods=['GET'])
def openai_status():
	"""Check OpenAI API key configuration status"""
	api_key = get_openai_api_key()
	
	if api_key:
		# Validate the stored key
		validation = validate_openai_api_key(api_key)
		return jsonify({
			'configured': True,
			'valid_format': validation['valid'],
			'message': validation['message']
		}), 200
	else:
		return jsonify({
			'configured': False,
			'valid_format': False,
			'message': 'OpenAI API key is not configured'
		}), 200


@app.route('/api/forms/tasks', methods=['POST'])
def submit_tasks():
	"""
	Submit task form data
	
	Expected JSON:
	{
		"tasks": [
			{
				"task_id": "t1",
				"description": "Task description",
				"duration_minutes": 60,
				"deadline_iso": "2025-11-23T17:00:00-08:00",
				"importance": 80
			}
		],
		"calendar_free": [...],
		"habits": [...],
		"timezone": "America/Los_Angeles"
	}
	"""
	try:
		data = request.get_json()
		
		if not data:
			return jsonify({
				'success': False,
				'error': 'Request body is required'
			}), 400
		
		# Forward to FastAPI backend
		result = forward_to_backend('/schedule', data)
		
		if result['success']:
			return jsonify({
				'success': True,
				'data': result['data']
			}), 200
		else:
			return jsonify({
				'success': False,
				'error': result['error']
			}), 502  # Bad Gateway
			
	except Exception as e:
		logger.error(f'Error submitting tasks: {str(e)}')
		return jsonify({
			'success': False,
			'error': f'Internal server error: {str(e)}'
		}), 500


@app.route('/api/forms/habits', methods=['POST'])
def submit_habits():
	"""
	Submit habit form data
	
	Expected JSON:
	{
		"habits": [
			{
				"habit_id": "h1",
				"name": "Daily exercise",
				"duration_minutes": 30,
				"end_goal": "Stay healthy",
				"importance_statement": "Exercise is important for my health"
			}
		],
		"calendar_free": [...],
		"timezone": "America/Los_Angeles"
	}
	"""
	try:
		data = request.get_json()
		
		if not data:
			return jsonify({
				'success': False,
				'error': 'Request body is required'
			}), 400
		
		# Ensure tasks array exists (even if empty) for backend compatibility
		if 'tasks' not in data:
			data['tasks'] = []
		
		# Forward to FastAPI backend
		result = forward_to_backend('/schedule', data)
		
		if result['success']:
			return jsonify({
				'success': True,
				'data': result['data']
			}), 200
		else:
			return jsonify({
				'success': False,
				'error': result['error']
			}), 502
			
	except Exception as e:
		logger.error(f'Error submitting habits: {str(e)}')
		return jsonify({
			'success': False,
			'error': f'Internal server error: {str(e)}'
		}), 500


@app.route('/api/forms/schedule', methods=['POST'])
def submit_schedule():
	"""
	Submit full schedule request
	
	Expected JSON:
	{
		"tasks": [...],
		"calendar_free": [...],
		"habits": [...],
		"timezone": "America/Los_Angeles"
	}
	"""
	try:
		data = request.get_json()
		
		if not data:
			return jsonify({
				'success': False,
				'error': 'Request body is required'
			}), 400
		
		# Validate required fields
		if 'tasks' not in data:
			data['tasks'] = []
		if 'calendar_free' not in data:
			return jsonify({
				'success': False,
				'error': 'calendar_free field is required'
			}), 400
		if 'habits' not in data:
			data['habits'] = []
		
		# Forward to FastAPI backend
		result = forward_to_backend('/schedule', data)
		
		if result['success']:
			return jsonify({
				'success': True,
				'data': result['data']
			}), 200
		else:
			return jsonify({
				'success': False,
				'error': result['error']
			}), 502
			
	except Exception as e:
		logger.error(f'Error submitting schedule: {str(e)}')
		return jsonify({
			'success': False,
			'error': f'Internal server error: {str(e)}'
		}), 500


@app.errorhandler(404)
def not_found(error):
	return jsonify({
		'success': False,
		'error': 'Endpoint not found'
	}), 404


@app.errorhandler(500)
def internal_error(error):
	logger.error(f'Internal server error: {str(error)}')
	return jsonify({
		'success': False,
		'error': 'Internal server error'
	}), 500


if __name__ == '__main__':
	logger.info(f'Starting Flask Form Handler on port {FLASK_PORT}')
	logger.info(f'Backend URL: {BACKEND_URL}')
	app.run(host='0.0.0.0', port=FLASK_PORT, debug=True)


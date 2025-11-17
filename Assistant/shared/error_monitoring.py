import os
import sys
import subprocess
import asyncio
import structlog
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import json
import re
from pathlib import Path

logger = structlog.get_logger()

class ErrorChecker:
	"""Continuous error checking and automated fixes"""
	
	def __init__(self, project_root: str = '.'):
		self.project_root = Path(project_root)
		self.error_patterns = {
			'python': [
				r'SyntaxError: (.+)',
				r'IndentationError: (.+)',
				r'ImportError: (.+)',
				r'ModuleNotFoundError: (.+)',
				r'NameError: (.+)',
				r'TypeError: (.+)',
				r'AttributeError: (.+)',
				r'ValueError: (.+)',
			],
			'typescript': [
				r'error TS\d+: (.+)',
				r'Cannot find module (.+)',
				r'Property (.+) does not exist',
				r'Type (.+) is not assignable',
				r'Expected (.+) arguments',
			],
			'javascript': [
				r'SyntaxError: (.+)',
				r'ReferenceError: (.+)',
				r'TypeError: (.+)',
				r'Cannot read property (.+)',
			],
			'docker': [
				r'ERROR: (.+)',
				r'failed to build: (.+)',
				r'Cannot connect to (.+)',
			],
			'general': [
				r'Error: (.+)',
				r'Failed: (.+)',
				r'Exception: (.+)',
			]
		}
		
		self.fix_suggestions = {
			'ImportError': 'Check if the module is installed and the import path is correct',
			'ModuleNotFoundError': 'Install the missing module or check the import path',
			'SyntaxError': 'Check for missing parentheses, brackets, or quotes',
			'IndentationError': 'Check indentation consistency (use tabs or spaces consistently)',
			'NameError': 'Check if the variable or function name is defined',
			'TypeError': 'Check the data types being used',
			'AttributeError': 'Check if the attribute exists on the object',
			'ValueError': 'Check if the value is valid for the operation',
		}
	
	async def check_all_files(self) -> Dict[str, List[Dict[str, Any]]]:
		"""Check all files in the project for errors"""
		errors = {
			'python': [],
			'typescript': [],
			'javascript': [],
			'docker': [],
			'general': []
		}
		
		# Check Python files
		python_files = list(self.project_root.rglob('*.py'))
		for file_path in python_files:
			file_errors = await self._check_python_file(file_path)
			errors['python'].extend(file_errors)
		
		# Check TypeScript/JavaScript files
		ts_files = list(self.project_root.rglob('*.ts'))
		tsx_files = list(self.project_root.rglob('*.tsx'))
		js_files = list(self.project_root.rglob('*.js'))
		jsx_files = list(self.project_root.rglob('*.jsx'))
		
		for file_path in ts_files + tsx_files:
			file_errors = await self._check_typescript_file(file_path)
			errors['typescript'].extend(file_errors)
		
		for file_path in js_files + jsx_files:
			file_errors = await self._check_javascript_file(file_path)
			errors['javascript'].extend(file_errors)
		
		# Check Docker files
		docker_files = list(self.project_root.rglob('Dockerfile*'))
		docker_files.extend(list(self.project_root.rglob('docker-compose*.yml')))
		
		for file_path in docker_files:
			file_errors = await self._check_docker_file(file_path)
			errors['docker'].extend(file_errors)
		
		# Check configuration files
		config_files = list(self.project_root.rglob('*.json'))
		config_files.extend(list(self.project_root.rglob('*.yaml')))
		config_files.extend(list(self.project_root.rglob('*.yml')))
		
		for file_path in config_files:
			file_errors = await self._check_config_file(file_path)
			errors['general'].extend(file_errors)
		
		return errors
	
	async def _check_python_file(self, file_path: Path) -> List[Dict[str, Any]]:
		"""Check a Python file for errors"""
		errors = []
		
		try:
			# Run Python syntax check
			result = subprocess.run(
				[sys.executable, '-m', 'py_compile', str(file_path)],
				capture_output=True,
				text=True,
				timeout=30
			)
			
			if result.returncode != 0:
				error_text = result.stderr
				for pattern in self.error_patterns['python']:
					matches = re.findall(pattern, error_text)
					for match in matches:
						errors.append({
							'file': str(file_path),
							'error_type': 'syntax',
							'message': match,
							'line': self._extract_line_number(error_text),
							'suggestion': self._get_suggestion(match),
							'timestamp': datetime.utcnow().isoformat()
						})
			
			# Run linting if available
			try:
				result = subprocess.run(
					['flake8', str(file_path)],
					capture_output=True,
					text=True,
					timeout=30
				)
				
				if result.returncode != 0:
					for line in result.stdout.split('\n'):
						if line.strip():
							parts = line.split(':', 3)
							if len(parts) >= 4:
								errors.append({
									'file': str(file_path),
									'error_type': 'linting',
									'message': parts[3].strip(),
									'line': parts[1],
									'suggestion': 'Fix linting issues',
									'timestamp': datetime.utcnow().isoformat()
								})
			except FileNotFoundError:
				# flake8 not installed
				pass
			
		except subprocess.TimeoutExpired:
			errors.append({
				'file': str(file_path),
				'error_type': 'timeout',
				'message': 'File check timed out',
				'line': None,
				'suggestion': 'Check for infinite loops or very large files',
				'timestamp': datetime.utcnow().isoformat()
			})
		except Exception as e:
			errors.append({
				'file': str(file_path),
				'error_type': 'check_error',
				'message': str(e),
				'line': None,
				'suggestion': 'Manual review required',
				'timestamp': datetime.utcnow().isoformat()
			})
		
		return errors
	
	async def _check_typescript_file(self, file_path: Path) -> List[Dict[str, Any]]:
		"""Check a TypeScript file for errors"""
		errors = []
		
		try:
			# Run TypeScript compiler check
			result = subprocess.run(
				['npx', 'tsc', '--noEmit', str(file_path)],
				capture_output=True,
				text=True,
				timeout=30
			)
			
			if result.returncode != 0:
				error_text = result.stderr + result.stdout
				for pattern in self.error_patterns['typescript']:
					matches = re.findall(pattern, error_text)
					for match in matches:
						errors.append({
							'file': str(file_path),
							'error_type': 'typescript',
							'message': match,
							'line': self._extract_line_number(error_text),
							'suggestion': 'Fix TypeScript errors',
							'timestamp': datetime.utcnow().isoformat()
						})
		except FileNotFoundError:
			# TypeScript not available
			pass
		except subprocess.TimeoutExpired:
			errors.append({
				'file': str(file_path),
				'error_type': 'timeout',
				'message': 'TypeScript check timed out',
				'line': None,
				'suggestion': 'Check for complex type definitions',
				'timestamp': datetime.utcnow().isoformat()
			})
		except Exception as e:
			errors.append({
				'file': str(file_path),
				'error_type': 'check_error',
				'message': str(e),
				'line': None,
				'suggestion': 'Manual review required',
				'timestamp': datetime.utcnow().isoformat()
			})
		
		return errors
	
	async def _check_javascript_file(self, file_path: Path) -> List[Dict[str, Any]]:
		"""Check a JavaScript file for errors"""
		errors = []
		
		try:
			# Run ESLint if available
			result = subprocess.run(
				['npx', 'eslint', str(file_path)],
				capture_output=True,
				text=True,
				timeout=30
			)
			
			if result.returncode != 0:
				for line in result.stdout.split('\n'):
					if line.strip() and 'error' in line.lower():
						errors.append({
							'file': str(file_path),
							'error_type': 'linting',
							'message': line.strip(),
							'line': self._extract_line_number(line),
							'suggestion': 'Fix ESLint errors',
							'timestamp': datetime.utcnow().isoformat()
						})
		except FileNotFoundError:
			# ESLint not available
			pass
		except subprocess.TimeoutExpired:
			errors.append({
				'file': str(file_path),
				'error_type': 'timeout',
				'message': 'JavaScript check timed out',
				'line': None,
				'suggestion': 'Check for complex code',
				'timestamp': datetime.utcnow().isoformat()
			})
		except Exception as e:
			errors.append({
				'file': str(file_path),
				'error_type': 'check_error',
				'message': str(e),
				'line': None,
				'suggestion': 'Manual review required',
				'timestamp': datetime.utcnow().isoformat()
			})
		
		return errors
	
	async def _check_docker_file(self, file_path: Path) -> List[Dict[str, Any]]:
		"""Check a Docker file for errors"""
		errors = []
		
		try:
			# Run Docker build check
			result = subprocess.run(
				['docker', 'build', '--dry-run', '-f', str(file_path), '.'],
				capture_output=True,
				text=True,
				timeout=60
			)
			
			if result.returncode != 0:
				error_text = result.stderr
				for pattern in self.error_patterns['docker']:
					matches = re.findall(pattern, error_text)
					for match in matches:
						errors.append({
							'file': str(file_path),
							'error_type': 'docker',
							'message': match,
							'line': self._extract_line_number(error_text),
							'suggestion': 'Fix Docker configuration',
							'timestamp': datetime.utcnow().isoformat()
						})
		except FileNotFoundError:
			# Docker not available
			pass
		except subprocess.TimeoutExpired:
			errors.append({
				'file': str(file_path),
				'error_type': 'timeout',
				'message': 'Docker check timed out',
				'line': None,
				'suggestion': 'Check Docker configuration',
				'timestamp': datetime.utcnow().isoformat()
			})
		except Exception as e:
			errors.append({
				'file': str(file_path),
				'error_type': 'check_error',
				'message': str(e),
				'line': None,
				'suggestion': 'Manual review required',
				'timestamp': datetime.utcnow().isoformat()
			})
		
		return errors
	
	async def _check_config_file(self, file_path: Path) -> List[Dict[str, Any]]:
		"""Check a configuration file for errors"""
		errors = []
		
		try:
			if file_path.suffix == '.json':
				with open(file_path, 'r') as f:
					json.load(f)  # This will raise an exception if JSON is invalid
			elif file_path.suffix in ['.yaml', '.yml']:
				import yaml
				with open(file_path, 'r') as f:
					yaml.safe_load(f)  # This will raise an exception if YAML is invalid
		except json.JSONDecodeError as e:
			errors.append({
				'file': str(file_path),
				'error_type': 'json',
				'message': f'Invalid JSON: {str(e)}',
				'line': e.lineno,
				'suggestion': 'Fix JSON syntax',
				'timestamp': datetime.utcnow().isoformat()
			})
		except yaml.YAMLError as e:
			errors.append({
				'file': str(file_path),
				'error_type': 'yaml',
				'message': f'Invalid YAML: {str(e)}',
				'line': getattr(e, 'line', None),
				'suggestion': 'Fix YAML syntax',
				'timestamp': datetime.utcnow().isoformat()
			})
		except Exception as e:
			errors.append({
				'file': str(file_path),
				'error_type': 'config',
				'message': str(e),
				'line': None,
				'suggestion': 'Manual review required',
				'timestamp': datetime.utcnow().isoformat()
			})
		
		return errors
	
	def _extract_line_number(self, error_text: str) -> Optional[int]:
		"""Extract line number from error text"""
		line_match = re.search(r'line (\d+)', error_text)
		if line_match:
			return int(line_match.group(1))
		return None
	
	def _get_suggestion(self, error_message: str) -> str:
		"""Get suggestion for error message"""
		for error_type, suggestion in self.fix_suggestions.items():
			if error_type in error_message:
				return suggestion
		return 'Review the error and fix accordingly'
	
	async def auto_fix_errors(self, errors: Dict[str, List[Dict[str, Any]]]) -> Dict[str, List[Dict[str, Any]]]:
		"""Attempt to automatically fix common errors"""
		fixed_errors = []
		
		for error_type, error_list in errors.items():
			for error in error_list:
				if await self._try_auto_fix(error):
					fixed_errors.append(error)
					logger.info('Auto-fixed error', file=error['file'], error_type=error['error_type'])
		
		# Remove fixed errors from the original list
		for error_type, error_list in errors.items():
			errors[error_type] = [e for e in error_list if e not in fixed_errors]
		
		return errors
	
	async def _try_auto_fix(self, error: Dict[str, Any]) -> bool:
		"""Try to automatically fix an error"""
		try:
			file_path = Path(error['file'])
			error_type = error['error_type']
			
			if error_type == 'import':
				return await self._fix_import_error(file_path, error)
			elif error_type == 'syntax':
				return await self._fix_syntax_error(file_path, error)
			elif error_type == 'indentation':
				return await self._fix_indentation_error(file_path, error)
			
			return False
		except Exception as e:
			logger.error('Auto-fix failed', error=str(e))
			return False
	
	async def _fix_import_error(self, file_path: Path, error: Dict[str, Any]) -> bool:
		"""Fix import errors"""
		# This is a placeholder for import fixing logic
		# In a real implementation, you would:
		# 1. Parse the import statement
		# 2. Check if the module exists
		# 3. Suggest alternative imports
		# 4. Install missing packages
		return False
	
	async def _fix_syntax_error(self, file_path: Path, error: Dict[str, Any]) -> bool:
		"""Fix syntax errors"""
		# This is a placeholder for syntax fixing logic
		# In a real implementation, you would:
		# 1. Parse the error message
		# 2. Identify the syntax issue
		# 3. Apply appropriate fixes
		return False
	
	async def _fix_indentation_error(self, file_path: Path, error: Dict[str, Any]) -> bool:
		"""Fix indentation errors"""
		# This is a placeholder for indentation fixing logic
		# In a real implementation, you would:
		# 1. Read the file
		# 2. Fix indentation issues
		# 3. Write the corrected file
		return False
	
	def generate_error_report(self, errors: Dict[str, List[Dict[str, Any]]]) -> str:
		"""Generate a human-readable error report"""
		report = []
		report.append("# Error Report")
		report.append(f"Generated at: {datetime.utcnow().isoformat()}")
		report.append("")
		
		total_errors = sum(len(error_list) for error_list in errors.values())
		report.append(f"Total errors found: {total_errors}")
		report.append("")
		
		for error_type, error_list in errors.items():
			if error_list:
				report.append(f"## {error_type.title()} Errors ({len(error_list)})")
				report.append("")
				
				for error in error_list:
					report.append(f"### {error['file']}")
					report.append(f"- **Type**: {error['error_type']}")
					report.append(f"- **Message**: {error['message']}")
					if error['line']:
						report.append(f"- **Line**: {error['line']}")
					report.append(f"- **Suggestion**: {error['suggestion']}")
					report.append("")
		
		return "\n".join(report)

class ContinuousErrorMonitor:
	"""Continuous error monitoring service"""
	
	def __init__(self, project_root: str = '.', check_interval: int = 300):
		self.project_root = project_root
		self.check_interval = check_interval
		self.error_checker = ErrorChecker(project_root)
		self.is_running = False
		self.last_check = None
		self.error_history = []
	
	async def start_monitoring(self):
		"""Start continuous error monitoring"""
		self.is_running = True
		logger.info('Starting continuous error monitoring')
		
		while self.is_running:
			try:
				await self._run_check()
				await asyncio.sleep(self.check_interval)
			except Exception as e:
				logger.error('Error monitoring failed', error=str(e))
				await asyncio.sleep(60)  # Wait 1 minute before retrying
	
	async def stop_monitoring(self):
		"""Stop continuous error monitoring"""
		self.is_running = False
		logger.info('Stopped continuous error monitoring')
	
	async def _run_check(self):
		"""Run a single error check"""
		logger.info('Running error check')
		
		errors = await self.error_checker.check_all_files()
		
		# Try to auto-fix errors
		errors = await self.error_checker.auto_fix_errors(errors)
		
		# Log errors
		total_errors = sum(len(error_list) for error_list in errors.values())
		if total_errors > 0:
			logger.warning('Errors found', count=total_errors)
			
			# Generate and save report
			report = self.error_checker.generate_error_report(errors)
			report_path = Path(self.project_root) / 'error_report.md'
			with open(report_path, 'w') as f:
				f.write(report)
			
			# Store in history
			self.error_history.append({
				'timestamp': datetime.utcnow().isoformat(),
				'errors': errors,
				'total_count': total_errors
			})
			
			# Keep only last 10 checks
			if len(self.error_history) > 10:
				self.error_history = self.error_history[-10:]
		else:
			logger.info('No errors found')
		
		self.last_check = datetime.utcnow()
	
	async def get_error_summary(self) -> Dict[str, Any]:
		"""Get error summary"""
		return {
			'last_check': self.last_check.isoformat() if self.last_check else None,
			'is_running': self.is_running,
			'recent_errors': self.error_history[-5:] if self.error_history else [],
			'total_checks': len(self.error_history)
		}

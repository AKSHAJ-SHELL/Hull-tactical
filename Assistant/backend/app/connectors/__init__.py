from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Any
import asyncio
import aiohttp
import structlog
from datetime import datetime, timedelta
import json

logger = structlog.get_logger()

class BaseConnector(ABC):
	"""Base class for all external service connectors"""
	
	def __init__(self, credentials: Dict[str, Any]):
		self.credentials = credentials
		self.last_sync = None
		self.is_active = True
	
	@abstractmethod
	async def authenticate(self) -> bool:
		"""Authenticate with the external service"""
		pass
	
	@abstractmethod
	async def fetch_messages(self, since: Optional[datetime] = None) -> List[Dict[str, Any]]:
		"""Fetch messages from the external service"""
		pass
	
	@abstractmethod
	async def send_message(self, message: Dict[str, Any]) -> bool:
		"""Send a message via the external service"""
		pass
	
	@abstractmethod
	async def get_user_info(self) -> Dict[str, Any]:
		"""Get user information from the external service"""
		pass
	
	async def sync(self) -> List[Dict[str, Any]]:
		"""Sync data from external service"""
		try:
			if not await self.authenticate():
				logger.error('Authentication failed', connector=self.__class__.__name__)
				return []
			
			messages = await self.fetch_messages(self.last_sync)
			self.last_sync = datetime.utcnow()
			
			logger.info('Sync completed', connector=self.__class__.__name__, count=len(messages))
			return messages
			
		except Exception as e:
			logger.error('Sync failed', connector=self.__class__.__name__, error=str(e))
			return []

class GmailConnector(BaseConnector):
	"""Gmail API connector"""
	
	def __init__(self, credentials: Dict[str, Any]):
		super().__init__(credentials)
		self.api_base = 'https://gmail.googleapis.com/gmail/v1'
		self.access_token = credentials.get('access_token')
		self.refresh_token = credentials.get('refresh_token')
		self.client_id = credentials.get('client_id')
		self.client_secret = credentials.get('client_secret')
	
	async def authenticate(self) -> bool:
		"""Authenticate with Gmail API"""
		try:
			if not self.access_token:
				return False
			
			# Test the token
			async with aiohttp.ClientSession() as session:
				headers = {'Authorization': f'Bearer {self.access_token}'}
				async with session.get(f'{self.api_base}/users/me/profile', headers=headers) as response:
					if response.status == 200:
						return True
					elif response.status == 401:
						# Token expired, try to refresh
						return await self._refresh_token()
			
			return False
		except Exception as e:
			logger.error('Gmail authentication failed', error=str(e))
			return False
	
	async def _refresh_token(self) -> bool:
		"""Refresh access token"""
		try:
			async with aiohttp.ClientSession() as session:
				data = {
					'client_id': self.client_id,
					'client_secret': self.client_secret,
					'refresh_token': self.refresh_token,
					'grant_type': 'refresh_token'
				}
				
				async with session.post('https://oauth2.googleapis.com/token', data=data) as response:
					if response.status == 200:
						token_data = await response.json()
						self.access_token = token_data['access_token']
						return True
			
			return False
		except Exception as e:
			logger.error('Token refresh failed', error=str(e))
			return False
	
	async def fetch_messages(self, since: Optional[datetime] = None) -> List[Dict[str, Any]]:
		"""Fetch messages from Gmail"""
		try:
			async with aiohttp.ClientSession() as session:
				headers = {'Authorization': f'Bearer {self.access_token}'}
				
				# Build query
				query = 'in:inbox'
				if since:
					query += f' after:{int(since.timestamp())}'
				
				# Get message list
				url = f'{self.api_base}/users/me/messages'
				params = {'q': query, 'maxResults': 50}
				
				async with session.get(url, headers=headers, params=params) as response:
					if response.status != 200:
						return []
					
					data = await response.json()
					messages = []
					
					# Fetch full message details
					for msg in data.get('messages', []):
						msg_detail = await self._get_message_detail(session, headers, msg['id'])
						if msg_detail:
							messages.append(msg_detail)
					
					return messages
		except Exception as e:
			logger.error('Failed to fetch Gmail messages', error=str(e))
			return []
	
	async def _get_message_detail(self, session: aiohttp.ClientSession, headers: Dict, message_id: str) -> Optional[Dict]:
		"""Get detailed message information"""
		try:
			url = f'{self.api_base}/users/me/messages/{message_id}'
			params = {'format': 'full'}
			
			async with session.get(url, headers=headers, params=params) as response:
				if response.status != 200:
					return None
				
				data = await response.json()
				
				# Parse headers
				headers_dict = {}
				for header in data.get('payload', {}).get('headers', []):
					headers_dict[header['name'].lower()] = header['value']
				
				# Extract body
				body = self._extract_body(data.get('payload', {}))
				
				return {
					'id': message_id,
					'source': 'gmail',
					'source_id': message_id,
					'subject': headers_dict.get('subject', ''),
					'body': body,
					'sender': headers_dict.get('from', ''),
					'recipient': headers_dict.get('to', ''),
					'received_at': datetime.fromtimestamp(int(data['internalDate']) / 1000),
					'metadata': {
						'thread_id': data.get('threadId'),
						'labels': data.get('labelIds', []),
						'headers': headers_dict
					}
				}
		except Exception as e:
			logger.error('Failed to get message detail', error=str(e))
			return None
	
	def _extract_body(self, payload: Dict) -> str:
		"""Extract message body from payload"""
		if 'parts' in payload:
			# Multipart message
			for part in payload['parts']:
				if part.get('mimeType') == 'text/plain':
					data = part.get('body', {}).get('data', '')
					if data:
						import base64
						return base64.urlsafe_b64decode(data).decode('utf-8')
		else:
			# Single part message
			if payload.get('mimeType') == 'text/plain':
				data = payload.get('body', {}).get('data', '')
				if data:
					import base64
					return base64.urlsafe_b64decode(data).decode('utf-8')
		
		return ''
	
	async def send_message(self, message: Dict[str, Any]) -> bool:
		"""Send message via Gmail"""
		try:
			async with aiohttp.ClientSession() as session:
				headers = {'Authorization': f'Bearer {self.access_token}'}
				
				# Create message
				msg_data = {
					'raw': self._create_message_raw(message)
				}
				
				url = f'{self.api_base}/users/me/messages/send'
				async with session.post(url, headers=headers, json=msg_data) as response:
					return response.status == 200
		except Exception as e:
			logger.error('Failed to send Gmail message', error=str(e))
			return False
	
	def _create_message_raw(self, message: Dict[str, Any]) -> str:
		"""Create raw message for Gmail API"""
		import base64
		from email.mime.text import MIMEText
		
		msg = MIMEText(message['body'])
		msg['To'] = message['recipient']
		msg['From'] = message.get('sender', '')
		msg['Subject'] = message.get('subject', '')
		
		return base64.urlsafe_b64encode(msg.as_bytes()).decode('utf-8')
	
	async def get_user_info(self) -> Dict[str, Any]:
		"""Get Gmail user information"""
		try:
			async with aiohttp.ClientSession() as session:
				headers = {'Authorization': f'Bearer {self.access_token}'}
				
				async with session.get(f'{self.api_base}/users/me/profile', headers=headers) as response:
					if response.status == 200:
						data = await response.json()
						return {
							'email': data.get('emailAddress'),
							'name': data.get('displayName'),
							'messages_total': data.get('messagesTotal'),
							'threads_total': data.get('threadsTotal')
						}
		except Exception as e:
			logger.error('Failed to get Gmail user info', error=str(e))
		
		return {}

class LinkedInConnector(BaseConnector):
	"""LinkedIn API connector"""
	
	def __init__(self, credentials: Dict[str, Any]):
		super().__init__(credentials)
		self.api_base = 'https://api.linkedin.com/v2'
		self.access_token = credentials.get('access_token')
	
	async def authenticate(self) -> bool:
		"""Authenticate with LinkedIn API"""
		try:
			if not self.access_token:
				return False
			
			async with aiohttp.ClientSession() as session:
				headers = {'Authorization': f'Bearer {self.access_token}'}
				async with session.get(f'{self.api_base}/me', headers=headers) as response:
					return response.status == 200
		except Exception as e:
			logger.error('LinkedIn authentication failed', error=str(e))
			return False
	
	async def fetch_messages(self, since: Optional[datetime] = None) -> List[Dict[str, Any]]:
		"""Fetch messages from LinkedIn"""
		try:
			async with aiohttp.ClientSession() as session:
				headers = {'Authorization': f'Bearer {self.access_token}'}
				
				# Get conversations
				url = f'{self.api_base}/messaging/conversations'
				params = {'count': 50}
				
				async with session.get(url, headers=headers, params=params) as response:
					if response.status != 200:
						return []
					
					data = await response.json()
					messages = []
					
					# Process conversations
					for conversation in data.get('elements', []):
						conv_messages = await self._get_conversation_messages(session, headers, conversation['id'])
						messages.extend(conv_messages)
					
					return messages
		except Exception as e:
			logger.error('Failed to fetch LinkedIn messages', error=str(e))
			return []
	
	async def _get_conversation_messages(self, session: aiohttp.ClientSession, headers: Dict, conversation_id: str) -> List[Dict]:
		"""Get messages from a conversation"""
		try:
			url = f'{self.api_base}/messaging/conversations/{conversation_id}/events'
			params = {'count': 50}
			
			async with session.get(url, headers=headers, params=params) as response:
				if response.status != 200:
					return []
				
				data = await response.json()
				messages = []
				
				for event in data.get('elements', []):
					if event.get('eventType') == 'MESSAGES_CREATED':
						for message in event.get('messages', []):
							messages.append({
								'id': message['id'],
								'source': 'linkedin',
								'source_id': message['id'],
								'subject': f"LinkedIn Message from {message.get('from', {}).get('name', 'Unknown')}",
								'body': message.get('body', {}).get('text', ''),
								'sender': message.get('from', {}).get('name', 'Unknown'),
								'recipient': message.get('to', [{}])[0].get('name', 'Unknown'),
								'received_at': datetime.fromtimestamp(message['createdAt'] / 1000),
								'metadata': {
									'conversation_id': conversation_id,
									'event_type': event['eventType']
								}
							})
				
				return messages
		except Exception as e:
			logger.error('Failed to get LinkedIn conversation messages', error=str(e))
			return []
	
	async def send_message(self, message: Dict[str, Any]) -> bool:
		"""Send message via LinkedIn"""
		# LinkedIn messaging requires specific conversation context
		# This is a simplified implementation
		return False
	
	async def get_user_info(self) -> Dict[str, Any]:
		"""Get LinkedIn user information"""
		try:
			async with aiohttp.ClientSession() as session:
				headers = {'Authorization': f'Bearer {self.access_token}'}
				
				async with session.get(f'{self.api_base}/me', headers=headers) as response:
					if response.status == 200:
						data = await response.json()
						return {
							'name': f"{data.get('firstName', '')} {data.get('lastName', '')}",
							'email': data.get('emailAddress'),
							'profile_url': data.get('publicProfileUrl')
						}
		except Exception as e:
			logger.error('Failed to get LinkedIn user info', error=str(e))
		
		return {}

class SlackConnector(BaseConnector):
	"""Slack API connector"""
	
	def __init__(self, credentials: Dict[str, Any]):
		super().__init__(credentials)
		self.api_base = 'https://slack.com/api'
		self.bot_token = credentials.get('bot_token')
		self.user_token = credentials.get('user_token')
	
	async def authenticate(self) -> bool:
		"""Authenticate with Slack API"""
		try:
			if not self.bot_token:
				return False
			
			async with aiohttp.ClientSession() as session:
				headers = {'Authorization': f'Bearer {self.bot_token}'}
				async with session.get(f'{self.api_base}/auth.test', headers=headers) as response:
					if response.status == 200:
						data = await response.json()
						return data.get('ok', False)
		except Exception as e:
			logger.error('Slack authentication failed', error=str(e))
			return False
	
	async def fetch_messages(self, since: Optional[datetime] = None) -> List[Dict[str, Any]]:
		"""Fetch messages from Slack"""
		try:
			async with aiohttp.ClientSession() as session:
				headers = {'Authorization': f'Bearer {self.bot_token}'}
				
				# Get channels
				channels_url = f'{self.api_base}/conversations.list'
				async with session.get(channels_url, headers=headers) as response:
					if response.status != 200:
						return []
					
					channels_data = await response.json()
					messages = []
					
					# Get messages from each channel
					for channel in channels_data.get('channels', []):
						channel_messages = await self._get_channel_messages(session, headers, channel['id'], since)
						messages.extend(channel_messages)
					
					return messages
		except Exception as e:
			logger.error('Failed to fetch Slack messages', error=str(e))
			return []
	
	async def _get_channel_messages(self, session: aiohttp.ClientSession, headers: Dict, channel_id: str, since: Optional[datetime]) -> List[Dict]:
		"""Get messages from a Slack channel"""
		try:
			url = f'{self.api_base}/conversations.history'
			params = {'channel': channel_id, 'limit': 50}
			
			if since:
				params['oldest'] = str(int(since.timestamp()))
			
			async with session.get(url, headers=headers, params=params) as response:
				if response.status != 200:
					return []
				
				data = await response.json()
				messages = []
				
				for msg in data.get('messages', []):
					if msg.get('type') == 'message' and not msg.get('bot_id'):
						messages.append({
							'id': msg['ts'],
							'source': 'slack',
							'source_id': msg['ts'],
							'subject': f"Slack message in #{msg.get('channel', 'unknown')}",
							'body': msg.get('text', ''),
							'sender': msg.get('user', 'Unknown'),
							'recipient': msg.get('channel', 'Unknown'),
							'received_at': datetime.fromtimestamp(float(msg['ts'])),
							'metadata': {
								'channel_id': channel_id,
								'thread_ts': msg.get('thread_ts'),
								'reactions': msg.get('reactions', [])
							}
						})
				
				return messages
		except Exception as e:
			logger.error('Failed to get Slack channel messages', error=str(e))
			return []
	
	async def send_message(self, message: Dict[str, Any]) -> bool:
		"""Send message via Slack"""
		try:
			async with aiohttp.ClientSession() as session:
				headers = {'Authorization': f'Bearer {self.bot_token}'}
				
				data = {
					'channel': message.get('recipient'),
					'text': message.get('body', ''),
					'username': 'AI Secretary'
				}
				
				url = f'{self.api_base}/chat.postMessage'
				async with session.post(url, headers=headers, json=data) as response:
					return response.status == 200
		except Exception as e:
			logger.error('Failed to send Slack message', error=str(e))
			return False
	
	async def get_user_info(self) -> Dict[str, Any]:
		"""Get Slack user information"""
		try:
			async with aiohttp.ClientSession() as session:
				headers = {'Authorization': f'Bearer {self.bot_token}'}
				
				async with session.get(f'{self.api_base}/auth.test', headers=headers) as response:
					if response.status == 200:
						data = await response.json()
						return {
							'team': data.get('team'),
							'user': data.get('user'),
							'url': data.get('url')
						}
		except Exception as e:
			logger.error('Failed to get Slack user info', error=str(e))
		
		return {}

class SMSConnector(BaseConnector):
	"""SMS connector (placeholder for Twilio or similar service)"""
	
	def __init__(self, credentials: Dict[str, Any]):
		super().__init__(credentials)
		self.account_sid = credentials.get('account_sid')
		self.auth_token = credentials.get('auth_token')
		self.phone_number = credentials.get('phone_number')
	
	async def authenticate(self) -> bool:
		"""Authenticate with SMS service"""
		# Placeholder implementation
		return bool(self.account_sid and self.auth_token)
	
	async def fetch_messages(self, since: Optional[datetime] = None) -> List[Dict[str, Any]]:
		"""Fetch SMS messages"""
		# Placeholder implementation
		return []
	
	async def send_message(self, message: Dict[str, Any]) -> bool:
		"""Send SMS message"""
		# Placeholder implementation
		return False
	
	async def get_user_info(self) -> Dict[str, Any]:
		"""Get SMS service user information"""
		return {'phone_number': self.phone_number}

class ConnectorManager:
	"""Manages all external service connectors"""
	
	def __init__(self):
		self.connectors: Dict[str, BaseConnector] = {}
	
	def add_connector(self, service: str, connector: BaseConnector):
		"""Add a connector for a service"""
		self.connectors[service] = connector
	
	async def sync_all(self) -> Dict[str, List[Dict[str, Any]]]:
		"""Sync all active connectors"""
		results = {}
		
		for service, connector in self.connectors.items():
			if connector.is_active:
				try:
					messages = await connector.sync()
					results[service] = messages
				except Exception as e:
					logger.error('Connector sync failed', service=service, error=str(e))
					results[service] = []
		
		return results
	
	async def sync_service(self, service: str) -> List[Dict[str, Any]]:
		"""Sync a specific service"""
		if service in self.connectors:
			connector = self.connectors[service]
			if connector.is_active:
				return await connector.sync()
		return []
	
	def get_connector(self, service: str) -> Optional[BaseConnector]:
		"""Get a specific connector"""
		return self.connectors.get(service)
	
	def list_services(self) -> List[str]:
		"""List all available services"""
		return list(self.connectors.keys())

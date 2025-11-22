import React, { useState, useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
	ChatBubbleLeftRightIcon,
	PaperAirplaneIcon,
	SparklesIcon,
	XMarkIcon,
	MicrophoneIcon,
	StopIcon
} from '@heroicons/react/24/outline'
import { toast } from '../utils/toast'
import api from '../lib/api'

interface ChatMessage {
	id: string
	message: string
	sender: 'user' | 'ai'
	timestamp: string
	intent?: string
	actions?: Array<{
		type: string
		description: string
		data: any
	}>
	suggestions?: string[]
}

interface ConversationalSecretaryProps {
	isOpen: boolean
	onClose: () => void
}

const ConversationalSecretary: React.FC<ConversationalSecretaryProps> = ({ isOpen, onClose }) => {
	const [messages, setMessages] = useState<ChatMessage[]>([])
	const [inputMessage, setInputMessage] = useState('')
	const [isLoading, setIsLoading] = useState(false)
	const [isRecording, setIsRecording] = useState(false)
	const [suggestions, setSuggestions] = useState<string[]>([])
	const messagesEndRef = useRef<HTMLDivElement>(null)
	const wsRef = useRef<WebSocket | null>(null)

	// Initialize chat with welcome message
	useEffect(() => {
		if (isOpen && messages.length === 0) {
			const welcomeMessage: ChatMessage = {
				id: 'welcome',
				message: "Hello! I'm your AI Secretary. I can help you manage your schedule, tasks, and messages. What would you like assistance with today?",
				sender: 'ai',
				timestamp: new Date().toISOString(),
				suggestions: [
					"Show my daily summary",
					"Check my schedule",
					"Review my tasks",
					"What urgent messages do I have?"
				]
			}
			setMessages([welcomeMessage])
			loadSuggestions()
		}
	}, [isOpen])

	// Auto-scroll to bottom when new messages arrive
	useEffect(() => {
		messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
	}, [messages])

	// Load contextual suggestions
	const loadSuggestions = async () => {
		try {
			const response = await api.get('/api/v1/chat/suggestions')
			setSuggestions(response.data.suggestions)
		} catch (error) {
			console.error('Error loading suggestions:', error)
		}
	}

	// Send message via WebSocket or HTTP fallback
	const sendMessage = async (message: string) => {
		if (!message.trim()) return

		const userMessage: ChatMessage = {
			id: Date.now().toString(),
			message: message.trim(),
			sender: 'user',
			timestamp: new Date().toISOString()
		}

		setMessages(prev => [...prev, userMessage])
		setInputMessage('')
		setIsLoading(true)

		try {
			// Try WebSocket first
			if (wsRef.current?.readyState === WebSocket.OPEN) {
				wsRef.current.send(JSON.stringify({ message: message.trim() }))
			} else {
				// Fallback to HTTP
				const response = await api.post('/api/v1/chat/message', {
					message: message.trim(),
					user_id: '1' // Mock user ID since we bypassed auth
				})

				const aiMessage: ChatMessage = {
					id: (Date.now() + 1).toString(),
					message: response.data.message,
					sender: 'ai',
					timestamp: response.data.timestamp,
					intent: response.data.intent,
					actions: response.data.actions,
					suggestions: response.data.suggestions
				}

				setMessages(prev => [...prev, aiMessage])
				setSuggestions(response.data.suggestions || [])
				setIsLoading(false)
			}
		} catch (error) {
			console.error('Error sending message:', error)
			// Add error message to chat
			const errorMessage: ChatMessage = {
				id: (Date.now() + 2).toString(),
				message: "I'm sorry, I'm having trouble connecting right now. Please try again in a moment.",
				sender: 'ai',
				timestamp: new Date().toISOString()
			}
			setMessages(prev => [...prev, errorMessage])
			setIsLoading(false)
		}
	}

	// Handle suggestion click
	const handleSuggestionClick = (suggestion: string) => {
		sendMessage(suggestion)
	}

	// Handle action execution
	const handleActionClick = async (action: any) => {
		try {
			if (action.type === 'create_task') {
				// Open task creation modal or navigate to task form
				toast.success('Opening task creation form...')
			} else if (action.type === 'schedule_meeting') {
				// Open meeting scheduling modal
				toast.success('Opening meeting scheduler...')
			}
		} catch (error) {
			toast.error('Failed to execute action')
		}
	}

	// Voice recording functionality (placeholder)
	const startRecording = () => {
		setIsRecording(true)
		toast.info('Voice recording started')
		// TODO: Implement actual voice recording
	}

	const stopRecording = () => {
		setIsRecording(false)
		toast.info('Voice recording stopped')
		// TODO: Process recorded audio
	}

	// Initialize WebSocket connection
	useEffect(() => {
		if (isOpen) {
			// Try to connect to WebSocket
			const connectWebSocket = () => {
				try {
					const ws = new WebSocket(`ws://localhost:8000/api/v1/chat/ws/1`)
					
					ws.onopen = () => {
						console.log('WebSocket connected')
					}

					ws.onmessage = (event) => {
						const data = JSON.parse(event.data)
						const aiMessage: ChatMessage = {
							id: Date.now().toString(),
							message: data.message,
							sender: 'ai',
							timestamp: data.timestamp,
							intent: data.intent,
							actions: data.actions,
							suggestions: data.suggestions
						}
						setMessages(prev => [...prev, aiMessage])
						setSuggestions(data.suggestions || [])
						setIsLoading(false)
					}

					ws.onclose = () => {
						console.log('WebSocket disconnected')
					}

					ws.onerror = (error) => {
						console.log('WebSocket error:', error)
						// WebSocket failed, will use HTTP fallback
					}

					wsRef.current = ws
				} catch (error) {
					console.log('Failed to create WebSocket:', error)
					// Will use HTTP fallback
				}
			}

			connectWebSocket()

			return () => {
				if (wsRef.current) {
					wsRef.current.close()
				}
			}
		}
	}, [isOpen])

	if (!isOpen) return null

	return (
		<motion.div
			initial={{ opacity: 0 }}
			animate={{ opacity: 1 }}
			exit={{ opacity: 0 }}
			className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4"
		>
			<motion.div
				initial={{ scale: 0.9, opacity: 0 }}
				animate={{ scale: 1, opacity: 1 }}
				exit={{ scale: 0.9, opacity: 0 }}
				className="bg-white dark:bg-gray-800 rounded-2xl shadow-2xl w-full max-w-2xl h-[600px] flex flex-col"
			>
				{/* Header */}
				<div className="flex items-center justify-between p-6 border-b border-gray-200 dark:border-gray-700">
					<div className="flex items-center space-x-3">
						<div className="w-10 h-10 bg-gradient-to-r from-blue-500 to-purple-600 rounded-xl flex items-center justify-center">
							<SparklesIcon className="w-6 h-6 text-white" />
						</div>
						<div>
							<h2 className="text-xl font-bold text-gray-900 dark:text-white">
								AI Secretary
							</h2>
							<p className="text-sm text-gray-500 dark:text-gray-400">
								Your intelligent assistant
							</p>
						</div>
					</div>
					<button
						onClick={onClose}
						className="p-2 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg transition-colors"
					>
						<XMarkIcon className="w-6 h-6 text-gray-500" />
					</button>
				</div>

				{/* Messages */}
				<div className="flex-1 overflow-y-auto p-6 space-y-4">
					<AnimatePresence>
						{messages.map((message) => (
							<motion.div
								key={message.id}
								initial={{ opacity: 0, y: 20 }}
								animate={{ opacity: 1, y: 0 }}
								exit={{ opacity: 0, y: -20 }}
								className={`flex ${message.sender === 'user' ? 'justify-end' : 'justify-start'}`}
							>
								<div
									className={`max-w-[80%] rounded-2xl px-4 py-3 ${
										message.sender === 'user'
											? 'bg-blue-500 text-white'
											: 'bg-gray-100 dark:bg-gray-700 text-gray-900 dark:text-white'
									}`}
								>
									<p className="text-sm">{message.message}</p>
									<p className="text-xs opacity-70 mt-1">
										{new Date(message.timestamp).toLocaleTimeString()}
									</p>
									
									{/* Actions */}
									{message.actions && message.actions.length > 0 && (
										<div className="mt-3 space-y-2">
											{message.actions.map((action, index) => (
												<button
													key={index}
													onClick={() => handleActionClick(action)}
													className="block w-full text-left px-3 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-xs transition-colors"
												>
													{action.description}
												</button>
											))}
										</div>
									)}
								</div>
							</motion.div>
						))}
					</AnimatePresence>
					
					{isLoading && (
						<motion.div
							initial={{ opacity: 0 }}
							animate={{ opacity: 1 }}
							className="flex justify-start"
						>
							<div className="bg-gray-100 dark:bg-gray-700 rounded-2xl px-4 py-3">
								<div className="flex space-x-1">
									<div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
									<div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
									<div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
								</div>
							</div>
						</motion.div>
					)}
					
					<div ref={messagesEndRef} />
				</div>

				{/* Suggestions */}
				{suggestions.length > 0 && (
					<div className="px-6 py-3 border-t border-gray-200 dark:border-gray-700">
						<div className="flex flex-wrap gap-2">
							{suggestions.map((suggestion, index) => (
								<button
									key={index}
									onClick={() => handleSuggestionClick(suggestion)}
									className="px-3 py-1 bg-blue-50 dark:bg-blue-900/20 text-blue-600 dark:text-blue-400 rounded-full text-xs hover:bg-blue-100 dark:hover:bg-blue-900/30 transition-colors"
								>
									{suggestion}
								</button>
							))}
						</div>
					</div>
				)}

				{/* Input */}
				<div className="p-6 border-t border-gray-200 dark:border-gray-700">
					<div className="flex items-center space-x-3">
						<div className="flex-1 relative">
							<input
								type="text"
								value={inputMessage}
								onChange={(e) => setInputMessage(e.target.value)}
								onKeyPress={(e) => e.key === 'Enter' && sendMessage(inputMessage)}
								placeholder="Ask me anything..."
								className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-xl bg-white dark:bg-gray-700 text-gray-900 dark:text-white placeholder-gray-500 dark:placeholder-gray-400 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
								disabled={isLoading}
							/>
						</div>
						
						{/* Voice Recording Button */}
						<button
							onClick={isRecording ? stopRecording : startRecording}
							className={`p-3 rounded-xl transition-colors ${
								isRecording 
									? 'bg-red-500 hover:bg-red-600 text-white' 
									: 'bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 text-gray-600 dark:text-gray-300'
							}`}
						>
							{isRecording ? (
								<StopIcon className="w-5 h-5" />
							) : (
								<MicrophoneIcon className="w-5 h-5" />
							)}
						</button>
						
						{/* Send Button */}
						<button
							onClick={() => sendMessage(inputMessage)}
							disabled={!inputMessage.trim() || isLoading}
							className="p-3 bg-blue-500 hover:bg-blue-600 disabled:bg-gray-300 disabled:cursor-not-allowed text-white rounded-xl transition-colors"
						>
							<PaperAirplaneIcon className="w-5 h-5" />
						</button>
					</div>
				</div>
			</motion.div>
		</motion.div>
	)
}

export default ConversationalSecretary

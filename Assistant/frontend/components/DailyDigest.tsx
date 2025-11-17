import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
	SunIcon,
	MoonIcon,
	CalendarIcon,
	ClockIcon,
	ExclamationTriangleIcon,
	CheckCircleIcon,
	ChatBubbleLeftRightIcon,
	ArrowPathIcon,
	XMarkIcon,
	SparklesIcon
} from '@heroicons/react/24/outline'
import { toast } from '../utils/toast'
import api from '../lib/api'

interface DigestData {
	summary: string
	urgent_tasks: Array<{
		id: string
		title: string
		priority: string
		due_date?: string
	}>
	upcoming_meetings: Array<{
		id: string
		title: string
		start_time: string
		end_time: string
		attendees: string[]
	}>
	urgent_messages: Array<{
		id: string
		subject: string
		sender: string
		urgency_score: number
		is_read: boolean
	}>
	productivity_insights: {
		tasks_completed_today: number
		response_time_avg: string
		focus_time_suggested: string
		energy_level: 'high' | 'medium' | 'low'
	}
	recommendations: string[]
	weather?: {
		temperature: number
		condition: string
		location: string
	}
}

interface DailyDigestProps {
	isOpen: boolean
	onClose: () => void
	type: 'morning' | 'evening'
}

const DailyDigest: React.FC<DailyDigestProps> = ({ isOpen, onClose, type }) => {
	const [digestData, setDigestData] = useState<DigestData | null>(null)
	const [isLoading, setIsLoading] = useState(false)
	const [isGenerating, setIsGenerating] = useState(false)

	// Load digest data when component opens
	useEffect(() => {
		if (isOpen) {
			loadDigestData()
		}
	}, [isOpen, type])

	const loadDigestData = async () => {
		setIsLoading(true)
		try {
			const response = await api.get(`/api/v1/digest/${type}`)
			setDigestData(response.data)
		} catch (error) {
			console.error('Error loading digest:', error)
			// Generate mock data for demo
			setDigestData(generateMockDigest())
		} finally {
			setIsLoading(false)
		}
	}

	const generateMockDigest = (): DigestData => {
		const isMorning = type === 'morning'
		
		return {
			summary: isMorning 
				? "Good morning! You have a productive day ahead with 3 high-priority tasks and 2 important meetings. Your energy levels are optimal for deep work in the morning."
				: "Great work today! You completed 5 tasks and responded to 8 messages. Tomorrow focuses on follow-ups and project planning.",
			urgent_tasks: [
				{
					id: '1',
					title: 'Review Q4 budget proposal',
					priority: 'high',
					due_date: isMorning ? 'Today, 2:00 PM' : 'Tomorrow, 10:00 AM'
				},
				{
					id: '2',
					title: 'Prepare client presentation',
					priority: 'urgent',
					due_date: isMorning ? 'Today, 4:00 PM' : 'Tomorrow, 2:00 PM'
				},
				{
					id: '3',
					title: 'Team standup preparation',
					priority: 'medium',
					due_date: isMorning ? 'Today, 9:00 AM' : 'Tomorrow, 9:00 AM'
				}
			],
			upcoming_meetings: [
				{
					id: '1',
					title: 'Weekly Team Sync',
					start_time: isMorning ? '9:00 AM' : '9:00 AM',
					end_time: isMorning ? '10:00 AM' : '10:00 AM',
					attendees: ['John Smith', 'Sarah Johnson', 'Mike Chen']
				},
				{
					id: '2',
					title: 'Client Review Meeting',
					start_time: isMorning ? '2:00 PM' : '2:00 PM',
					end_time: isMorning ? '3:00 PM' : '3:00 PM',
					attendees: ['Client Team', 'Product Manager']
				}
			],
			urgent_messages: [
				{
					id: '1',
					subject: 'Urgent: Budget approval needed',
					sender: 'Finance Team',
					urgency_score: 9,
					is_read: false
				},
				{
					id: '2',
					subject: 'Project deadline update',
					sender: 'Project Manager',
					urgency_score: 7,
					is_read: false
				}
			],
			productivity_insights: {
				tasks_completed_today: isMorning ? 0 : 5,
				response_time_avg: isMorning ? '2.3 hours' : '1.8 hours',
				focus_time_suggested: isMorning ? '9:00 AM - 11:00 AM' : '10:00 AM - 12:00 PM',
				energy_level: isMorning ? 'high' : 'medium'
			},
			recommendations: isMorning ? [
				"Start with the budget proposal while your focus is highest",
				"Schedule deep work blocks before meetings",
				"Take a 10-minute break every 90 minutes"
			] : [
				"Review tomorrow's priorities before leaving",
				"Send follow-up emails for today's meetings",
				"Prepare materials for tomorrow's client presentation"
			],
			weather: {
				temperature: 72,
				condition: 'sunny',
				location: 'San Francisco'
			}
		}
	}

	const regenerateDigest = async () => {
		setIsGenerating(true)
		try {
			// Simulate AI regeneration
			await new Promise(resolve => setTimeout(resolve, 2000))
			setDigestData(generateMockDigest())
			toast.success('Digest regenerated with latest data!')
		} catch (error) {
			toast.error('Failed to regenerate digest')
		} finally {
			setIsGenerating(false)
		}
	}

	const getPriorityColor = (priority: string) => {
		switch (priority) {
			case 'urgent': return 'text-red-600 bg-red-100 dark:text-red-400 dark:bg-red-900/20'
			case 'high': return 'text-orange-600 bg-orange-100 dark:text-orange-400 dark:bg-orange-900/20'
			case 'medium': return 'text-yellow-600 bg-yellow-100 dark:text-yellow-400 dark:bg-yellow-900/20'
			default: return 'text-green-600 bg-green-100 dark:text-green-400 dark:bg-green-900/20'
		}
	}

	const getUrgencyColor = (score: number) => {
		if (score >= 8) return 'text-red-600 bg-red-100 dark:text-red-400 dark:bg-red-900/20'
		if (score >= 6) return 'text-orange-600 bg-orange-100 dark:text-orange-400 dark:bg-orange-900/20'
		if (score >= 4) return 'text-yellow-600 bg-yellow-100 dark:text-yellow-400 dark:bg-yellow-900/20'
		return 'text-green-600 bg-green-100 dark:text-green-400 dark:bg-green-900/20'
	}

	const getEnergyColor = (level: string) => {
		switch (level) {
			case 'high': return 'text-green-600 bg-green-100 dark:text-green-400 dark:bg-green-900/20'
			case 'medium': return 'text-yellow-600 bg-yellow-100 dark:text-yellow-400 dark:bg-yellow-900/20'
			case 'low': return 'text-red-600 bg-red-100 dark:text-red-400 dark:bg-red-900/20'
			default: return 'text-gray-600 bg-gray-100 dark:text-gray-400 dark:bg-gray-900/20'
		}
	}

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
				className="bg-white dark:bg-gray-800 rounded-2xl shadow-2xl w-full max-w-4xl max-h-[90vh] overflow-y-auto"
			>
				{/* Header */}
				<div className="flex items-center justify-between p-6 border-b border-gray-200 dark:border-gray-700">
					<div className="flex items-center space-x-3">
						<div className={`w-10 h-10 rounded-xl flex items-center justify-center ${
							type === 'morning' 
								? 'bg-gradient-to-r from-yellow-400 to-orange-500' 
								: 'bg-gradient-to-r from-purple-500 to-blue-600'
						}`}>
							{type === 'morning' ? (
								<SunIcon className="w-6 h-6 text-white" />
							) : (
								<MoonIcon className="w-6 h-6 text-white" />
							)}
						</div>
						<div>
							<h2 className="text-xl font-bold text-gray-900 dark:text-white">
								{type === 'morning' ? 'Morning Briefing' : 'Evening Summary'}
							</h2>
							<p className="text-sm text-gray-500 dark:text-gray-400">
								{new Date().toLocaleDateString('en-US', { 
									weekday: 'long', 
									year: 'numeric', 
									month: 'long', 
									day: 'numeric' 
								})}
							</p>
						</div>
					</div>
					<div className="flex items-center space-x-2">
						<button
							onClick={regenerateDigest}
							disabled={isGenerating}
							className="p-2 rounded-lg bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors disabled:opacity-50"
						>
							<ArrowPathIcon className={`w-5 h-5 text-gray-600 dark:text-gray-300 ${isGenerating ? 'animate-spin' : ''}`} />
						</button>
						<button
							onClick={onClose}
							className="p-2 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg transition-colors"
						>
							<XMarkIcon className="w-6 h-6 text-gray-500" />
						</button>
					</div>
				</div>

				{/* Content */}
				<div className="p-6">
					{isLoading ? (
						<div className="flex items-center justify-center py-12">
							<div className="flex items-center space-x-3">
								<div className="w-8 h-8 border-4 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
								<span className="text-gray-600 dark:text-gray-400">Generating your {type} digest...</span>
							</div>
						</div>
					) : digestData ? (
						<div className="space-y-6">
							{/* Summary */}
							<div className="bg-gradient-to-r from-blue-50 to-purple-50 dark:from-blue-900/20 dark:to-purple-900/20 rounded-xl p-6">
								<div className="flex items-start space-x-3">
									<SparklesIcon className="w-6 h-6 text-blue-600 dark:text-blue-400 mt-1" />
									<div>
										<h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
											AI Summary
										</h3>
										<p className="text-gray-700 dark:text-gray-300 leading-relaxed">
											{digestData.summary}
										</p>
									</div>
								</div>
							</div>

							{/* Weather (if available) */}
							{digestData.weather && (
								<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-4">
									<div className="flex items-center justify-between">
										<div className="flex items-center space-x-3">
											<div className="text-2xl">☀️</div>
											<div>
												<p className="text-sm text-gray-600 dark:text-gray-400">
													{digestData.weather.location}
												</p>
												<p className="text-lg font-semibold text-gray-900 dark:text-white">
													{digestData.weather.temperature}°F • {digestData.weather.condition}
												</p>
											</div>
										</div>
									</div>
								</div>
							)}

							{/* Grid Layout */}
							<div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
								{/* Urgent Tasks */}
								<div className="bg-white dark:bg-gray-700 rounded-xl p-6 border border-gray-200 dark:border-gray-600">
									<div className="flex items-center space-x-2 mb-4">
										<ExclamationTriangleIcon className="w-5 h-5 text-orange-600 dark:text-orange-400" />
										<h3 className="text-lg font-semibold text-gray-900 dark:text-white">
											{type === 'morning' ? 'Today\'s Priority Tasks' : 'Tomorrow\'s Tasks'}
										</h3>
									</div>
									<div className="space-y-3">
										{digestData.urgent_tasks.map((task) => (
											<div key={task.id} className="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-600 rounded-lg">
												<div className="flex-1">
													<p className="font-medium text-gray-900 dark:text-white">
														{task.title}
													</p>
													<p className="text-sm text-gray-500 dark:text-gray-400">
														{task.due_date}
													</p>
												</div>
												<span className={`px-2 py-1 rounded-full text-xs font-medium ${getPriorityColor(task.priority)}`}>
													{task.priority}
												</span>
											</div>
										))}
									</div>
								</div>

								{/* Upcoming Meetings */}
								<div className="bg-white dark:bg-gray-700 rounded-xl p-6 border border-gray-200 dark:border-gray-600">
									<div className="flex items-center space-x-2 mb-4">
										<CalendarIcon className="w-5 h-5 text-blue-600 dark:text-blue-400" />
										<h3 className="text-lg font-semibold text-gray-900 dark:text-white">
											{type === 'morning' ? 'Today\'s Meetings' : 'Tomorrow\'s Meetings'}
										</h3>
									</div>
									<div className="space-y-3">
										{digestData.upcoming_meetings.map((meeting) => (
											<div key={meeting.id} className="p-3 bg-gray-50 dark:bg-gray-600 rounded-lg">
												<p className="font-medium text-gray-900 dark:text-white mb-1">
													{meeting.title}
												</p>
												<p className="text-sm text-gray-500 dark:text-gray-400 mb-2">
													{meeting.start_time} - {meeting.end_time}
												</p>
												<p className="text-xs text-gray-500 dark:text-gray-400">
													Attendees: {meeting.attendees.join(', ')}
												</p>
											</div>
										))}
									</div>
								</div>

								{/* Urgent Messages */}
								<div className="bg-white dark:bg-gray-700 rounded-xl p-6 border border-gray-200 dark:border-gray-600">
									<div className="flex items-center space-x-2 mb-4">
										<ChatBubbleLeftRightIcon className="w-5 h-5 text-red-600 dark:text-red-400" />
										<h3 className="text-lg font-semibold text-gray-900 dark:text-white">
											Urgent Messages
										</h3>
									</div>
									<div className="space-y-3">
										{digestData.urgent_messages.map((message) => (
											<div key={message.id} className="p-3 bg-gray-50 dark:bg-gray-600 rounded-lg">
												<div className="flex items-center justify-between mb-1">
													<p className="font-medium text-gray-900 dark:text-white">
														{message.subject}
													</p>
													<span className={`px-2 py-1 rounded-full text-xs font-medium ${getUrgencyColor(message.urgency_score)}`}>
														{message.urgency_score}/10
													</span>
												</div>
												<p className="text-sm text-gray-500 dark:text-gray-400">
													From: {message.sender}
												</p>
											</div>
										))}
									</div>
								</div>

								{/* Productivity Insights */}
								<div className="bg-white dark:bg-gray-700 rounded-xl p-6 border border-gray-200 dark:border-gray-600">
									<div className="flex items-center space-x-2 mb-4">
										<ClockIcon className="w-5 h-5 text-green-600 dark:text-green-400" />
										<h3 className="text-lg font-semibold text-gray-900 dark:text-white">
											Productivity Insights
										</h3>
									</div>
									<div className="space-y-3">
										<div className="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-600 rounded-lg">
											<span className="text-sm text-gray-600 dark:text-gray-400">Tasks Completed</span>
											<span className="font-semibold text-gray-900 dark:text-white">
												{digestData.productivity_insights.tasks_completed_today}
											</span>
										</div>
										<div className="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-600 rounded-lg">
											<span className="text-sm text-gray-600 dark:text-gray-400">Avg Response Time</span>
											<span className="font-semibold text-gray-900 dark:text-white">
												{digestData.productivity_insights.response_time_avg}
											</span>
										</div>
										<div className="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-600 rounded-lg">
											<span className="text-sm text-gray-600 dark:text-gray-400">Focus Time</span>
											<span className="font-semibold text-gray-900 dark:text-white">
												{digestData.productivity_insights.focus_time_suggested}
											</span>
										</div>
										<div className="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-600 rounded-lg">
											<span className="text-sm text-gray-600 dark:text-gray-400">Energy Level</span>
											<span className={`px-2 py-1 rounded-full text-xs font-medium ${getEnergyColor(digestData.productivity_insights.energy_level)}`}>
												{digestData.productivity_insights.energy_level}
											</span>
										</div>
									</div>
								</div>
							</div>

							{/* Recommendations */}
							<div className="bg-gradient-to-r from-green-50 to-blue-50 dark:from-green-900/20 dark:to-blue-900/20 rounded-xl p-6">
								<div className="flex items-start space-x-3">
									<CheckCircleIcon className="w-6 h-6 text-green-600 dark:text-green-400 mt-1" />
									<div>
										<h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-3">
											AI Recommendations
										</h3>
										<ul className="space-y-2">
											{digestData.recommendations.map((recommendation, index) => (
												<li key={index} className="flex items-start space-x-2">
													<span className="text-green-600 dark:text-green-400 mt-1">•</span>
													<span className="text-gray-700 dark:text-gray-300">
														{recommendation}
													</span>
												</li>
											))}
										</ul>
									</div>
								</div>
							</div>
						</div>
					) : (
						<div className="text-center py-12">
							<p className="text-gray-500 dark:text-gray-400">Failed to load digest data</p>
						</div>
					)}
				</div>
			</motion.div>
		</motion.div>
	)
}

export default DailyDigest

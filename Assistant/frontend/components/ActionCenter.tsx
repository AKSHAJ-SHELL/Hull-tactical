import React, { useState } from 'react'
import { motion } from 'framer-motion'
import { 
	PlusIcon,
	CheckCircleIcon,
	ExclamationTriangleIcon,
	ClockIcon,
	ArrowPathIcon,
	ChatBubbleLeftRightIcon,
	CalendarDaysIcon
} from '@heroicons/react/24/outline'
import { BellIcon, XMarkIcon } from '@heroicons/react/24/solid'
import { toast } from '../utils/toast'
import api from '../lib/api'
import TaskIntakeForm from './TaskIntakeForm'

interface Task {
	id: string
	title: string
	description: string
	priority: number
	status: string
	due_date?: string
	estimated_duration: number
	tags: string[]
}

interface Message {
	id: string
	source: string
	subject: string
	body: string
	sender: string
	received_at: string
	urgency_score: number
	is_read: boolean
	summary?: string
}

interface ActionCenterProps {
	tasks: Task[]
	messages: Message[]
	onRefresh: () => void
}

const ActionCenter: React.FC<ActionCenterProps> = ({ tasks, messages, onRefresh }) => {
	const [isRefreshing, setIsRefreshing] = useState(false)
	const [activeTab, setActiveTab] = useState<'urgent' | 'drafts' | 'meetings'>('urgent')
	const [isTaskFormOpen, setIsTaskFormOpen] = useState(false)

	const handleRefresh = async () => {
		setIsRefreshing(true)
		try {
			await onRefresh()
			toast.success('Actions refreshed')
		} catch (error) {
			toast.error('Failed to refresh actions')
		} finally {
			setIsRefreshing(false)
		}
	}

	const handleTaskComplete = async (taskId: string) => {
		try {
			await api.patch(`/api/v1/tasks/${taskId}/complete`)
			toast.success('Task completed!')
			onRefresh()
		} catch (error) {
			toast.error('Failed to complete task')
		}
	}

	const handleReplyDraft = async (messageId: string, reply: string) => {
		try {
			await api.post(`/api/v1/messages/${messageId}/reply`, {
				content: reply
			})
			toast.success('Reply sent!')
			onRefresh()
		} catch (error) {
			toast.error('Failed to send reply')
		}
	}

	const handleScheduleMeeting = async (messageId: string, meetingDetails: any) => {
		try {
			await api.post('/api/v1/schedule', {
				title: meetingDetails.title,
				description: meetingDetails.description,
				start_time: meetingDetails.start_time,
				end_time: meetingDetails.end_time,
				attendees: meetingDetails.attendees,
				source: 'ai_generated'
			})
			toast.success('Meeting scheduled!')
			onRefresh()
		} catch (error) {
			toast.error('Failed to schedule meeting')
		}
	}

	// Filter urgent items
	const urgentMessages = messages.filter(msg => msg.urgency_score >= 7 && !msg.is_read)
	const urgentTasks = tasks.filter(task => task.priority >= 4 && task.status !== 'completed')
	const draftReplies = messages.filter(msg => msg.urgency_score >= 5).slice(0, 5)

	const getPriorityColor = (priority: number) => {
		switch (priority) {
			case 5: return 'text-red-600 bg-red-100 dark:text-red-400 dark:bg-red-900/20'
			case 4: return 'text-orange-600 bg-orange-100 dark:text-orange-400 dark:bg-orange-900/20'
			case 3: return 'text-yellow-600 bg-yellow-100 dark:text-yellow-400 dark:bg-yellow-900/20'
			case 2: return 'text-blue-600 bg-blue-100 dark:text-blue-400 dark:bg-blue-900/20'
			default: return 'text-green-600 bg-green-100 dark:text-green-400 dark:bg-green-900/20'
		}
	}

	const getUrgencyColor = (score: number) => {
		if (score >= 8) return 'text-red-600 bg-red-100 dark:text-red-400 dark:bg-red-900/20'
		if (score >= 6) return 'text-orange-600 bg-orange-100 dark:text-orange-400 dark:bg-orange-900/20'
		if (score >= 4) return 'text-yellow-600 bg-yellow-100 dark:text-yellow-400 dark:bg-yellow-900/20'
		return 'text-green-600 bg-green-100 dark:text-green-400 dark:bg-green-900/20'
	}

	return (
		<div className="h-full flex flex-col bg-white dark:bg-gray-800">
			{/* Header */}
			<div className="p-6 border-b border-gray-200 dark:border-gray-700">
				<div className="flex items-center justify-between mb-4">
					<div className="flex items-center space-x-3">
						<h2 className="text-2xl font-bold text-gray-900 dark:text-white">
							Action Center
						</h2>
					</div>
					<div className="flex items-center space-x-2">
						{/* Create Task Button */}
						<button
							onClick={() => setIsTaskFormOpen(true)}
							className="flex items-center space-x-2 px-4 py-2 bg-gradient-to-r from-green-500 to-blue-600 hover:from-green-600 hover:to-blue-700 text-white rounded-lg transition-all duration-200 shadow-lg hover:shadow-xl"
						>
							<PlusIcon className="w-4 h-4" />
							<span className="text-sm font-medium">Create Task</span>
						</button>
						
						{/* Refresh Button */}
						<button
							onClick={handleRefresh}
							disabled={isRefreshing}
							className="p-2 rounded-lg bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors disabled:opacity-50"
						>
							<ArrowPathIcon className={`w-4 h-4 text-gray-600 dark:text-gray-300 ${isRefreshing ? 'animate-spin' : ''}`} />
						</button>
					</div>
				</div>

				{/* Quick Stats */}
				<div className="grid grid-cols-3 gap-4">
					<div className="bg-red-50 dark:bg-red-900/20 p-4 rounded-lg">
						<div className="flex items-center space-x-2">
							<ExclamationTriangleIcon className="w-5 h-5 text-red-600 dark:text-red-400" />
							<span className="text-sm font-medium text-red-900 dark:text-red-300">
								Urgent Messages
							</span>
						</div>
						<p className="text-2xl font-bold text-red-600 dark:text-red-400 mt-1">
							{urgentMessages.length}
						</p>
					</div>
					<div className="bg-orange-50 dark:bg-orange-900/20 p-4 rounded-lg">
						<div className="flex items-center space-x-2">
							<ClockIcon className="w-5 h-5 text-orange-600 dark:text-orange-400" />
							<span className="text-sm font-medium text-orange-900 dark:text-orange-300">
								High Priority Tasks
							</span>
						</div>
						<p className="text-2xl font-bold text-orange-600 dark:text-orange-400 mt-1">
							{urgentTasks.length}
						</p>
					</div>
					<div className="bg-blue-50 dark:bg-blue-900/20 p-4 rounded-lg">
						<div className="flex items-center space-x-2">
							<ChatBubbleLeftRightIcon className="w-5 h-5 text-blue-600 dark:text-blue-400" />
							<span className="text-sm font-medium text-blue-900 dark:text-blue-300">
								Draft Replies
							</span>
						</div>
						<p className="text-2xl font-bold text-blue-600 dark:text-blue-400 mt-1">
							{draftReplies.length}
						</p>
					</div>
				</div>
			</div>

			{/* Content */}
			<div className="flex-1 overflow-hidden">
				{/* Tabs */}
				<div className="px-6 pt-4">
					<div className="flex space-x-1 bg-gray-100 dark:bg-gray-700 rounded-lg p-1">
						{[
							{ id: 'urgent', label: 'Urgent Items', count: urgentMessages.length + urgentTasks.length },
							{ id: 'drafts', label: 'Draft Replies', count: draftReplies.length },
							{ id: 'meetings', label: 'Meeting Proposals', count: 0 }
						].map((tab) => (
							<button
								key={tab.id}
								onClick={() => setActiveTab(tab.id as any)}
								className={`flex-1 px-4 py-2 text-sm font-medium rounded-md transition-colors ${
									activeTab === tab.id
										? 'bg-white dark:bg-gray-600 text-gray-900 dark:text-white shadow-sm'
										: 'text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white'
								}`}
							>
								{tab.label} ({tab.count})
							</button>
						))}
					</div>
				</div>

				{/* Tab Content */}
				<div className="flex-1 overflow-y-auto p-6">
					{activeTab === 'urgent' && (
						<div className="space-y-6">
							{/* Urgent Messages */}
							{urgentMessages.length > 0 && (
								<div>
									<h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
										Urgent Messages
									</h3>
									<div className="space-y-4">
										{urgentMessages.map((message) => (
											<div
												key={message.id}
												className="p-4 border border-red-200 dark:border-red-800 rounded-lg bg-red-50 dark:bg-red-900/10"
											>
												<div className="flex items-start justify-between">
													<div className="flex-1">
														<div className="flex items-center space-x-2 mb-2">
															<span className="text-sm font-semibold text-gray-900 dark:text-white">
																{message.sender}
															</span>
															<span className={`px-2 py-1 text-xs rounded-full ${getUrgencyColor(message.urgency_score)}`}>
																Urgency: {message.urgency_score.toFixed(1)}
															</span>
														</div>
														<h4 className="text-sm font-medium text-gray-900 dark:text-white mb-1">
															{message.subject}
														</h4>
														<p className="text-sm text-gray-600 dark:text-gray-400 mb-3">
															{message.summary || message.body.substring(0, 100)}...
														</p>
														<div className="flex space-x-2">
															<button
																onClick={() => handleReplyDraft(message.id, 'Thank you for your message. I will get back to you soon.')}
																className="px-3 py-1 text-xs bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors"
															>
																Quick Reply
															</button>
															<button
																onClick={() => handleScheduleMeeting(message.id, {
																	title: `Meeting with ${message.sender}`,
																	description: `Discuss: ${message.subject}`,
																	start_time: new Date(Date.now() + 24 * 60 * 60 * 1000).toISOString(),
																	end_time: new Date(Date.now() + 24 * 60 * 60 * 1000 + 60 * 60 * 1000).toISOString(),
																	attendees: [message.sender]
																})}
																className="px-3 py-1 text-xs bg-green-600 text-white rounded hover:bg-green-700 transition-colors"
															>
																Schedule Meeting
															</button>
														</div>
													</div>
												</div>
											</div>
										))}
									</div>
								</div>
							)}

							{/* Urgent Tasks */}
							{urgentTasks.length > 0 && (
								<div>
									<h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
										High Priority Tasks
									</h3>
									<div className="space-y-4">
										{urgentTasks.map((task) => (
											<div
												key={task.id}
												className="p-4 border border-orange-200 dark:border-orange-800 rounded-lg bg-orange-50 dark:bg-orange-900/10"
											>
												<div className="flex items-start justify-between">
													<div className="flex-1">
														<div className="flex items-center space-x-2 mb-2">
															<h4 className="text-sm font-semibold text-gray-900 dark:text-white">
																{task.title}
															</h4>
															<span className={`px-2 py-1 text-xs rounded-full ${getPriorityColor(task.priority)}`}>
																Priority {task.priority}
															</span>
														</div>
														{task.description && (
															<p className="text-sm text-gray-600 dark:text-gray-400 mb-2">
																{task.description}
															</p>
														)}
														<div className="flex items-center space-x-4 text-xs text-gray-500 dark:text-gray-400">
															<span>{task.estimated_duration} min</span>
															{task.due_date && (
																<span>Due: {new Date(task.due_date).toLocaleDateString()}</span>
															)}
														</div>
													</div>
													<button
														onClick={() => handleTaskComplete(task.id)}
														className="p-2 rounded-lg bg-green-100 dark:bg-green-900/20 hover:bg-green-200 dark:hover:bg-green-900/30 transition-colors"
													>
														<CheckCircleIcon className="w-4 h-4 text-green-600 dark:text-green-400" />
													</button>
												</div>
											</div>
										))}
									</div>
								</div>
							)}

							{urgentMessages.length === 0 && urgentTasks.length === 0 && (
								<div className="text-center py-12">
									<CheckCircleIcon className="w-16 h-16 text-green-500 mx-auto mb-4" />
									<h3 className="text-lg font-medium text-gray-900 dark:text-white mb-2">
										All caught up!
									</h3>
									<p className="text-gray-500 dark:text-gray-400">
										No urgent items requiring your attention
									</p>
								</div>
							)}
						</div>
					)}

					{activeTab === 'drafts' && (
						<div className="space-y-4">
							{draftReplies.length > 0 ? (
								draftReplies.map((message) => (
									<div
										key={message.id}
										className="p-4 border border-gray-200 dark:border-gray-700 rounded-lg bg-white dark:bg-gray-800"
									>
										<div className="flex items-start justify-between">
											<div className="flex-1">
												<h4 className="text-sm font-semibold text-gray-900 dark:text-white mb-1">
													Reply to: {message.subject}
												</h4>
												<p className="text-sm text-gray-600 dark:text-gray-400 mb-3">
													From: {message.sender}
												</p>
												<div className="space-y-2">
													<button
														onClick={() => handleReplyDraft(message.id, 'Thank you for reaching out. I appreciate your message and will respond in detail soon.')}
														className="block w-full text-left px-3 py-2 text-sm bg-gray-100 dark:bg-gray-700 rounded hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors"
													>
														Thank you for reaching out. I appreciate your message and will respond in detail soon.
													</button>
													<button
														onClick={() => handleReplyDraft(message.id, 'I received your message and will review it carefully. I\'ll get back to you by end of day.')}
														className="block w-full text-left px-3 py-2 text-sm bg-gray-100 dark:bg-gray-700 rounded hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors"
													>
														I received your message and will review it carefully. I'll get back to you by end of day.
													</button>
													<button
														onClick={() => handleReplyDraft(message.id, 'Thanks for the update. I\'ll take a look and follow up with any questions.')}
														className="block w-full text-left px-3 py-2 text-sm bg-gray-100 dark:bg-gray-700 rounded hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors"
													>
														Thanks for the update. I'll take a look and follow up with any questions.
													</button>
												</div>
											</div>
										</div>
									</div>
								))
							) : (
								<div className="text-center py-12">
									<ChatBubbleLeftRightIcon className="w-16 h-16 text-gray-400 dark:text-gray-500 mx-auto mb-4" />
									<h3 className="text-lg font-medium text-gray-900 dark:text-white mb-2">
										No draft replies
									</h3>
									<p className="text-gray-500 dark:text-gray-400">
										No messages requiring draft replies
									</p>
								</div>
							)}
						</div>
					)}

					{activeTab === 'meetings' && (
						<div className="text-center py-12">
							<CalendarDaysIcon className="w-16 h-16 text-gray-400 dark:text-gray-500 mx-auto mb-4" />
							<h3 className="text-lg font-medium text-gray-900 dark:text-white mb-2">
								No meeting proposals
							</h3>
							<p className="text-gray-500 dark:text-gray-400">
								AI will suggest meetings based on your messages
							</p>
						</div>
					)}
				</div>
			</div>

			{/* Task Intake Form */}
			<TaskIntakeForm 
				isOpen={isTaskFormOpen} 
				onClose={() => setIsTaskFormOpen(false)}
				onTaskCreated={(task) => {
					toast.success(`Task "${task.title}" created successfully!`)
					onRefresh()
				}}
			/>
		</div>
	)
}

export default ActionCenter

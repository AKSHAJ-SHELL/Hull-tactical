import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
	ClockIcon,
	EnvelopeIcon,
	ExclamationTriangleIcon,
	CheckCircleIcon,
	ArrowPathIcon,
	XMarkIcon,
	ChatBubbleLeftRightIcon,
	CalendarDaysIcon,
	UserIcon,
	SparklesIcon,
	PaperAirplaneIcon,
	BellIcon
} from '@heroicons/react/24/outline'
import { toast } from '../utils/toast'
import api from '../lib/api'

interface FollowUpItem {
	id: string
	message_id: string
	sender: string
	sender_email: string
	subject: string
	original_message: string
	sent_date: string
	days_since_sent: number
	urgency_score: number
	priority: 'low' | 'medium' | 'high' | 'urgent'
	context: string
	suggested_nudge: {
		template: string
		tone: 'friendly' | 'professional' | 'urgent'
		timing: string
		personalized_content: string
	}
	last_follow_up?: string
	follow_up_count: number
	status: 'pending' | 'sent' | 'replied' | 'ignored'
	related_meetings?: Array<{
		id: string
		title: string
		date: string
		attendees: string[]
	}>
}

interface FollowUpTrackerProps {
	isOpen: boolean
	onClose: () => void
}

const FollowUpTracker: React.FC<FollowUpTrackerProps> = ({ isOpen, onClose }) => {
	const [followUps, setFollowUps] = useState<FollowUpItem[]>([])
	const [isLoading, setIsLoading] = useState(false)
	const [isSending, setIsSending] = useState(false)
	const [selectedItem, setSelectedItem] = useState<FollowUpItem | null>(null)
	const [filter, setFilter] = useState<'all' | 'pending' | 'overdue' | 'urgent'>('all')
	const [customNudge, setCustomNudge] = useState('')

	useEffect(() => {
		if (isOpen) {
			loadFollowUps()
		}
	}, [isOpen])

	const loadFollowUps = async () => {
		setIsLoading(true)
		try {
			const response = await api.get('/api/v1/followup-tracker/items')
			setFollowUps(response.data)
		} catch (error) {
			console.error('Error loading follow-ups:', error)
			// Generate mock data for demo
			setFollowUps(generateMockFollowUps())
		} finally {
			setIsLoading(false)
		}
	}

	const generateMockFollowUps = (): FollowUpItem[] => {
		return [
			{
				id: 'followup_1',
				message_id: 'msg_1',
				sender: 'Alice Johnson',
				sender_email: 'alice@techcorp.com',
				subject: 'Q4 Budget Approval Needed',
				original_message: 'Hi, I need your approval on the Q4 budget allocation for the engineering team. The proposal includes hiring 3 new developers and upgrading our infrastructure. Please review and let me know your thoughts by Friday.',
				sent_date: '2024-12-10T10:00:00Z',
				days_since_sent: 4,
				urgency_score: 8,
				priority: 'high',
				context: 'Budget approval needed for Q4 planning',
				suggested_nudge: {
					template: 'friendly_reminder',
					tone: 'professional',
					timing: 'morning',
					personalized_content: 'Hi Alice, I wanted to follow up on the Q4 budget proposal you sent last week. I know you\'re busy with year-end planning, but I\'d appreciate your review when you have a moment. The engineering team is eager to move forward with the hiring process.'
				},
				follow_up_count: 0,
				status: 'pending',
				related_meetings: [
					{
						id: 'meeting_1',
						title: 'Q4 Planning Review',
						date: '2024-12-15',
						attendees: ['Alice Johnson', 'Bob Smith']
					}
				]
			},
			{
				id: 'followup_2',
				message_id: 'msg_2',
				sender: 'David Wilson',
				sender_email: 'david@clientcorp.com',
				subject: 'Project Alpha Status Update',
				original_message: 'Could you please provide an update on Project Alpha? Our stakeholders are asking about the timeline and we need to communicate the current status.',
				sent_date: '2024-12-08T14:30:00Z',
				days_since_sent: 6,
				urgency_score: 7,
				priority: 'high',
				context: 'Client requesting project status update',
				suggested_nudge: {
					template: 'urgent_follow_up',
					tone: 'urgent',
					timing: 'immediate',
					personalized_content: 'Hi David, I apologize for the delay in responding to your Project Alpha status request. I\'m preparing a comprehensive update that I\'ll send to you within the next 2 hours. Thank you for your patience.'
				},
				follow_up_count: 1,
				status: 'pending',
				related_meetings: []
			},
			{
				id: 'followup_3',
				message_id: 'msg_3',
				sender: 'Sarah Chen',
				sender_email: 'sarah@partner.com',
				subject: 'Partnership Proposal Review',
				original_message: 'I sent over the partnership proposal last week. Would love to discuss the terms and next steps when you have a chance to review it.',
				sent_date: '2024-12-05T09:15:00Z',
				days_since_sent: 9,
				urgency_score: 5,
				priority: 'medium',
				context: 'Partnership opportunity discussion',
				suggested_nudge: {
					template: 'polite_follow_up',
					tone: 'friendly',
					timing: 'afternoon',
					personalized_content: 'Hi Sarah, I hope you\'re doing well! I wanted to follow up on the partnership proposal you shared. I\'ve been reviewing the terms and would love to schedule a call to discuss the details. Are you available for a 30-minute call this week?'
				},
				follow_up_count: 0,
				status: 'pending',
				related_meetings: []
			},
			{
				id: 'followup_4',
				message_id: 'msg_4',
				sender: 'Mike Rodriguez',
				sender_email: 'mike@vendor.com',
				subject: 'Contract Renewal Discussion',
				original_message: 'Our contract is up for renewal next month. I\'d like to discuss the terms and any changes you\'d like to make for the next year.',
				sent_date: '2024-12-12T16:45:00Z',
				days_since_sent: 2,
				urgency_score: 6,
				priority: 'medium',
				context: 'Vendor contract renewal',
				suggested_nudge: {
					template: 'acknowledgment',
					tone: 'professional',
					timing: 'morning',
					personalized_content: 'Hi Mike, thank you for reaching out about the contract renewal. I\'ve received your message and will review the current terms. I\'ll get back to you with our requirements by the end of this week.'
				},
				follow_up_count: 0,
				status: 'pending',
				related_meetings: []
			}
		]
	}

	const sendFollowUp = async (item: FollowUpItem, customMessage?: string) => {
		setIsSending(true)
		try {
			const message = customMessage || item.suggested_nudge.personalized_content
			
			await api.post('/api/v1/followup-tracker/send', {
				followup_id: item.id,
				message: message,
				tone: item.suggested_nudge.tone
			})
			
			toast.success(`Follow-up sent to ${item.sender}`)
			
			// Update local state
			setFollowUps(prev => prev.map(f => 
				f.id === item.id 
					? { ...f, status: 'sent', follow_up_count: f.follow_up_count + 1, last_follow_up: new Date().toISOString() }
					: f
			))
			
			setSelectedItem(null)
			setCustomNudge('')
		} catch (error) {
			console.error('Error sending follow-up:', error)
			toast.error('Failed to send follow-up')
		} finally {
			setIsSending(false)
		}
	}

	const markAsReplied = async (item: FollowUpItem) => {
		try {
			await api.patch(`/api/v1/followup-tracker/${item.id}/replied`)
			
			setFollowUps(prev => prev.map(f => 
				f.id === item.id ? { ...f, status: 'replied' } : f
			))
			
			toast.success('Marked as replied')
		} catch (error) {
			console.error('Error marking as replied:', error)
			toast.error('Failed to update status')
		}
	}

	const scheduleReminder = async (item: FollowUpItem, days: number) => {
		try {
			await api.post('/api/v1/followup-tracker/schedule-reminder', {
				followup_id: item.id,
				remind_in_days: days
			})
			
			toast.success(`Reminder scheduled for ${days} days from now`)
		} catch (error) {
			console.error('Error scheduling reminder:', error)
			toast.error('Failed to schedule reminder')
		}
	}

	const getPriorityColor = (priority: string) => {
		switch (priority) {
			case 'urgent': return 'text-red-600 bg-red-100 dark:text-red-400 dark:bg-red-900/20'
			case 'high': return 'text-orange-600 bg-orange-100 dark:text-orange-400 dark:bg-orange-900/20'
			case 'medium': return 'text-yellow-600 bg-yellow-100 dark:text-yellow-400 dark:bg-yellow-900/20'
			case 'low': return 'text-green-600 bg-green-100 dark:text-green-400 dark:bg-green-900/20'
			default: return 'text-gray-600 bg-gray-100 dark:text-gray-400 dark:bg-gray-900/20'
		}
	}

	const getStatusColor = (status: string) => {
		switch (status) {
			case 'pending': return 'text-yellow-600 bg-yellow-100 dark:text-yellow-400 dark:bg-yellow-900/20'
			case 'sent': return 'text-blue-600 bg-blue-100 dark:text-blue-400 dark:bg-blue-900/20'
			case 'replied': return 'text-green-600 bg-green-100 dark:text-green-400 dark:bg-green-900/20'
			case 'ignored': return 'text-gray-600 bg-gray-100 dark:text-gray-400 dark:bg-gray-900/20'
			default: return 'text-gray-600 bg-gray-100 dark:text-gray-400 dark:bg-gray-900/20'
		}
	}

	const filteredFollowUps = followUps.filter(item => {
		switch (filter) {
			case 'pending': return item.status === 'pending'
			case 'overdue': return item.days_since_sent > 3 && item.status === 'pending'
			case 'urgent': return item.priority === 'urgent' || item.urgency_score >= 8
			default: return true
		}
	})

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
				className="bg-white dark:bg-gray-800 rounded-2xl shadow-2xl w-full max-w-6xl max-h-[90vh] overflow-y-auto"
			>
				{/* Header */}
				<div className="flex items-center justify-between p-6 border-b border-gray-200 dark:border-gray-700">
					<div className="flex items-center space-x-3">
						<div className="w-10 h-10 bg-gradient-to-r from-orange-500 to-red-600 rounded-xl flex items-center justify-center">
							<ClockIcon className="w-6 h-6 text-white" />
						</div>
						<div>
							<h2 className="text-xl font-bold text-gray-900 dark:text-white">
								Follow-Up Tracker
							</h2>
							<p className="text-sm text-gray-500 dark:text-gray-400">
								Never miss an important response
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

				{/* Content */}
				<div className="p-6">
					{!selectedItem ? (
						<div className="space-y-6">
							{/* Filters */}
							<div className="flex items-center space-x-4">
								<div className="flex space-x-2">
									{['all', 'pending', 'overdue', 'urgent'].map((filterType) => (
										<button
											key={filterType}
											onClick={() => setFilter(filterType as any)}
											className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
												filter === filterType
													? 'bg-orange-500 text-white'
													: 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600'
											}`}
										>
											{filterType.charAt(0).toUpperCase() + filterType.slice(1)}
										</button>
									))}
								</div>
								<div className="ml-auto">
									<button
										onClick={loadFollowUps}
										disabled={isLoading}
										className="flex items-center space-x-2 px-4 py-2 bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 text-gray-700 dark:text-gray-300 rounded-lg transition-colors disabled:opacity-50"
									>
										<ArrowPathIcon className={`w-4 h-4 ${isLoading ? 'animate-spin' : ''}`} />
										<span>Refresh</span>
									</button>
								</div>
							</div>

							{/* Follow-up Items */}
							{isLoading ? (
								<div className="flex items-center justify-center py-12">
									<ArrowPathIcon className="w-8 h-8 animate-spin text-orange-500 mr-4" />
									<p className="text-lg text-gray-600 dark:text-gray-300">Loading follow-ups...</p>
								</div>
							) : filteredFollowUps.length > 0 ? (
								<div className="space-y-4">
									{filteredFollowUps.map((item) => (
										<motion.div
											key={item.id}
											initial={{ opacity: 0, y: 20 }}
											animate={{ opacity: 1, y: 0 }}
											className="bg-white dark:bg-gray-700 rounded-xl p-6 border border-gray-200 dark:border-gray-600 hover:shadow-lg transition-shadow cursor-pointer"
											onClick={() => setSelectedItem(item)}
										>
											<div className="flex items-start justify-between">
												<div className="flex-1">
													<div className="flex items-center space-x-3 mb-3">
														<div className="flex items-center space-x-2">
															<UserIcon className="w-5 h-5 text-gray-500" />
															<span className="font-semibold text-gray-900 dark:text-white">
																{item.sender}
															</span>
														</div>
														<span className={`px-2 py-1 text-xs font-medium rounded-full ${getPriorityColor(item.priority)}`}>
															{item.priority}
														</span>
														<span className={`px-2 py-1 text-xs font-medium rounded-full ${getStatusColor(item.status)}`}>
															{item.status}
														</span>
													</div>
													
													<h4 className="font-semibold text-gray-900 dark:text-white mb-2">
														{item.subject}
													</h4>
													
													<p className="text-sm text-gray-600 dark:text-gray-400 mb-3 line-clamp-2">
														{item.original_message}
													</p>
													
													<div className="flex items-center space-x-4 text-sm text-gray-500 dark:text-gray-400">
														<div className="flex items-center space-x-1">
															<ClockIcon className="w-4 h-4" />
															<span>{item.days_since_sent} days ago</span>
														</div>
														<div className="flex items-center space-x-1">
															<ExclamationTriangleIcon className="w-4 h-4" />
															<span>Urgency: {item.urgency_score}/10</span>
														</div>
														{item.follow_up_count > 0 && (
															<div className="flex items-center space-x-1">
																<PaperAirplaneIcon className="w-4 h-4" />
																<span>{item.follow_up_count} follow-ups</span>
															</div>
														)}
													</div>
												</div>
												
												<div className="flex items-center space-x-2 ml-4">
													{item.status === 'pending' && (
														<button
															onClick={(e) => {
																e.stopPropagation()
																sendFollowUp(item)
															}}
															className="px-4 py-2 bg-orange-500 hover:bg-orange-600 text-white text-sm rounded-lg transition-colors"
														>
															Send Follow-up
														</button>
													)}
													<button
														onClick={(e) => {
															e.stopPropagation()
															setSelectedItem(item)
														}}
														className="px-4 py-2 bg-gray-500 hover:bg-gray-600 text-white text-sm rounded-lg transition-colors"
													>
														View Details
													</button>
												</div>
											</div>
										</motion.div>
									))}
								</div>
							) : (
								<div className="text-center py-12">
									<ClockIcon className="w-16 h-16 text-gray-300 dark:text-gray-600 mx-auto mb-4" />
									<p className="text-lg text-gray-600 dark:text-gray-300 mb-2">No follow-ups found</p>
									<p className="text-sm text-gray-500 dark:text-gray-400">
										All caught up! No messages need follow-up right now.
									</p>
								</div>
							)}
						</div>
					) : (
						/* Detail View */
						<div className="space-y-6">
							{/* Header */}
							<div className="flex items-start justify-between">
								<div>
									<h3 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">
										{selectedItem.subject}
									</h3>
									<div className="flex items-center space-x-4 text-sm text-gray-600 dark:text-gray-400">
										<div className="flex items-center space-x-1">
											<UserIcon className="w-4 h-4" />
											<span>{selectedItem.sender} ({selectedItem.sender_email})</span>
										</div>
										<div className="flex items-center space-x-1">
											<ClockIcon className="w-4 h-4" />
											<span>{selectedItem.days_since_sent} days ago</span>
										</div>
									</div>
								</div>
								<div className="flex space-x-2">
									<button
										onClick={() => setSelectedItem(null)}
										className="px-4 py-2 bg-gray-500 hover:bg-gray-600 text-white rounded-lg transition-colors"
									>
										Back
									</button>
								</div>
							</div>

							{/* Content Grid */}
							<div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
								{/* Left Column - Original Message & Context */}
								<div className="lg:col-span-2 space-y-6">
									{/* Original Message */}
									<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-6">
										<h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
											Original Message
										</h4>
										<div className="bg-white dark:bg-gray-800 rounded-lg p-4 border border-gray-200 dark:border-gray-600">
											<p className="text-gray-700 dark:text-gray-300 whitespace-pre-wrap">
												{selectedItem.original_message}
											</p>
										</div>
									</div>

									{/* Context */}
									<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-6">
										<h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
											Context
										</h4>
										<p className="text-gray-700 dark:text-gray-300">
											{selectedItem.context}
										</p>
									</div>

									{/* Related Meetings */}
									{selectedItem.related_meetings && selectedItem.related_meetings.length > 0 && (
										<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-6">
											<h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
												Related Meetings
											</h4>
											<div className="space-y-2">
												{selectedItem.related_meetings.map((meeting) => (
													<div key={meeting.id} className="flex items-center space-x-3 bg-white dark:bg-gray-800 rounded-lg p-3">
														<CalendarDaysIcon className="w-5 h-5 text-blue-500" />
														<div>
															<p className="font-medium text-gray-900 dark:text-white text-sm">
																{meeting.title}
															</p>
															<p className="text-xs text-gray-600 dark:text-gray-400">
																{meeting.date} • {meeting.attendees.join(', ')}
															</p>
														</div>
													</div>
												))}
											</div>
										</div>
									)}
								</div>

								{/* Right Column - AI Suggestions & Actions */}
								<div className="space-y-6">
									{/* AI Suggested Nudge */}
									<div className="bg-gradient-to-br from-orange-50 to-red-50 dark:from-orange-900/20 dark:to-red-900/20 rounded-xl p-6 border border-orange-200 dark:border-orange-800">
										<h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
											<SparklesIcon className="w-5 h-5 text-orange-500 mr-2" />
											AI Suggested Follow-up
										</h4>
										<div className="space-y-4">
											<div className="bg-white dark:bg-gray-800 rounded-lg p-4 border border-orange-200 dark:border-orange-700">
												<p className="text-sm text-gray-700 dark:text-gray-300 mb-3">
													{selectedItem.suggested_nudge.personalized_content}
												</p>
												<div className="flex items-center space-x-2 text-xs text-gray-500 dark:text-gray-400">
													<span className="px-2 py-1 bg-orange-100 dark:bg-orange-900/20 text-orange-700 dark:text-orange-300 rounded">
														{selectedItem.suggested_nudge.tone}
													</span>
													<span className="px-2 py-1 bg-blue-100 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300 rounded">
														{selectedItem.suggested_nudge.timing}
													</span>
												</div>
											</div>
											
											<div className="space-y-2">
												<button
													onClick={() => sendFollowUp(selectedItem)}
													disabled={isSending || selectedItem.status !== 'pending'}
													className="w-full py-2 px-4 bg-orange-500 hover:bg-orange-600 disabled:bg-gray-300 disabled:cursor-not-allowed text-white font-medium rounded-lg transition-colors"
												>
													{isSending ? 'Sending...' : 'Send Suggested Follow-up'}
												</button>
												
												<button
													onClick={() => {
														const customMessage = prompt('Enter your custom follow-up message:', selectedItem.suggested_nudge.personalized_content)
														if (customMessage) {
															sendFollowUp(selectedItem, customMessage)
														}
													}}
													disabled={isSending || selectedItem.status !== 'pending'}
													className="w-full py-2 px-4 bg-gray-500 hover:bg-gray-600 disabled:bg-gray-300 disabled:cursor-not-allowed text-white font-medium rounded-lg transition-colors"
												>
													Customize & Send
												</button>
											</div>
										</div>
									</div>

									{/* Quick Actions */}
									<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-6">
										<h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
											Quick Actions
										</h4>
										<div className="space-y-3">
											<button
												onClick={() => markAsReplied(selectedItem)}
												className="w-full flex items-center space-x-2 py-2 px-4 bg-green-500 hover:bg-green-600 text-white rounded-lg transition-colors"
											>
												<CheckCircleIcon className="w-4 h-4" />
												<span>Mark as Replied</span>
											</button>
											
											<button
												onClick={() => scheduleReminder(selectedItem, 3)}
												className="w-full flex items-center space-x-2 py-2 px-4 bg-blue-500 hover:bg-blue-600 text-white rounded-lg transition-colors"
											>
												<BellIcon className="w-4 h-4" />
												<span>Remind in 3 Days</span>
											</button>
											
											<button
												onClick={() => scheduleReminder(selectedItem, 7)}
												className="w-full flex items-center space-x-2 py-2 px-4 bg-purple-500 hover:bg-purple-600 text-white rounded-lg transition-colors"
											>
												<BellIcon className="w-4 h-4" />
												<span>Remind in 1 Week</span>
											</button>
										</div>
									</div>

									{/* Follow-up History */}
									{selectedItem.follow_up_count > 0 && (
										<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-6">
											<h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
												Follow-up History
											</h4>
											<div className="space-y-2">
												<div className="flex items-center space-x-2 text-sm text-gray-600 dark:text-gray-400">
													<PaperAirplaneIcon className="w-4 h-4" />
													<span>{selectedItem.follow_up_count} follow-ups sent</span>
												</div>
												{selectedItem.last_follow_up && (
													<div className="flex items-center space-x-2 text-sm text-gray-600 dark:text-gray-400">
														<ClockIcon className="w-4 h-4" />
														<span>Last follow-up: {new Date(selectedItem.last_follow_up).toLocaleDateString()}</span>
													</div>
												)}
											</div>
										</div>
									)}
								</div>
							</div>
						</div>
					)}
				</div>
			</motion.div>
		</motion.div>
	)
}

export default FollowUpTracker

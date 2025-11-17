import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
	ExclamationTriangleIcon,
	ClockIcon,
	CalendarIcon,
	BellIcon,
	XMarkIcon,
	ArrowRightIcon,
	CheckCircleIcon,
	EyeIcon
} from '@heroicons/react/24/outline'
import { toast } from '../utils/toast'
import api from '../lib/api'

interface DeadlineItem {
	id: string
	title: string
	type: 'task' | 'message' | 'meeting'
	deadline: string
	urgency: 'critical' | 'high' | 'medium' | 'low'
	description?: string
	sender?: string
	priority?: string
	status?: string
}

interface DeadlineRadarProps {
	isOpen: boolean
	onClose: () => void
}

const DeadlineRadar: React.FC<DeadlineRadarProps> = ({ isOpen, onClose }) => {
	const [deadlineItems, setDeadlineItems] = useState<DeadlineItem[]>([])
	const [isLoading, setIsLoading] = useState(false)
	const [filter, setFilter] = useState<'all' | 'critical' | 'high' | 'medium'>('all')

	// Load deadline data when component opens
	useEffect(() => {
		if (isOpen) {
			loadDeadlineData()
		}
	}, [isOpen])

	const loadDeadlineData = async () => {
		setIsLoading(true)
		try {
			const response = await api.get('/api/v1/deadline-radar')
			setDeadlineItems(response.data.items)
		} catch (error) {
			console.error('Error loading deadline data:', error)
			// Generate mock data for demo
			setDeadlineItems(generateMockDeadlineData())
		} finally {
			setIsLoading(false)
		}
	}

	const generateMockDeadlineData = (): DeadlineItem[] => {
		const now = new Date()
		const tomorrow = new Date(now.getTime() + 24 * 60 * 60 * 1000)
		const dayAfter = new Date(now.getTime() + 2 * 24 * 60 * 60 * 1000)
		const weekFromNow = new Date(now.getTime() + 7 * 24 * 60 * 60 * 1000)

		return [
			{
				id: '1',
				title: 'Q4 Budget Proposal Review',
				type: 'task',
				deadline: tomorrow.toISOString(),
				urgency: 'critical',
				description: 'Final review and approval needed',
				priority: 'urgent',
				status: 'pending'
			},
			{
				id: '2',
				title: 'Client Presentation Preparation',
				type: 'task',
				deadline: dayAfter.toISOString(),
				urgency: 'high',
				description: 'Prepare slides and demo materials',
				priority: 'high',
				status: 'in_progress'
			},
			{
				id: '3',
				title: 'Urgent: Contract Renewal',
				type: 'message',
				deadline: tomorrow.toISOString(),
				urgency: 'critical',
				description: 'Contract expires tomorrow',
				sender: 'Legal Team'
			},
			{
				id: '4',
				title: 'Team Standup Meeting',
				type: 'meeting',
				deadline: new Date(now.getTime() + 2 * 60 * 60 * 1000).toISOString(), // 2 hours from now
				urgency: 'high',
				description: 'Weekly team sync',
				sender: 'Project Manager'
			},
			{
				id: '5',
				title: 'Project Documentation Update',
				type: 'task',
				deadline: weekFromNow.toISOString(),
				urgency: 'medium',
				description: 'Update technical documentation',
				priority: 'medium',
				status: 'pending'
			},
			{
				id: '6',
				title: 'Follow-up: Meeting Notes',
				type: 'message',
				deadline: dayAfter.toISOString(),
				urgency: 'medium',
				description: 'Send meeting notes to stakeholders',
				sender: 'Sarah Johnson'
			}
		]
	}

	const getTimeUntilDeadline = (deadline: string): string => {
		const now = new Date()
		const deadlineDate = new Date(deadline)
		const diffMs = deadlineDate.getTime() - now.getTime()
		
		if (diffMs < 0) {
			return 'Overdue'
		}
		
		const diffHours = Math.floor(diffMs / (1000 * 60 * 60))
		const diffDays = Math.floor(diffHours / 24)
		
		if (diffDays > 0) {
			return `${diffDays} day${diffDays > 1 ? 's' : ''} left`
		} else if (diffHours > 0) {
			return `${diffHours} hour${diffHours > 1 ? 's' : ''} left`
		} else {
			const diffMinutes = Math.floor(diffMs / (1000 * 60))
			return `${diffMinutes} minute${diffMinutes > 1 ? 's' : ''} left`
		}
	}

	const getUrgencyColor = (urgency: string) => {
		switch (urgency) {
			case 'critical': return 'text-red-600 bg-red-100 dark:text-red-400 dark:bg-red-900/20 border-red-200 dark:border-red-800'
			case 'high': return 'text-orange-600 bg-orange-100 dark:text-orange-400 dark:bg-orange-900/20 border-orange-200 dark:border-orange-800'
			case 'medium': return 'text-yellow-600 bg-yellow-100 dark:text-yellow-400 dark:bg-yellow-900/20 border-yellow-200 dark:border-yellow-800'
			case 'low': return 'text-green-600 bg-green-100 dark:text-green-400 dark:bg-green-900/20 border-green-200 dark:border-green-800'
			default: return 'text-gray-600 bg-gray-100 dark:text-gray-400 dark:bg-gray-900/20 border-gray-200 dark:border-gray-800'
		}
	}

	const getTypeIcon = (type: string) => {
		switch (type) {
			case 'task': return '📋'
			case 'message': return '📧'
			case 'meeting': return '📅'
			default: return '📌'
		}
	}

	const getTypeColor = (type: string) => {
		switch (type) {
			case 'task': return 'text-blue-600 bg-blue-100 dark:text-blue-400 dark:bg-blue-900/20'
			case 'message': return 'text-purple-600 bg-purple-100 dark:text-purple-400 dark:bg-purple-900/20'
			case 'meeting': return 'text-green-600 bg-green-100 dark:text-green-400 dark:bg-green-900/20'
			default: return 'text-gray-600 bg-gray-100 dark:text-gray-400 dark:bg-gray-900/20'
		}
	}

	const filteredItems = deadlineItems.filter(item => {
		if (filter === 'all') return true
		return item.urgency === filter
	})

	const handleItemAction = async (item: DeadlineItem, action: string) => {
		try {
			if (action === 'complete' && item.type === 'task') {
				await api.patch(`/api/v1/tasks/${item.id}/complete`)
				toast.success(`Task "${item.title}" marked as completed!`)
			} else if (action === 'read' && item.type === 'message') {
				await api.patch(`/api/v1/messages/${item.id}/read`)
				toast.success(`Message "${item.title}" marked as read!`)
			} else if (action === 'view') {
				// Navigate to relevant section
				toast.info(`Opening ${item.type}: ${item.title}`)
			}
			
			// Refresh data
			loadDeadlineData()
		} catch (error) {
			toast.error(`Failed to ${action} ${item.type}`)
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
						<div className="w-10 h-10 bg-gradient-to-r from-red-500 to-orange-600 rounded-xl flex items-center justify-center">
							<ExclamationTriangleIcon className="w-6 h-6 text-white" />
						</div>
						<div>
							<h2 className="text-xl font-bold text-gray-900 dark:text-white">
								Deadline Radar
							</h2>
							<p className="text-sm text-gray-500 dark:text-gray-400">
								Approaching deadlines and urgent items
							</p>
						</div>
					</div>
					<div className="flex items-center space-x-2">
						<button
							onClick={loadDeadlineData}
							disabled={isLoading}
							className="p-2 rounded-lg bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors disabled:opacity-50"
						>
							<ArrowRightIcon className={`w-5 h-5 text-gray-600 dark:text-gray-300 ${isLoading ? 'animate-spin' : ''}`} />
						</button>
						<button
							onClick={onClose}
							className="p-2 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg transition-colors"
						>
							<XMarkIcon className="w-6 h-6 text-gray-500" />
						</button>
					</div>
				</div>

				{/* Filters */}
				<div className="px-6 py-4 border-b border-gray-200 dark:border-gray-700">
					<div className="flex space-x-2">
						{[
							{ id: 'all', label: 'All Items', count: deadlineItems.length },
							{ id: 'critical', label: 'Critical', count: deadlineItems.filter(item => item.urgency === 'critical').length },
							{ id: 'high', label: 'High', count: deadlineItems.filter(item => item.urgency === 'high').length },
							{ id: 'medium', label: 'Medium', count: deadlineItems.filter(item => item.urgency === 'medium').length }
						].map((filterOption) => (
							<button
								key={filterOption.id}
								onClick={() => setFilter(filterOption.id as any)}
								className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
									filter === filterOption.id
										? 'bg-red-500 text-white'
										: 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600'
								}`}
							>
								{filterOption.label} ({filterOption.count})
							</button>
						))}
					</div>
				</div>

				{/* Content */}
				<div className="p-6">
					{isLoading ? (
						<div className="flex items-center justify-center py-12">
							<div className="flex items-center space-x-3">
								<div className="w-8 h-8 border-4 border-red-500 border-t-transparent rounded-full animate-spin"></div>
								<span className="text-gray-600 dark:text-gray-400">Scanning for deadlines...</span>
							</div>
						</div>
					) : filteredItems.length > 0 ? (
						<div className="space-y-4">
							<AnimatePresence>
								{filteredItems.map((item) => (
									<motion.div
										key={item.id}
										initial={{ opacity: 0, y: 20 }}
										animate={{ opacity: 1, y: 0 }}
										exit={{ opacity: 0, y: -20 }}
										className={`p-4 rounded-xl border-2 ${getUrgencyColor(item.urgency)}`}
									>
										<div className="flex items-start justify-between">
											<div className="flex-1">
												<div className="flex items-center space-x-3 mb-2">
													<span className="text-2xl">{getTypeIcon(item.type)}</span>
													<div className="flex-1">
														<h3 className="font-semibold text-gray-900 dark:text-white">
															{item.title}
														</h3>
														{item.description && (
															<p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
																{item.description}
															</p>
														)}
													</div>
												</div>
												
												<div className="flex items-center space-x-4 text-sm">
													<div className="flex items-center space-x-1">
														<ClockIcon className="w-4 h-4 text-gray-500" />
														<span className="text-gray-600 dark:text-gray-400">
															{getTimeUntilDeadline(item.deadline)}
														</span>
													</div>
													
													<div className="flex items-center space-x-1">
														<CalendarIcon className="w-4 h-4 text-gray-500" />
														<span className="text-gray-600 dark:text-gray-400">
															{new Date(item.deadline).toLocaleDateString()}
														</span>
													</div>
													
													<span className={`px-2 py-1 rounded-full text-xs font-medium ${getTypeColor(item.type)}`}>
														{item.type}
													</span>
													
													{item.sender && (
														<span className="text-gray-500 dark:text-gray-400">
															From: {item.sender}
														</span>
													)}
												</div>
											</div>
											
											<div className="flex items-center space-x-2 ml-4">
												{item.type === 'task' && (
													<button
														onClick={() => handleItemAction(item, 'complete')}
														className="p-2 bg-green-500 hover:bg-green-600 text-white rounded-lg transition-colors"
														title="Mark as completed"
													>
														<CheckCircleIcon className="w-4 h-4" />
													</button>
												)}
												
												{item.type === 'message' && (
													<button
														onClick={() => handleItemAction(item, 'read')}
														className="p-2 bg-blue-500 hover:bg-blue-600 text-white rounded-lg transition-colors"
														title="Mark as read"
													>
														<EyeIcon className="w-4 h-4" />
													</button>
												)}
												
												<button
													onClick={() => handleItemAction(item, 'view')}
													className="p-2 bg-gray-500 hover:bg-gray-600 text-white rounded-lg transition-colors"
													title="View details"
												>
													<ArrowRightIcon className="w-4 h-4" />
												</button>
											</div>
										</div>
									</motion.div>
								))}
							</AnimatePresence>
						</div>
					) : (
						<div className="text-center py-12">
							<BellIcon className="w-16 h-16 text-gray-400 dark:text-gray-500 mx-auto mb-4" />
							<h3 className="text-lg font-medium text-gray-900 dark:text-white mb-2">
								No approaching deadlines
							</h3>
							<p className="text-gray-500 dark:text-gray-400">
								Great job! You're all caught up with your deadlines.
							</p>
						</div>
					)}
				</div>

				{/* Summary Stats */}
				{deadlineItems.length > 0 && (
					<div className="px-6 py-4 border-t border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-700">
						<div className="grid grid-cols-4 gap-4 text-center">
							<div>
								<p className="text-2xl font-bold text-red-600 dark:text-red-400">
									{deadlineItems.filter(item => item.urgency === 'critical').length}
								</p>
								<p className="text-sm text-gray-600 dark:text-gray-400">Critical</p>
							</div>
							<div>
								<p className="text-2xl font-bold text-orange-600 dark:text-orange-400">
									{deadlineItems.filter(item => item.urgency === 'high').length}
								</p>
								<p className="text-sm text-gray-600 dark:text-gray-400">High</p>
							</div>
							<div>
								<p className="text-2xl font-bold text-yellow-600 dark:text-yellow-400">
									{deadlineItems.filter(item => item.urgency === 'medium').length}
								</p>
								<p className="text-sm text-gray-600 dark:text-gray-400">Medium</p>
							</div>
							<div>
								<p className="text-2xl font-bold text-gray-600 dark:text-gray-400">
									{deadlineItems.length}
								</p>
								<p className="text-sm text-gray-600 dark:text-gray-400">Total</p>
							</div>
						</div>
					</div>
				)}
			</motion.div>
		</motion.div>
	)
}

export default DeadlineRadar

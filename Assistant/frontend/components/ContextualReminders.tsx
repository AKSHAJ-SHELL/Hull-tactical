import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
	BellIcon,
	ComputerDesktopIcon,
	GlobeAltIcon,
	ClockIcon,
	XMarkIcon,
	PlusIcon,
	TrashIcon,
	PencilIcon,
	CheckCircleIcon,
	ExclamationTriangleIcon,
	SparklesIcon,
	EyeIcon,
	EyeSlashIcon
} from '@heroicons/react/24/outline'
import { toast } from '../utils/toast'
import api from '../lib/api'

interface ContextualReminder {
	id: string
	title: string
	description: string
	trigger_type: 'app' | 'website' | 'time' | 'location'
	trigger_value: string
	reminder_message: string
	is_active: boolean
	created_at: string
	last_triggered?: string
	trigger_count: number
	priority: 'low' | 'medium' | 'high'
	category: string
	conditions?: {
		time_range?: { start: string; end: string }
		days_of_week?: number[]
		frequency?: 'once' | 'daily' | 'weekly' | 'monthly'
	}
}

interface AppActivity {
	app_name: string
	window_title: string
	url?: string
	timestamp: string
	duration: number
}

interface ContextualRemindersProps {
	isOpen: boolean
	onClose: () => void
}

const ContextualReminders: React.FC<ContextualRemindersProps> = ({ isOpen, onClose }) => {
	const [reminders, setReminders] = useState<ContextualReminder[]>([])
	const [isLoading, setIsLoading] = useState(false)
	const [isCreating, setIsCreating] = useState(false)
	const [selectedReminder, setSelectedReminder] = useState<ContextualReminder | null>(null)
	const [showCreateForm, setShowCreateForm] = useState(false)
	const [recentActivity, setRecentActivity] = useState<AppActivity[]>([])
	const [isMonitoring, setIsMonitoring] = useState(false)

	// Form state
	const [formData, setFormData] = useState({
		title: '',
		description: '',
		trigger_type: 'app' as 'app' | 'website' | 'time' | 'location',
		trigger_value: '',
		reminder_message: '',
		priority: 'medium' as 'low' | 'medium' | 'high',
		category: 'work',
		is_active: true
	})

	useEffect(() => {
		if (isOpen) {
			loadReminders()
			loadRecentActivity()
			startActivityMonitoring()
		} else {
			stopActivityMonitoring()
		}
	}, [isOpen])

	const loadReminders = async () => {
		setIsLoading(true)
		try {
			const response = await api.get('/api/v1/contextual-reminders/')
			setReminders(response.data)
		} catch (error) {
			console.error('Error loading reminders:', error)
			// Generate mock data for demo
			setReminders(generateMockReminders())
		} finally {
			setIsLoading(false)
		}
	}

	const generateMockReminders = (): ContextualReminder[] => {
		return [
			{
				id: 'reminder_1',
				title: 'Review Slack Messages',
				description: 'Check and respond to important Slack messages',
				trigger_type: 'app',
				trigger_value: 'Slack',
				reminder_message: 'You have unread messages in Slack. Take a moment to review them.',
				is_active: true,
				created_at: '2024-12-10T09:00:00Z',
				last_triggered: '2024-12-14T14:30:00Z',
				trigger_count: 12,
				priority: 'medium',
				category: 'communication',
				conditions: {
					time_range: { start: '09:00', end: '17:00' },
					days_of_week: [1, 2, 3, 4, 5],
					frequency: 'daily'
				}
			},
			{
				id: 'reminder_2',
				title: 'Update Project Status',
				description: 'Update project status when opening Jira',
				trigger_type: 'website',
				trigger_value: 'jira.company.com',
				reminder_message: 'Remember to update your project status in Jira.',
				is_active: true,
				created_at: '2024-12-08T10:00:00Z',
				last_triggered: '2024-12-13T11:15:00Z',
				trigger_count: 8,
				priority: 'high',
				category: 'work',
				conditions: {
					time_range: { start: '08:00', end: '18:00' },
					days_of_week: [1, 2, 3, 4, 5],
					frequency: 'daily'
				}
			},
			{
				id: 'reminder_3',
				title: 'Take a Break',
				description: 'Remind to take breaks during long coding sessions',
				trigger_type: 'app',
				trigger_value: 'Visual Studio Code',
				reminder_message: 'You\'ve been coding for a while. Consider taking a 5-minute break.',
				is_active: true,
				created_at: '2024-12-05T14:00:00Z',
				last_triggered: '2024-12-14T16:45:00Z',
				trigger_count: 25,
				priority: 'low',
				category: 'health',
				conditions: {
					time_range: { start: '09:00', end: '18:00' },
					days_of_week: [1, 2, 3, 4, 5],
					frequency: 'daily'
				}
			},
			{
				id: 'reminder_4',
				title: 'Check Email',
				description: 'Check email when opening browser',
				trigger_type: 'website',
				trigger_value: 'gmail.com',
				reminder_message: 'Don\'t forget to check your email for important messages.',
				is_active: false,
				created_at: '2024-12-01T08:00:00Z',
				last_triggered: '2024-12-10T09:30:00Z',
				trigger_count: 15,
				priority: 'medium',
				category: 'communication',
				conditions: {
					time_range: { start: '08:00', end: '17:00' },
					days_of_week: [1, 2, 3, 4, 5],
					frequency: 'daily'
				}
			}
		]
	}

	const loadRecentActivity = async () => {
		try {
			const response = await api.get('/api/v1/contextual-reminders/activity')
			setRecentActivity(response.data)
		} catch (error) {
			console.error('Error loading activity:', error)
			// Generate mock activity data
			setRecentActivity([
				{
					app_name: 'Slack',
					window_title: 'AI Secretary Team - Slack',
					timestamp: '2024-12-14T16:30:00Z',
					duration: 1200
				},
				{
					app_name: 'Visual Studio Code',
					window_title: 'Dashboard.tsx - AI Secretary',
					timestamp: '2024-12-14T16:15:00Z',
					duration: 900
				},
				{
					app_name: 'Chrome',
					window_title: 'Gmail - Inbox',
					url: 'https://gmail.com',
					timestamp: '2024-12-14T16:00:00Z',
					duration: 600
				},
				{
					app_name: 'Jira',
					window_title: 'Project Dashboard - Jira',
					url: 'https://jira.company.com',
					timestamp: '2024-12-14T15:45:00Z',
					duration: 1800
				}
			])
		}
	}

	const startActivityMonitoring = () => {
		setIsMonitoring(true)
		// In a real implementation, this would:
		// 1. Request permission to monitor app usage
		// 2. Set up event listeners for app focus/blur
		// 3. Track website visits
		// 4. Send activity data to backend
		console.log('Activity monitoring started')
	}

	const stopActivityMonitoring = () => {
		setIsMonitoring(false)
		console.log('Activity monitoring stopped')
	}

	const createReminder = async () => {
		if (!formData.title || !formData.trigger_value || !formData.reminder_message) {
			toast.error('Please fill in all required fields')
			return
		}

		setIsCreating(true)
		try {
			const response = await api.post('/api/v1/contextual-reminders/', formData)
			setReminders(prev => [response.data, ...prev])
			setShowCreateForm(false)
			resetForm()
			toast.success('Contextual reminder created successfully!')
		} catch (error) {
			console.error('Error creating reminder:', error)
			toast.error('Failed to create reminder')
		} finally {
			setIsCreating(false)
		}
	}

	const updateReminder = async (id: string, updates: Partial<ContextualReminder>) => {
		try {
			const response = await api.patch(`/api/v1/contextual-reminders/${id}`, updates)
			setReminders(prev => prev.map(r => r.id === id ? response.data : r))
			toast.success('Reminder updated successfully!')
		} catch (error) {
			console.error('Error updating reminder:', error)
			toast.error('Failed to update reminder')
		}
	}

	const deleteReminder = async (id: string) => {
		try {
			await api.delete(`/api/v1/contextual-reminders/${id}`)
			setReminders(prev => prev.filter(r => r.id !== id))
			toast.success('Reminder deleted successfully!')
		} catch (error) {
			console.error('Error deleting reminder:', error)
			toast.error('Failed to delete reminder')
		}
	}

	const resetForm = () => {
		setFormData({
			title: '',
			description: '',
			trigger_type: 'app',
			trigger_value: '',
			reminder_message: '',
			priority: 'medium',
			category: 'work',
			is_active: true
		})
	}

	const getTriggerIcon = (type: string) => {
		switch (type) {
			case 'app': return <ComputerDesktopIcon className="w-5 h-5" />
			case 'website': return <GlobeAltIcon className="w-5 h-5" />
			case 'time': return <ClockIcon className="w-5 h-5" />
			case 'location': return <BellIcon className="w-5 h-5" />
			default: return <BellIcon className="w-5 h-5" />
		}
	}

	const getPriorityColor = (priority: string) => {
		switch (priority) {
			case 'high': return 'text-red-600 bg-red-100 dark:text-red-400 dark:bg-red-900/20'
			case 'medium': return 'text-yellow-600 bg-yellow-100 dark:text-yellow-400 dark:bg-yellow-900/20'
			case 'low': return 'text-green-600 bg-green-100 dark:text-green-400 dark:bg-green-900/20'
			default: return 'text-gray-600 bg-gray-100 dark:text-gray-400 dark:bg-gray-900/20'
		}
	}

	const formatDuration = (seconds: number) => {
		const minutes = Math.floor(seconds / 60)
		const hours = Math.floor(minutes / 60)
		if (hours > 0) {
			return `${hours}h ${minutes % 60}m`
		}
		return `${minutes}m`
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
				className="bg-white dark:bg-gray-800 rounded-2xl shadow-2xl w-full max-w-6xl max-h-[90vh] overflow-y-auto"
			>
				{/* Header */}
				<div className="flex items-center justify-between p-6 border-b border-gray-200 dark:border-gray-700">
					<div className="flex items-center space-x-3">
						<div className="w-10 h-10 bg-gradient-to-r from-indigo-500 to-purple-600 rounded-xl flex items-center justify-center">
							<BellIcon className="w-6 h-6 text-white" />
						</div>
						<div>
							<h2 className="text-xl font-bold text-gray-900 dark:text-white">
								Contextual Reminders
							</h2>
							<p className="text-sm text-gray-500 dark:text-gray-400">
								Smart reminders based on your activity
							</p>
						</div>
					</div>
					<div className="flex items-center space-x-2">
						<div className={`flex items-center space-x-2 px-3 py-1 rounded-full text-sm ${
							isMonitoring 
								? 'bg-green-100 dark:bg-green-900/20 text-green-700 dark:text-green-400' 
								: 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-400'
						}`}>
							<div className={`w-2 h-2 rounded-full ${isMonitoring ? 'bg-green-500' : 'bg-gray-400'}`}></div>
							<span>{isMonitoring ? 'Monitoring' : 'Stopped'}</span>
						</div>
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
					{!showCreateForm ? (
						<div className="space-y-6">
							{/* Controls */}
							<div className="flex items-center justify-between">
								<div className="flex items-center space-x-4">
									<h3 className="text-lg font-semibold text-gray-900 dark:text-white">
										Active Reminders ({reminders.filter(r => r.is_active).length})
									</h3>
									<span className="text-sm text-gray-500 dark:text-gray-400">
										Total triggers: {reminders.reduce((sum, r) => sum + r.trigger_count, 0)}
									</span>
								</div>
								<button
									onClick={() => setShowCreateForm(true)}
									className="flex items-center space-x-2 px-4 py-2 bg-indigo-500 hover:bg-indigo-600 text-white rounded-lg transition-colors"
								>
									<PlusIcon className="w-4 h-4" />
									<span>Create Reminder</span>
								</button>
							</div>

							{/* Recent Activity */}
							<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-4">
								<h4 className="text-sm font-semibold text-gray-900 dark:text-white mb-3">
									Recent Activity
								</h4>
								<div className="space-y-2">
									{recentActivity.slice(0, 3).map((activity, index) => (
										<div key={index} className="flex items-center justify-between text-sm">
											<div className="flex items-center space-x-2">
												<span className="text-gray-600 dark:text-gray-400">{activity.app_name}</span>
												{activity.url && (
													<span className="text-gray-500 dark:text-gray-500">•</span>
												)}
												{activity.url && (
													<span className="text-gray-500 dark:text-gray-500 text-xs">
														{activity.url}
													</span>
												)}
											</div>
											<span className="text-gray-500 dark:text-gray-400">
												{formatDuration(activity.duration)}
											</span>
										</div>
									))}
								</div>
							</div>

							{/* Reminders List */}
							{isLoading ? (
								<div className="flex items-center justify-center py-12">
									<div className="w-8 h-8 border-4 border-indigo-500 border-t-transparent rounded-full animate-spin mr-4"></div>
									<p className="text-lg text-gray-600 dark:text-gray-300">Loading reminders...</p>
								</div>
							) : reminders.length > 0 ? (
								<div className="space-y-4">
									{reminders.map((reminder) => (
										<motion.div
											key={reminder.id}
											initial={{ opacity: 0, y: 20 }}
											animate={{ opacity: 1, y: 0 }}
											className="bg-white dark:bg-gray-700 rounded-xl p-6 border border-gray-200 dark:border-gray-600"
										>
											<div className="flex items-start justify-between">
												<div className="flex-1">
													<div className="flex items-center space-x-3 mb-3">
														<div className="flex items-center space-x-2">
															{getTriggerIcon(reminder.trigger_type)}
															<span className="font-semibold text-gray-900 dark:text-white">
																{reminder.title}
															</span>
														</div>
														<span className={`px-2 py-1 text-xs font-medium rounded-full ${getPriorityColor(reminder.priority)}`}>
															{reminder.priority}
														</span>
														<span className={`px-2 py-1 text-xs font-medium rounded-full ${
															reminder.is_active 
																? 'bg-green-100 dark:bg-green-900/20 text-green-700 dark:text-green-400'
																: 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-400'
														}`}>
															{reminder.is_active ? 'Active' : 'Inactive'}
														</span>
													</div>
													
													<p className="text-sm text-gray-600 dark:text-gray-400 mb-3">
														{reminder.description}
													</p>
													
													<div className="bg-gray-50 dark:bg-gray-800 rounded-lg p-3 mb-3">
														<p className="text-sm text-gray-700 dark:text-gray-300">
															<strong>Trigger:</strong> When {reminder.trigger_type} "{reminder.trigger_value}" is detected
														</p>
														<p className="text-sm text-gray-700 dark:text-gray-300 mt-1">
															<strong>Message:</strong> {reminder.reminder_message}
														</p>
													</div>
													
													<div className="flex items-center space-x-4 text-sm text-gray-500 dark:text-gray-400">
														<div className="flex items-center space-x-1">
															<BellIcon className="w-4 h-4" />
															<span>{reminder.trigger_count} triggers</span>
														</div>
														{reminder.last_triggered && (
															<div className="flex items-center space-x-1">
																<ClockIcon className="w-4 h-4" />
																<span>Last: {new Date(reminder.last_triggered).toLocaleDateString()}</span>
															</div>
														)}
														<span className="px-2 py-1 bg-gray-100 dark:bg-gray-600 text-gray-700 dark:text-gray-300 text-xs rounded">
															{reminder.category}
														</span>
													</div>
												</div>
												
												<div className="flex items-center space-x-2 ml-4">
													<button
														onClick={() => updateReminder(reminder.id, { is_active: !reminder.is_active })}
														className={`p-2 rounded-lg transition-colors ${
															reminder.is_active 
																? 'bg-gray-100 dark:bg-gray-600 hover:bg-gray-200 dark:hover:bg-gray-500' 
																: 'bg-green-100 dark:bg-green-900/20 hover:bg-green-200 dark:hover:bg-green-900/30'
														}`}
														title={reminder.is_active ? 'Deactivate' : 'Activate'}
													>
														{reminder.is_active ? (
															<EyeSlashIcon className="w-4 h-4 text-gray-600 dark:text-gray-400" />
														) : (
															<EyeIcon className="w-4 h-4 text-green-600 dark:text-green-400" />
														)}
													</button>
													<button
														onClick={() => setSelectedReminder(reminder)}
														className="p-2 bg-blue-100 dark:bg-blue-900/20 hover:bg-blue-200 dark:hover:bg-blue-900/30 rounded-lg transition-colors"
														title="Edit"
													>
														<PencilIcon className="w-4 h-4 text-blue-600 dark:text-blue-400" />
													</button>
													<button
														onClick={() => deleteReminder(reminder.id)}
														className="p-2 bg-red-100 dark:bg-red-900/20 hover:bg-red-200 dark:hover:bg-red-900/30 rounded-lg transition-colors"
														title="Delete"
													>
														<TrashIcon className="w-4 h-4 text-red-600 dark:text-red-400" />
													</button>
												</div>
											</div>
										</motion.div>
									))}
								</div>
							) : (
								<div className="text-center py-12">
									<BellIcon className="w-16 h-16 text-gray-300 dark:text-gray-600 mx-auto mb-4" />
									<p className="text-lg text-gray-600 dark:text-gray-300 mb-2">No contextual reminders yet</p>
									<p className="text-sm text-gray-500 dark:text-gray-400 mb-4">
										Create your first contextual reminder to get started
									</p>
									<button
										onClick={() => setShowCreateForm(true)}
										className="px-4 py-2 bg-indigo-500 hover:bg-indigo-600 text-white rounded-lg transition-colors"
									>
										Create Your First Reminder
									</button>
								</div>
							)}
						</div>
					) : (
						/* Create Form */
						<div className="space-y-6">
							<div className="flex items-center justify-between">
								<h3 className="text-lg font-semibold text-gray-900 dark:text-white">
									Create Contextual Reminder
								</h3>
								<button
									onClick={() => { setShowCreateForm(false); resetForm(); }}
									className="p-2 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg transition-colors"
								>
									<XMarkIcon className="w-5 h-5 text-gray-500" />
								</button>
							</div>

							<div className="grid grid-cols-1 md:grid-cols-2 gap-6">
								<div>
									<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
										Title *
									</label>
									<input
										type="text"
										value={formData.title}
										onChange={(e) => setFormData(prev => ({ ...prev, title: e.target.value }))}
										className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
										placeholder="e.g., Review Slack Messages"
									/>
								</div>

								<div>
									<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
										Category
									</label>
									<select
										value={formData.category}
										onChange={(e) => setFormData(prev => ({ ...prev, category: e.target.value }))}
										className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
									>
										<option value="work">Work</option>
										<option value="personal">Personal</option>
										<option value="health">Health</option>
										<option value="communication">Communication</option>
										<option value="learning">Learning</option>
									</select>
								</div>

								<div>
									<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
										Trigger Type *
									</label>
									<select
										value={formData.trigger_type}
										onChange={(e) => setFormData(prev => ({ ...prev, trigger_type: e.target.value as any }))}
										className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
									>
										<option value="app">Application</option>
										<option value="website">Website</option>
										<option value="time">Time-based</option>
										<option value="location">Location-based</option>
									</select>
								</div>

								<div>
									<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
										Trigger Value *
									</label>
									<input
										type="text"
										value={formData.trigger_value}
										onChange={(e) => setFormData(prev => ({ ...prev, trigger_value: e.target.value }))}
										className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
										placeholder={formData.trigger_type === 'app' ? 'e.g., Slack' : formData.trigger_type === 'website' ? 'e.g., gmail.com' : 'e.g., 09:00'}
									/>
								</div>

								<div className="md:col-span-2">
									<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
										Description
									</label>
									<textarea
										value={formData.description}
										onChange={(e) => setFormData(prev => ({ ...prev, description: e.target.value }))}
										rows={2}
										className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
										placeholder="Describe what this reminder is for..."
									/>
								</div>

								<div className="md:col-span-2">
									<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
										Reminder Message *
									</label>
									<textarea
										value={formData.reminder_message}
										onChange={(e) => setFormData(prev => ({ ...prev, reminder_message: e.target.value }))}
										rows={3}
										className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
										placeholder="The message that will be shown when the trigger is activated..."
									/>
								</div>

								<div>
									<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
										Priority
									</label>
									<select
										value={formData.priority}
										onChange={(e) => setFormData(prev => ({ ...prev, priority: e.target.value as any }))}
										className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
									>
										<option value="low">Low</option>
										<option value="medium">Medium</option>
										<option value="high">High</option>
									</select>
								</div>

								<div className="flex items-center">
									<label className="flex items-center space-x-2">
										<input
											type="checkbox"
											checked={formData.is_active}
											onChange={(e) => setFormData(prev => ({ ...prev, is_active: e.target.checked }))}
											className="rounded border-gray-300 text-indigo-600 focus:ring-indigo-500"
										/>
										<span className="text-sm text-gray-700 dark:text-gray-300">Active immediately</span>
									</label>
								</div>
							</div>

							<div className="flex items-center justify-end space-x-3">
								<button
									onClick={() => { setShowCreateForm(false); resetForm(); }}
									className="px-4 py-2 text-gray-600 dark:text-gray-400 hover:text-gray-800 dark:hover:text-gray-200 transition-colors"
								>
									Cancel
								</button>
								<button
									onClick={createReminder}
									disabled={isCreating}
									className="px-6 py-2 bg-indigo-500 hover:bg-indigo-600 disabled:bg-gray-300 disabled:cursor-not-allowed text-white rounded-lg transition-colors"
								>
									{isCreating ? 'Creating...' : 'Create Reminder'}
								</button>
							</div>
						</div>
					)}
				</div>
			</motion.div>
		</motion.div>
	)
}

export default ContextualReminders

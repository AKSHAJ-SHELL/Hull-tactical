import React, { useState } from 'react'
import { motion } from 'framer-motion'
import { 
	CalendarIcon, 
	ClockIcon, 
	MapPinIcon,
	UserGroupIcon,
	PlusIcon,
	ArrowPathIcon
} from '@heroicons/react/24/outline'
import { toast } from '../utils/toast'
import axios from 'axios'

interface ScheduleEvent {
	id: string
	title: string
	description: string
	start_time: string
	end_time: string
	location?: string
	attendees: string[]
	priority: number
	status: string
}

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

interface ScheduleProps {
	events: ScheduleEvent[]
	tasks: Task[]
	onRefresh: () => void
}

const Schedule: React.FC<ScheduleProps> = ({ events, tasks, onRefresh }) => {
	const [selectedDate, setSelectedDate] = useState(new Date())
	const [view, setView] = useState<'day' | 'week' | 'month'>('day')
	const [isRefreshing, setIsRefreshing] = useState(false)

	const handleRefresh = async () => {
		setIsRefreshing(true)
		try {
			await onRefresh()
			toast.success('Schedule refreshed')
		} catch (error) {
			toast.error('Failed to refresh schedule')
		} finally {
			setIsRefreshing(false)
		}
	}

	const getPriorityColor = (priority: number) => {
		switch (priority) {
			case 5: return 'text-red-600 bg-red-100 dark:text-red-400 dark:bg-red-900/20'
			case 4: return 'text-orange-600 bg-orange-100 dark:text-orange-400 dark:bg-orange-900/20'
			case 3: return 'text-yellow-600 bg-yellow-100 dark:text-yellow-400 dark:bg-yellow-900/20'
			case 2: return 'text-blue-600 bg-blue-100 dark:text-blue-400 dark:bg-blue-900/20'
			default: return 'text-green-600 bg-green-100 dark:text-green-400 dark:bg-green-900/20'
		}
	}

	const getStatusColor = (status: string) => {
		switch (status) {
			case 'completed': return 'text-green-600 bg-green-100 dark:text-green-400 dark:bg-green-900/20'
			case 'in_progress': return 'text-blue-600 bg-blue-100 dark:text-blue-400 dark:bg-blue-900/20'
			case 'cancelled': return 'text-gray-600 bg-gray-100 dark:text-gray-400 dark:bg-gray-900/20'
			default: return 'text-yellow-600 bg-yellow-100 dark:text-yellow-400 dark:bg-yellow-900/20'
		}
	}

	const formatTime = (dateString: string) => {
		return new Date(dateString).toLocaleTimeString('en-US', {
			hour: '2-digit',
			minute: '2-digit'
		})
	}

	const formatDate = (dateString: string) => {
		return new Date(dateString).toLocaleDateString('en-US', {
			month: 'short',
			day: 'numeric',
			year: 'numeric'
		})
	}

	return (
		<div className="h-full flex flex-col bg-white dark:bg-gray-800">
			{/* Header */}
			<div className="p-6 border-b border-gray-200 dark:border-gray-700">
				<div className="flex items-center justify-between mb-4">
					<h2 className="text-2xl font-bold text-gray-900 dark:text-white">
						Schedule & Tasks
					</h2>
					<div className="flex items-center space-x-4">
						{/* View Toggle */}
						<div className="flex rounded-lg bg-gray-100 dark:bg-gray-700 p-1">
							{['day', 'week', 'month'].map((viewType) => (
								<button
									key={viewType}
									onClick={() => setView(viewType as any)}
									className={`px-3 py-1 text-sm rounded-md transition-colors ${
										view === viewType
											? 'bg-white dark:bg-gray-600 text-gray-900 dark:text-white shadow-sm'
											: 'text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white'
									}`}
								>
									{viewType.charAt(0).toUpperCase() + viewType.slice(1)}
								</button>
							))}
						</div>

						{/* Refresh Button */}
						<button
							onClick={handleRefresh}
							disabled={isRefreshing}
							className="p-2 rounded-lg bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors disabled:opacity-50"
						>
							<ArrowPathIcon className={`w-4 h-4 text-gray-600 dark:text-gray-300 ${isRefreshing ? 'animate-spin' : ''}`} />
						</button>

						{/* Add Event Button */}
						<button className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors">
							<PlusIcon className="w-4 h-4" />
							<span>Add Event</span>
						</button>
					</div>
				</div>

				{/* Date Selector */}
				<div className="flex items-center space-x-4">
					<CalendarIcon className="w-5 h-5 text-gray-500 dark:text-gray-400" />
					<input
						type="date"
						value={selectedDate.toISOString().split('T')[0]}
						onChange={(e) => setSelectedDate(new Date(e.target.value))}
						className="px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-blue-500 focus:border-transparent"
					/>
				</div>
			</div>

			{/* Content */}
			<div className="flex-1 overflow-hidden">
				<div className="h-full grid grid-cols-1 lg:grid-cols-2 gap-6 p-6">
					{/* Events */}
					<div className="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
						<div className="p-4 border-b border-gray-200 dark:border-gray-700">
							<h3 className="text-lg font-semibold text-gray-900 dark:text-white">
								Today's Events ({events.length})
							</h3>
						</div>
						<div className="overflow-y-auto max-h-96">
							{events.length > 0 ? (
								<div className="p-4 space-y-4">
									{events.map((event) => (
										<motion.div
											key={event.id}
											initial={{ opacity: 0, y: 20 }}
											animate={{ opacity: 1, y: 0 }}
											className="p-4 border border-gray-200 dark:border-gray-700 rounded-lg hover:shadow-md transition-shadow"
										>
											<div className="flex items-start justify-between">
												<div className="flex-1">
													<h4 className="text-sm font-semibold text-gray-900 dark:text-white mb-1">
														{event.title}
													</h4>
													{event.description && (
														<p className="text-sm text-gray-600 dark:text-gray-400 mb-2">
															{event.description}
														</p>
													)}
													<div className="flex items-center space-x-4 text-xs text-gray-500 dark:text-gray-400">
														<div className="flex items-center space-x-1">
															<ClockIcon className="w-3 h-3" />
															<span>{formatTime(event.start_time)} - {formatTime(event.end_time)}</span>
														</div>
														{event.location && (
															<div className="flex items-center space-x-1">
																<MapPinIcon className="w-3 h-3" />
																<span>{event.location}</span>
															</div>
														)}
														{event.attendees.length > 0 && (
															<div className="flex items-center space-x-1">
																<UserGroupIcon className="w-3 h-3" />
																<span>{event.attendees.length} attendees</span>
															</div>
														)}
													</div>
												</div>
												<div className="flex flex-col space-y-2">
													<span className={`px-2 py-1 text-xs rounded-full ${getPriorityColor(event.priority)}`}>
														Priority {event.priority}
													</span>
													<span className={`px-2 py-1 text-xs rounded-full ${getStatusColor(event.status)}`}>
														{event.status}
													</span>
												</div>
											</div>
										</motion.div>
									))}
								</div>
							) : (
								<div className="p-8 text-center">
									<CalendarIcon className="w-12 h-12 text-gray-400 dark:text-gray-500 mx-auto mb-4" />
									<h3 className="text-lg font-medium text-gray-900 dark:text-white mb-2">
										No events today
									</h3>
									<p className="text-gray-500 dark:text-gray-400">
										Your schedule is clear for today
									</p>
								</div>
							)}
						</div>
					</div>

					{/* Tasks */}
					<div className="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
						<div className="p-4 border-b border-gray-200 dark:border-gray-700">
							<h3 className="text-lg font-semibold text-gray-900 dark:text-white">
								Tasks ({tasks.length})
							</h3>
						</div>
						<div className="overflow-y-auto max-h-96">
							{tasks.length > 0 ? (
								<div className="p-4 space-y-4">
									{tasks.map((task) => (
										<motion.div
											key={task.id}
											initial={{ opacity: 0, y: 20 }}
											animate={{ opacity: 1, y: 0 }}
											className="p-4 border border-gray-200 dark:border-gray-700 rounded-lg hover:shadow-md transition-shadow"
										>
											<div className="flex items-start justify-between">
												<div className="flex-1">
													<h4 className="text-sm font-semibold text-gray-900 dark:text-white mb-1">
														{task.title}
													</h4>
													{task.description && (
														<p className="text-sm text-gray-600 dark:text-gray-400 mb-2">
															{task.description}
														</p>
													)}
													<div className="flex items-center space-x-4 text-xs text-gray-500 dark:text-gray-400">
														<div className="flex items-center space-x-1">
															<ClockIcon className="w-3 h-3" />
															<span>{task.estimated_duration} min</span>
														</div>
														{task.due_date && (
															<div className="flex items-center space-x-1">
																<CalendarIcon className="w-3 h-3" />
																<span>{formatDate(task.due_date)}</span>
															</div>
														)}
														{task.tags.length > 0 && (
															<div className="flex items-center space-x-1">
																<span className="text-xs bg-gray-100 dark:bg-gray-700 px-2 py-1 rounded">
																	{task.tags[0]}
																</span>
															</div>
														)}
													</div>
												</div>
												<div className="flex flex-col space-y-2">
													<span className={`px-2 py-1 text-xs rounded-full ${getPriorityColor(task.priority)}`}>
														Priority {task.priority}
													</span>
													<span className={`px-2 py-1 text-xs rounded-full ${getStatusColor(task.status)}`}>
														{task.status}
													</span>
												</div>
											</div>
										</motion.div>
									))}
								</div>
							) : (
								<div className="p-8 text-center">
									<CalendarIcon className="w-12 h-12 text-gray-400 dark:text-gray-500 mx-auto mb-4" />
									<h3 className="text-lg font-medium text-gray-900 dark:text-white mb-2">
										No tasks
									</h3>
									<p className="text-gray-500 dark:text-gray-400">
										You have no pending tasks
									</p>
								</div>
							)}
						</div>
					</div>
				</div>
			</div>
		</div>
	)
}

export default Schedule

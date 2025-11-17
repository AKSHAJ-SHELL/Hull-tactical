'use client'

import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
	ClockIcon,
	ChartBarIcon,
	CogIcon,
	SunIcon,
	MoonIcon,
	Battery0Icon,
	CalendarIcon,
	AdjustmentsHorizontalIcon,
	SparklesIcon,
	ExclamationTriangleIcon,
	CheckCircleIcon,
	BoltIcon
} from '@heroicons/react/24/outline'
import api from '../lib/api'

interface EnergyLevel {
	hour: number
	energy_score: number
	energy_type: 'high' | 'medium' | 'low'
	optimal_task_types: string[]
}

interface TaskComplexity {
	task_id: string
	title: string
	description: string
	complexity_score: number
	task_type: 'deep_work' | 'light_task' | 'meeting' | 'admin'
	estimated_duration: number
	requires_focus: boolean
	can_be_interrupted: boolean
	deadline?: string
	priority: 'low' | 'medium' | 'high' | 'urgent'
}

interface ScheduleOptimization {
	task_id: string
	suggested_time: string
	energy_match_score: number
	reasoning: string
	alternative_times: string[]
	productivity_impact: number
}

interface EnergyProfile {
	user_id: string
	profile_name: string
	energy_patterns: EnergyLevel[]
	work_start_time: string
	work_end_time: string
	timezone: string
	created_at: string
	updated_at: string
}

interface ProductivityMetrics {
	date: string
	total_tasks: number
	completed_tasks: number
	deep_work_hours: number
	light_task_hours: number
	meeting_hours: number
	productivity_score: number
	energy_efficiency: number
}

interface EnergySchedulingProps {
	isOpen: boolean
	onClose: () => void
}

const EnergyScheduling: React.FC<EnergySchedulingProps> = ({ isOpen, onClose }) => {
	const [energyProfile, setEnergyProfile] = useState<EnergyProfile | null>(null)
	const [tasks, setTasks] = useState<TaskComplexity[]>([])
	const [optimizations, setOptimizations] = useState<ScheduleOptimization[]>([])
	const [metrics, setMetrics] = useState<ProductivityMetrics[]>([])
	const [insights, setInsights] = useState<any>(null)
	const [isLoading, setIsLoading] = useState(false)
	const [error, setError] = useState<string | null>(null)
	const [activeTab, setActiveTab] = useState<'schedule' | 'profile' | 'metrics' | 'insights'>('schedule')
	
	// Task analysis form
	const [taskAnalysis, setTaskAnalysis] = useState({
		title: '',
		description: '',
		analysisResult: null as any
	})

	useEffect(() => {
		if (isOpen) {
			fetchEnergyProfile()
			fetchTasks()
			fetchMetrics()
			fetchInsights()
		}
	}, [isOpen])

	const fetchEnergyProfile = async () => {
		try {
			const response = await api.get('/energy-scheduling/energy-profile')
			setEnergyProfile(response.data)
		} catch (err) {
			console.error('Error fetching energy profile:', err)
			setError('Failed to fetch energy profile')
		}
	}

	const fetchTasks = async () => {
		try {
			const response = await api.get('/energy-scheduling/tasks')
			setTasks(response.data)
		} catch (err) {
			console.error('Error fetching tasks:', err)
		}
	}

	const fetchMetrics = async () => {
		try {
			const response = await api.get('/energy-scheduling/productivity-metrics')
			setMetrics(response.data)
		} catch (err) {
			console.error('Error fetching metrics:', err)
		}
	}

	const fetchInsights = async () => {
		try {
			const response = await api.get('/energy-scheduling/energy-insights')
			setInsights(response.data)
		} catch (err) {
			console.error('Error fetching insights:', err)
		}
	}

	const optimizeSchedule = async () => {
		if (tasks.length === 0) {
			setError('No tasks available for optimization')
			return
		}

		setIsLoading(true)
		setError(null)

		try {
			const response = await api.post('/energy-scheduling/optimize-schedule', tasks)
			setOptimizations(response.data)
		} catch (err) {
			console.error('Error optimizing schedule:', err)
			setError('Failed to optimize schedule')
		} finally {
			setIsLoading(false)
		}
	}

	const analyzeTask = async () => {
		if (!taskAnalysis.title || !taskAnalysis.description) {
			setError('Please provide both title and description')
			return
		}

		setIsLoading(true)
		setError(null)

		try {
			const response = await api.post('/energy-scheduling/analyze-task-complexity', null, {
				params: {
					title: taskAnalysis.title,
					description: taskAnalysis.description
				}
			})
			setTaskAnalysis(prev => ({ ...prev, analysisResult: response.data }))
		} catch (err) {
			console.error('Error analyzing task:', err)
			setError('Failed to analyze task complexity')
		} finally {
			setIsLoading(false)
		}
	}

	const getEnergyColor = (energyType: string) => {
		switch (energyType) {
			case 'high': return 'text-green-600 bg-green-100'
			case 'medium': return 'text-yellow-600 bg-yellow-100'
			case 'low': return 'text-red-600 bg-red-100'
			default: return 'text-gray-600 bg-gray-100'
		}
	}

	const getTaskTypeColor = (taskType: string) => {
		switch (taskType) {
			case 'deep_work': return 'text-purple-600 bg-purple-100'
			case 'meeting': return 'text-blue-600 bg-blue-100'
			case 'light_task': return 'text-green-600 bg-green-100'
			case 'admin': return 'text-gray-600 bg-gray-100'
			default: return 'text-gray-600 bg-gray-100'
		}
	}

	const getPriorityColor = (priority: string) => {
		switch (priority) {
			case 'urgent': return 'text-red-600 bg-red-100'
			case 'high': return 'text-orange-600 bg-orange-100'
			case 'medium': return 'text-yellow-600 bg-yellow-100'
			case 'low': return 'text-green-600 bg-green-100'
			default: return 'text-gray-600 bg-gray-100'
		}
	}

	const formatTime = (hour: number) => {
		const period = hour >= 12 ? 'PM' : 'AM'
		const displayHour = hour > 12 ? hour - 12 : hour === 0 ? 12 : hour
		return `${displayHour}:00 ${period}`
	}

	return (
		<AnimatePresence>
			{isOpen && (
				<motion.div
					initial={{ opacity: 0 }}
					animate={{ opacity: 1 }}
					exit={{ opacity: 0 }}
					className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-50"
					onClick={onClose}
				>
					<motion.div
						initial={{ scale: 0.9, opacity: 0 }}
						animate={{ scale: 1, opacity: 1 }}
						exit={{ scale: 0.9, opacity: 0 }}
						className="w-full h-full max-w-7xl mx-auto bg-white rounded-xl shadow-2xl overflow-hidden"
						onClick={(e) => e.stopPropagation()}
					>
						<div className="h-full overflow-y-auto">
							<div className="min-h-screen bg-gradient-to-br from-yellow-50 via-white to-orange-50 p-6">
								{/* Header */}
								<div className="mb-8">
									<div className="flex items-center space-x-3 mb-2">
										<div className="p-2 bg-gradient-to-r from-yellow-500 to-orange-600 rounded-lg">
											{/* icon fallback to emoji if icon import is not defined */}
											<span className="h-6 w-6 flex items-center justify-center text-white text-xl">⚡️</span>
										</div>
										<h1 className="text-3xl font-bold text-gray-900">Energy-Aware Scheduling</h1>
									</div>
									<p className="text-gray-600">
										Optimize your schedule based on natural energy patterns and task complexity
									</p>
								</div>

								{/* Error Message */}
								{error && (
									<motion.div
										initial={{ opacity: 0, y: -20 }}
										animate={{ opacity: 1, y: 0 }}
										className="mb-6 p-4 bg-red-100 border border-red-400 text-red-700 rounded-lg"
									>
										<div className="flex items-center">
											<ExclamationTriangleIcon className="h-5 w-5 mr-2" />
											{error}
										</div>
									</motion.div>
								)}

								{/* Tabs */}
								<div className="mb-8">
									<div className="flex space-x-1 bg-gray-100 p-1 rounded-lg">
										{[
											{ id: 'schedule', label: 'Schedule Optimization', icon: CalendarIcon },
											{ id: 'profile', label: 'Energy Profile', icon: Battery0Icon },
											{ id: 'metrics', label: 'Productivity Metrics', icon: ChartBarIcon },
											{ id: 'insights', label: 'Insights', icon: SparklesIcon }
										].map((tab) => (
											<button
												key={tab.id}
												onClick={() => setActiveTab(tab.id as any)}
												className={`flex items-center space-x-2 px-4 py-2 rounded-md transition-all ${
													activeTab === tab.id
														? 'bg-white text-orange-600 shadow-sm'
														: 'text-gray-600 hover:text-gray-900'
												}`}
											>
												<tab.icon className="h-4 w-4" />
												<span>{tab.label}</span>
											</button>
										))}
									</div>
								</div>

								{/* Tab Content */}
								<AnimatePresence mode="wait">
									{activeTab === 'schedule' && (
										<motion.div
											key="schedule"
											initial={{ opacity: 0, x: 20 }}
											animate={{ opacity: 1, x: 0 }}
											exit={{ opacity: 0, x: -20 }}
											className="space-y-6"
										>
											{/* Task Analysis */}
											<div className="bg-white rounded-xl shadow-lg p-6">
												<h2 className="text-xl font-semibold text-gray-900 mb-6">Analyze Task Complexity</h2>
												
												<div className="grid grid-cols-1 md:grid-cols-2 gap-6">
													<div>
														<label className="block text-sm font-medium text-gray-700 mb-2">
															Task Title
														</label>
														<input
															type="text"
															value={taskAnalysis.title}
															onChange={(e) => setTaskAnalysis(prev => ({ ...prev, title: e.target.value }))}
															className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
															placeholder="Enter task title"
														/>
													</div>

													<div>
														<label className="block text-sm font-medium text-gray-700 mb-2">
															Task Description
														</label>
														<textarea
															value={taskAnalysis.description}
															onChange={(e) => setTaskAnalysis(prev => ({ ...prev, description: e.target.value }))}
															rows={3}
															className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
															placeholder="Describe the task in detail"
														/>
													</div>
												</div>

												<div className="mt-6">
													<button
														onClick={analyzeTask}
														disabled={isLoading}
														className="bg-gradient-to-r from-orange-600 to-yellow-600 text-white py-3 px-6 rounded-lg font-medium hover:from-orange-700 hover:to-yellow-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
													>
														{isLoading ? (
															<div className="flex items-center justify-center">
																<div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white mr-2"></div>
																Analyzing...
															</div>
														) : (
															<div className="flex items-center justify-center">
																<AdjustmentsHorizontalIcon className="h-5 w-5 mr-2" />
																Analyze Task
															</div>
														)}
													</button>
												</div>

												{/* Analysis Results */}
												{taskAnalysis.analysisResult && (
													<motion.div
														initial={{ opacity: 0, y: 20 }}
														animate={{ opacity: 1, y: 0 }}
														className="mt-6 p-4 bg-gray-50 rounded-lg"
													>
														<h3 className="text-lg font-semibold text-gray-900 mb-4">Analysis Results</h3>
														<div className="grid grid-cols-1 md:grid-cols-3 gap-4">
															<div className="text-center">
																<div className="text-2xl font-bold text-orange-600">
																	{Math.round(taskAnalysis.analysisResult.complexity_score * 100)}%
																</div>
																<div className="text-sm text-gray-500">Complexity Score</div>
															</div>
															<div className="text-center">
																<div className="text-lg font-semibold text-blue-600">
																	{taskAnalysis.analysisResult.task_type.replace('_', ' ')}
																</div>
																<div className="text-sm text-gray-500">Task Type</div>
															</div>
															<div className="text-center">
																<div className="text-lg font-semibold text-green-600">
																	{taskAnalysis.analysisResult.estimated_duration} min
																</div>
																<div className="text-sm text-gray-500">Est. Duration</div>
															</div>
														</div>
													</motion.div>
												)}
											</div>

											{/* Schedule Optimization */}
											<div className="bg-white rounded-xl shadow-lg p-6">
												<div className="flex items-center justify-between mb-6">
													<h2 className="text-xl font-semibold text-gray-900">Schedule Optimization</h2>
													<button
														onClick={optimizeSchedule}
														disabled={isLoading}
														className="bg-gradient-to-r from-yellow-600 to-orange-600 text-white py-2 px-4 rounded-lg font-medium hover:from-yellow-700 hover:to-orange-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
													>
														{isLoading ? (
															<div className="flex items-center">
																<div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
																Optimizing...
															</div>
														) : (
															<div className="flex items-center">
																<SparklesIcon className="h-4 w-4 mr-2" />
																Optimize Schedule
															</div>
														)}
													</button>
												</div>

												{/* Optimizations */}
												{optimizations.length > 0 && (
													<div className="space-y-4">
														{optimizations.map((optimization, index) => {
															const task = tasks.find(t => t.task_id === optimization.task_id)
															return (
																<motion.div
																	key={optimization.task_id}
																	initial={{ opacity: 0, y: 20 }}
																	animate={{ opacity: 1, y: 0 }}
																	transition={{ delay: index * 0.1 }}
																	className="p-4 bg-gradient-to-r from-yellow-50 to-orange-50 rounded-lg border border-yellow-200"
																>
																	<div className="flex items-start justify-between mb-3">
																		<div>
																			<h3 className="text-lg font-semibold text-gray-900">
																				{task?.title || 'Unknown Task'}
																			</h3>
																			<p className="text-gray-600">{task?.description}</p>
																		</div>
																		<div className="text-right">
																			<div className="text-2xl font-bold text-orange-600">
																				{Math.round(optimization.energy_match_score * 100)}%
																			</div>
																			<div className="text-sm text-gray-500">Energy Match</div>
																		</div>
																	</div>

																	<div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-3">
																		<div>
																			<div className="text-sm text-gray-600">Suggested Time</div>
																			<div className="font-semibold text-gray-900">
																				{new Date(optimization.suggested_time).toLocaleString()}
																			</div>
																		</div>
																		<div>
																			<div className="text-sm text-gray-600">Productivity Impact</div>
																			<div className="font-semibold text-green-600">
																				{Math.round(optimization.productivity_impact * 100)}%
																			</div>
																		</div>
																		<div>
																			<div className="text-sm text-gray-600">Task Type</div>
																			<span className={`px-2 py-1 rounded-full text-xs ${getTaskTypeColor(task?.task_type || '')}`}>
																				{task?.task_type?.replace('_', ' ') || 'Unknown'}
																			</span>
																		</div>
																	</div>

																	<div className="mb-3">
																		<div className="text-sm text-gray-600 mb-1">Reasoning</div>
																		<p className="text-gray-700">{optimization.reasoning}</p>
																	</div>

																	{optimization.alternative_times.length > 0 && (
																		<div>
																			<div className="text-sm text-gray-600 mb-1">Alternative Times</div>
																			<div className="flex flex-wrap gap-2">
																				{optimization.alternative_times.map((time, idx) => (
																					<span
																						key={idx}
																						className="px-2 py-1 bg-gray-100 text-gray-700 rounded text-sm"
																					>
																						{new Date(time).toLocaleString()}
																					</span>
																				))}
																			</div>
																		</div>
																	)}
																</motion.div>
															)
														})}
													</div>
												)}
											</div>
										</motion.div>
									)}

									{activeTab === 'profile' && (
										<motion.div
											key="profile"
											initial={{ opacity: 0, x: 20 }}
											animate={{ opacity: 1, x: 0 }}
											exit={{ opacity: 0, x: -20 }}
											className="space-y-6"
										>
											{energyProfile && (
												<div className="bg-white rounded-xl shadow-lg p-6">
													<h2 className="text-xl font-semibold text-gray-900 mb-6">Energy Profile</h2>
													
													<div className="mb-6">
														<h3 className="text-lg font-medium text-gray-900 mb-4">Daily Energy Pattern</h3>
														<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
															{energyProfile.energy_patterns.map((pattern) => (
																<div
																	key={pattern.hour}
																	className="p-4 bg-gray-50 rounded-lg"
																>
																	<div className="flex items-center justify-between mb-2">
																		<div className="font-semibold text-gray-900">
																			{formatTime(pattern.hour)}
																		</div>
																		<span className={`px-2 py-1 rounded-full text-xs ${getEnergyColor(pattern.energy_type)}`}>
																			{pattern.energy_type}
																		</span>
																	</div>
																	
																	<div className="mb-2">
																		<div className="flex items-center justify-between text-sm text-gray-600 mb-1">
																			<span>Energy Level</span>
																			<span>{Math.round(pattern.energy_score * 100)}%</span>
																		</div>
																		<div className="w-full bg-gray-200 rounded-full h-2">
																			<div
																				className={`h-2 rounded-full ${
																					pattern.energy_type === 'high' ? 'bg-green-500' :
																					pattern.energy_type === 'medium' ? 'bg-yellow-500' : 'bg-red-500'
																				}`}
																				style={{ width: `${pattern.energy_score * 100}%` }}
																			></div>
																		</div>
																	</div>

																	<div>
																		<div className="text-sm text-gray-600 mb-1">Optimal Tasks</div>
																		<div className="flex flex-wrap gap-1">
																			{pattern.optimal_task_types.map((type) => (
																<span
																	key={type}
																	className="px-2 py-1 bg-blue-100 text-blue-800 rounded text-xs"
																>
																	{type.replace('_', ' ')}
																</span>
																			))}
																		</div>
																	</div>
																</div>
															))}
														</div>
													</div>
												</div>
											)}
										</motion.div>
									)}

									{activeTab === 'metrics' && (
										<motion.div
											key="metrics"
											initial={{ opacity: 0, x: 20 }}
											animate={{ opacity: 1, x: 0 }}
											exit={{ opacity: 0, x: -20 }}
											className="space-y-6"
										>
											<div className="bg-white rounded-xl shadow-lg p-6">
												<h2 className="text-xl font-semibold text-gray-900 mb-6">Productivity Metrics</h2>
												
												<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
													<div className="text-center">
														<div className="p-3 bg-blue-100 rounded-lg w-fit mx-auto mb-2">
															<ChartBarIcon className="h-6 w-6 text-blue-600" />
														</div>
														<div className="text-2xl font-bold text-gray-900">
															{metrics.reduce((sum, m) => sum + m.total_tasks, 0)}
														</div>
														<div className="text-sm text-gray-500">Total Tasks</div>
													</div>

													<div className="text-center">
														<div className="p-3 bg-green-100 rounded-lg w-fit mx-auto mb-2">
															<CheckCircleIcon className="h-6 w-6 text-green-600" />
														</div>
														<div className="text-2xl font-bold text-gray-900">
															{metrics.reduce((sum, m) => sum + m.completed_tasks, 0)}
														</div>
														<div className="text-sm text-gray-500">Completed</div>
													</div>

													<div className="text-center">
														<div className="p-3 bg-purple-100 rounded-lg w-fit mx-auto mb-2">
															<BoltIcon className="h-6 w-6 text-purple-600" />
														</div>
														<div className="text-2xl font-bold text-gray-900">
															{Math.round(metrics.reduce((sum, m) => sum + m.deep_work_hours, 0))}h
														</div>
														<div className="text-sm text-gray-500">Deep Work</div>
													</div>

													<div className="text-center">
														<div className="p-3 bg-orange-100 rounded-lg w-fit mx-auto mb-2">
															<Battery0Icon className="h-6 w-6 text-orange-600" />
														</div>
														<div className="text-2xl font-bold text-gray-900">
															{metrics.length > 0
																? Math.round(metrics.reduce((sum, m) => sum + m.energy_efficiency, 0) / metrics.length * 100)
																: 0
															}%
														</div>
														<div className="text-sm text-gray-500">Energy Efficiency</div>
													</div>
												</div>

												<div className="overflow-x-auto">
													<table className="w-full">
														<thead className="bg-gray-50">
															<tr>
																<th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
																	Date
																</th>
																<th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
																	Tasks
																</th>
																<th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
																	Deep Work
																</th>
																<th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
																	Productivity
																</th>
																<th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
																	Energy Efficiency
																</th>
															</tr>
														</thead>
														<tbody className="bg-white divide-y divide-gray-200">
															{metrics.map((metric) => (
																<tr key={metric.date}>
																	<td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
																		{new Date(metric.date).toLocaleDateString()}
																	</td>
																	<td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
																		{metric.completed_tasks}/{metric.total_tasks}
																	</td>
																	<td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
																		{metric.deep_work_hours}h
																	</td>
																	<td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
																		{Math.round(metric.productivity_score * 100)}%
																	</td>
																	<td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
																		{Math.round(metric.energy_efficiency * 100)}%
																	</td>
																</tr>
															))}
														</tbody>
													</table>
												</div>
											</div>
										</motion.div>
									)}

									{activeTab === 'insights' && (
										<motion.div
											key="insights"
											initial={{ opacity: 0, x: 20 }}
											animate={{ opacity: 1, x: 0 }}
											exit={{ opacity: 0, x: -20 }}
											className="space-y-6"
										>
											{insights && (
												<div className="bg-white rounded-xl shadow-lg p-6">
													<h2 className="text-xl font-semibold text-gray-900 mb-6">Energy Insights & Recommendations</h2>
													
													<div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
														<div className="p-4 bg-green-50 rounded-lg">
															<h3 className="text-lg font-semibold text-green-800 mb-3">Peak Energy Hours</h3>
															<div className="space-y-2">
																{insights.peak_energy_hours.map((hour: number) => (
																	<div key={hour} className="flex items-center">
																		<SunIcon className="h-4 w-4 text-green-600 mr-2" />
																		<span className="text-green-700">{formatTime(hour)}</span>
																	</div>
																))}
															</div>
														</div>

														<div className="p-4 bg-red-50 rounded-lg">
															<h3 className="text-lg font-semibold text-red-800 mb-3">Low Energy Hours</h3>
															<div className="space-y-2">
																{insights.low_energy_hours.map((hour: number) => (
																	<div key={hour} className="flex items-center">
																		<MoonIcon className="h-4 w-4 text-red-600 mr-2" />
																		<span className="text-red-700">{formatTime(hour)}</span>
																	</div>
																))}
															</div>
														</div>
													</div>

													<div className="mb-6">
														<h3 className="text-lg font-semibold text-gray-900 mb-4">Optimal Time Windows</h3>
														<div className="grid grid-cols-1 md:grid-cols-3 gap-4">
															<div className="p-4 bg-purple-50 rounded-lg">
																<h4 className="font-semibold text-purple-800 mb-2">Deep Work</h4>
																<p className="text-purple-700">{insights.optimal_deep_work_window}</p>
															</div>
															<div className="p-4 bg-blue-50 rounded-lg">
																<h4 className="font-semibold text-blue-800 mb-2">Meetings</h4>
																<p className="text-blue-700">{insights.optimal_meeting_window}</p>
															</div>
															<div className="p-4 bg-gray-50 rounded-lg">
																<h4 className="font-semibold text-gray-800 mb-2">Admin Tasks</h4>
																<p className="text-gray-700">{insights.optimal_admin_window}</p>
															</div>
														</div>
													</div>

													<div>
														<h3 className="text-lg font-semibold text-gray-900 mb-4">Recommendations</h3>
														<div className="space-y-3">
															{insights.recommendations.map((recommendation: string, index: number) => (
																<div key={index} className="flex items-start">
																	<CheckCircleIcon className="h-5 w-5 text-green-600 mr-3 mt-0.5 flex-shrink-0" />
																	<p className="text-gray-700">{recommendation}</p>
																</div>
															))}
														</div>
													</div>
												</div>
											)}
										</motion.div>
									)}
								</AnimatePresence>
							</div>
						</div>
					</motion.div>
				</motion.div>
			)}
		</AnimatePresence>
	)
}

export default EnergyScheduling

'use client'

import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
	ChartBarIcon,
	CheckCircleIcon,
	ExclamationTriangleIcon,
	CalendarIcon,
	AcademicCapIcon,
	ArrowPathIcon,
	UserPlusIcon,
	UsersIcon,
	ClockIcon,
	GlobeAltIcon,
	StarIcon
} from '@heroicons/react/24/outline'
import { toast } from '../utils/toast'
import api from '../lib/api'

interface TeamMember {
	id: string
	name: string
	email: string
	role: string
	skills: string[]
	workload: number
	availability: 'available' | 'busy' | 'unavailable'
	timezone: string
	preferred_working_hours: { start: string; end: string }
	performance_score: number
	last_active: string
	projects: string[]
}

interface DelegationSuggestion {
	task_id: string
	suggested_member: TeamMember
	confidence_score: number
	reasoning: string
	estimated_completion_time: string
	workload_impact: number
	skill_match_score: number
	availability_score: number
}

interface DelegationRequest {
	task_id: string
	task_title: string
	task_description: string
	required_skills: string[]
	priority: 'low' | 'medium' | 'high' | 'urgent'
	estimated_duration: number
	deadline?: string
	preferred_timezone?: string
	exclude_members?: string[]
}

interface DelegationHistory {
	id: string
	task_id: string
	delegated_to: string
	delegated_by: string
	delegated_at: string
	status: 'pending' | 'accepted' | 'rejected' | 'completed'
	feedback?: string
	completion_time?: string
}

interface SmartDelegationProps {
	isOpen: boolean
	onClose: () => void
}

const SmartDelegation: React.FC<SmartDelegationProps> = ({ isOpen, onClose }) => {
	const [teamMembers, setTeamMembers] = useState<TeamMember[]>([])
	const [suggestions, setSuggestions] = useState<DelegationSuggestion[]>([])
	const [delegationHistory, setDelegationHistory] = useState<DelegationHistory[]>([])
	const [analytics, setAnalytics] = useState<any>(null)
	const [isLoading, setIsLoading] = useState(false)
	const [error, setError] = useState<string | null>(null)
	const [activeTab, setActiveTab] = useState<'suggest' | 'team' | 'history' | 'analytics'>('suggest')
	
	// Delegation form state
	const [delegationForm, setDelegationForm] = useState<DelegationRequest>({
		task_id: '',
		task_title: '',
		task_description: '',
		required_skills: [],
		priority: 'medium',
		estimated_duration: 1,
		deadline: '',
		preferred_timezone: '',
		exclude_members: []
	})
	
	const [newSkill, setNewSkill] = useState('')
	const [showSuggestions, setShowSuggestions] = useState(false)

	useEffect(() => {
		fetchTeamMembers()
		fetchDelegationHistory()
		fetchAnalytics()
	}, [])

	const fetchTeamMembers = async () => {
		try {
			const response = await api.get('/smart-delegation/team-members')
			setTeamMembers(response.data)
		} catch (err) {
			console.error('Error fetching team members:', err)
			setError('Failed to fetch team members')
		}
	}

	const fetchDelegationHistory = async () => {
		try {
			const response = await api.get('/smart-delegation/delegation-history')
			setDelegationHistory(response.data)
		} catch (err) {
			console.error('Error fetching delegation history:', err)
		}
	}

	const fetchAnalytics = async () => {
		try {
			const response = await api.get('/smart-delegation/analytics/delegation-stats')
			setAnalytics(response.data)
		} catch (err) {
			console.error('Error fetching analytics:', err)
		}
	}

	const generateSuggestions = async () => {
		if (!delegationForm.task_title || !delegationForm.task_description) {
			setError('Please fill in task title and description')
			return
		}

		setIsLoading(true)
		setError(null)

		try {
			const requestData = {
				...delegationForm,
				task_id: `task_${Date.now()}`,
				deadline: delegationForm.deadline || undefined,
				preferred_timezone: delegationForm.preferred_timezone || undefined,
				exclude_members: delegationForm.exclude_members?.length ? delegationForm.exclude_members : undefined
			}

			const response = await api.post('/smart-delegation/suggest-delegation', requestData)
			setSuggestions(response.data)
			setShowSuggestions(true)
		} catch (err) {
			console.error('Error generating suggestions:', err)
			setError('Failed to generate delegation suggestions')
		} finally {
			setIsLoading(false)
		}
	}

	const delegateTask = async (memberId: string) => {
		try {
			const response = await api.post('/smart-delegation/delegate-task', null, {
				params: {
					task_id: delegationForm.task_id,
					member_id: memberId,
					delegated_by: 'current_user'
				}
			})

			alert(response.data.message)
			fetchDelegationHistory()
			fetchAnalytics()
			setShowSuggestions(false)
			
			// Reset form
			setDelegationForm({
				task_id: '',
				task_title: '',
				task_description: '',
				required_skills: [],
				priority: 'medium',
				estimated_duration: 1,
				deadline: '',
				preferred_timezone: '',
				exclude_members: []
			})
		} catch (err) {
			console.error('Error delegating task:', err)
			setError('Failed to delegate task')
		}
	}

	const addSkill = () => {
		if (newSkill.trim() && !delegationForm.required_skills.includes(newSkill.trim())) {
			setDelegationForm(prev => ({
				...prev,
				required_skills: [...prev.required_skills, newSkill.trim()]
			}))
			setNewSkill('')
		}
	}

	const removeSkill = (skill: string) => {
		setDelegationForm(prev => ({
			...prev,
			required_skills: prev.required_skills.filter(s => s !== skill)
		}))
	}

	const toggleExcludeMember = (memberId: string) => {
		setDelegationForm(prev => ({
			...prev,
			exclude_members: prev.exclude_members?.includes(memberId)
				? prev.exclude_members.filter(id => id !== memberId)
				: [...(prev.exclude_members || []), memberId]
		}))
	}

	const getAvailabilityColor = (availability: string) => {
		switch (availability) {
			case 'available': return 'text-green-600 bg-green-100'
			case 'busy': return 'text-yellow-600 bg-yellow-100'
			case 'unavailable': return 'text-red-600 bg-red-100'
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

	const getStatusColor = (status: string) => {
		switch (status) {
			case 'completed': return 'text-green-600 bg-green-100'
			case 'accepted': return 'text-blue-600 bg-blue-100'
			case 'pending': return 'text-yellow-600 bg-yellow-100'
			case 'rejected': return 'text-red-600 bg-red-100'
			default: return 'text-gray-600 bg-gray-100'
		}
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
							<div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 p-6">
				{/* Header */}
				<div className="mb-8">
					<div className="flex items-center space-x-3 mb-2">
						<div className="p-2 bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg">
							<UsersIcon className="h-6 w-6 text-white" />
						</div>
						<h1 className="text-3xl font-bold text-gray-900">Smart Delegation</h1>
					</div>
					<p className="text-gray-600">AI-powered task delegation with intelligent team member suggestions</p>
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
							{ id: 'suggest', label: 'Suggest Delegation', icon: UserPlusIcon },
							{ id: 'team', label: 'Team Members', icon: UsersIcon },
							{ id: 'history', label: 'Delegation History', icon: ClockIcon },
							{ id: 'analytics', label: 'Analytics', icon: ChartBarIcon }
						].map((tab) => (
							<button
								key={tab.id}
								onClick={() => setActiveTab(tab.id as any)}
								className={`flex items-center space-x-2 px-4 py-2 rounded-md transition-all ${
									activeTab === tab.id
										? 'bg-white text-blue-600 shadow-sm'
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
					{activeTab === 'suggest' && (
						<motion.div
							key="suggest"
							initial={{ opacity: 0, x: 20 }}
							animate={{ opacity: 1, x: 0 }}
							exit={{ opacity: 0, x: -20 }}
							className="space-y-6"
						>
							{/* Delegation Form */}
							<div className="bg-white rounded-xl shadow-lg p-6">
								<h2 className="text-xl font-semibold text-gray-900 mb-6">Create Delegation Request</h2>
								
								<div className="grid grid-cols-1 md:grid-cols-2 gap-6">
									<div>
										<label className="block text-sm font-medium text-gray-700 mb-2">
											Task Title *
										</label>
										<input
											type="text"
											value={delegationForm.task_title}
											onChange={(e) => setDelegationForm(prev => ({ ...prev, task_title: e.target.value }))}
											className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
											placeholder="Enter task title"
										/>
									</div>

									<div>
										<label className="block text-sm font-medium text-gray-700 mb-2">
											Priority
										</label>
										<select
											value={delegationForm.priority}
											onChange={(e) => setDelegationForm(prev => ({ ...prev, priority: e.target.value as any }))}
											className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
										>
											<option value="low">Low</option>
											<option value="medium">Medium</option>
											<option value="high">High</option>
											<option value="urgent">Urgent</option>
										</select>
									</div>

									<div className="md:col-span-2">
										<label className="block text-sm font-medium text-gray-700 mb-2">
											Task Description *
										</label>
										<textarea
											value={delegationForm.task_description}
											onChange={(e) => setDelegationForm(prev => ({ ...prev, task_description: e.target.value }))}
											rows={3}
											className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
											placeholder="Describe the task in detail"
										/>
									</div>

									<div>
										<label className="block text-sm font-medium text-gray-700 mb-2">
											Estimated Duration (hours)
										</label>
										<input
											type="number"
											min="1"
											value={delegationForm.estimated_duration}
											onChange={(e) => setDelegationForm(prev => ({ ...prev, estimated_duration: parseInt(e.target.value) || 1 }))}
											className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
										/>
									</div>

									<div>
										<label className="block text-sm font-medium text-gray-700 mb-2">
											Deadline
										</label>
										<input
											type="datetime-local"
											value={delegationForm.deadline}
											onChange={(e) => setDelegationForm(prev => ({ ...prev, deadline: e.target.value }))}
											className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
										/>
									</div>

									<div>
										<label className="block text-sm font-medium text-gray-700 mb-2">
											Preferred Timezone
										</label>
										<select
											value={delegationForm.preferred_timezone}
											onChange={(e) => setDelegationForm(prev => ({ ...prev, preferred_timezone: e.target.value }))}
											className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
										>
											<option value="">Any timezone</option>
											<option value="America/New_York">Eastern Time</option>
											<option value="America/Los_Angeles">Pacific Time</option>
											<option value="Europe/London">London</option>
											<option value="Asia/Tokyo">Tokyo</option>
										</select>
									</div>
								</div>

								{/* Required Skills */}
								<div className="mt-6">
									<label className="block text-sm font-medium text-gray-700 mb-2">
										Required Skills
									</label>
									<div className="flex flex-wrap gap-2 mb-3">
										{delegationForm.required_skills.map((skill) => (
											<span
												key={skill}
												className="inline-flex items-center px-3 py-1 rounded-full text-sm bg-blue-100 text-blue-800"
											>
												{skill}
												<button
													onClick={() => removeSkill(skill)}
													className="ml-2 text-blue-600 hover:text-blue-800"
												>
													×
												</button>
											</span>
										))}
									</div>
									<div className="flex space-x-2">
										<input
											type="text"
											value={newSkill}
											onChange={(e) => setNewSkill(e.target.value)}
											onKeyPress={(e) => e.key === 'Enter' && addSkill()}
											className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
											placeholder="Add a skill"
										/>
										<button
											onClick={addSkill}
											className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
										>
											Add
										</button>
									</div>
								</div>

								{/* Generate Suggestions Button */}
								<div className="mt-6">
									<button
										onClick={generateSuggestions}
										disabled={isLoading}
										className="w-full bg-gradient-to-r from-blue-600 to-purple-600 text-white py-3 px-6 rounded-lg font-medium hover:from-blue-700 hover:to-purple-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
									>
										{isLoading ? (
											<div className="flex items-center justify-center">
												<div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white mr-2"></div>
												Generating Suggestions...
											</div>
										) : (
											<div className="flex items-center justify-center">
												<UserPlusIcon className="h-5 w-5 mr-2" />
												Generate Delegation Suggestions
											</div>
										)}
									</button>
								</div>
							</div>

							{/* Suggestions */}
							{showSuggestions && suggestions.length > 0 && (
								<motion.div
									initial={{ opacity: 0, y: 20 }}
									animate={{ opacity: 1, y: 0 }}
									className="space-y-4"
								>
									<h3 className="text-xl font-semibold text-gray-900">Delegation Suggestions</h3>
									{suggestions.map((suggestion, index) => (
										<motion.div
											key={suggestion.suggested_member.id}
											initial={{ opacity: 0, y: 20 }}
											animate={{ opacity: 1, y: 0 }}
											transition={{ delay: index * 0.1 }}
											className="bg-white rounded-xl shadow-lg p-6 border-l-4 border-blue-500"
										>
											<div className="flex items-start justify-between mb-4">
												<div className="flex items-center space-x-3">
													<div className="p-2 bg-blue-100 rounded-lg">
														<UsersIcon className="h-6 w-6 text-blue-600" />
													</div>
													<div>
														<h4 className="text-lg font-semibold text-gray-900">
															{suggestion.suggested_member.name}
														</h4>
														<p className="text-gray-600">{suggestion.suggested_member.role}</p>
													</div>
												</div>
												<div className="text-right">
													<div className="text-2xl font-bold text-blue-600">
														{Math.round(suggestion.confidence_score * 100)}%
													</div>
													<div className="text-sm text-gray-500">Confidence</div>
												</div>
											</div>

											<div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
												<div className="text-center">
													<div className="text-lg font-semibold text-green-600">
														{Math.round(suggestion.skill_match_score * 100)}%
													</div>
													<div className="text-sm text-gray-500">Skill Match</div>
												</div>
												<div className="text-center">
													<div className="text-lg font-semibold text-blue-600">
														{Math.round(suggestion.availability_score * 100)}%
													</div>
													<div className="text-sm text-gray-500">Availability</div>
												</div>
												<div className="text-center">
													<div className="text-lg font-semibold text-purple-600">
														{suggestion.estimated_completion_time}
													</div>
													<div className="text-sm text-gray-500">Est. Completion</div>
												</div>
											</div>

											<div className="mb-4">
												<p className="text-gray-700 mb-2">
													<strong>Reasoning:</strong> {suggestion.reasoning}
												</p>
												<div className="flex flex-wrap gap-2">
													{suggestion.suggested_member.skills.map((skill) => (
														<span
															key={skill}
															className="px-2 py-1 bg-gray-100 text-gray-700 rounded text-sm"
														>
															{skill}
														</span>
													))}
												</div>
											</div>

											<div className="flex items-center justify-between">
												<div className="flex items-center space-x-4 text-sm text-gray-600">
													<div className="flex items-center">
														<GlobeAltIcon className="h-4 w-4 mr-1" />
														{suggestion.suggested_member.timezone}
													</div>
													<div className={`px-2 py-1 rounded-full text-xs ${getAvailabilityColor(suggestion.suggested_member.availability)}`}>
														{suggestion.suggested_member.availability}
													</div>
													<div className="flex items-center">
														<StarIcon className="h-4 w-4 mr-1" />
														{Math.round(suggestion.suggested_member.performance_score * 100)}%
													</div>
												</div>
												<button
													onClick={() => delegateTask(suggestion.suggested_member.id)}
													className="bg-gradient-to-r from-green-600 to-blue-600 text-white px-6 py-2 rounded-lg font-medium hover:from-green-700 hover:to-blue-700 transition-all"
												>
													Delegate Task
												</button>
											</div>
										</motion.div>
									))}
								</motion.div>
							)}
						</motion.div>
					)}

					{activeTab === 'team' && (
						<motion.div
							key="team"
							initial={{ opacity: 0, x: 20 }}
							animate={{ opacity: 1, x: 0 }}
							exit={{ opacity: 0, x: -20 }}
							className="space-y-6"
						>
							<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
								{teamMembers.map((member) => (
									<motion.div
										key={member.id}
										initial={{ opacity: 0, y: 20 }}
										animate={{ opacity: 1, y: 0 }}
										className="bg-white rounded-xl shadow-lg p-6"
									>
										<div className="flex items-center space-x-3 mb-4">
											<div className="p-2 bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg">
												<UsersIcon className="h-6 w-6 text-white" />
											</div>
											<div>
												<h3 className="text-lg font-semibold text-gray-900">{member.name}</h3>
												<p className="text-gray-600">{member.role}</p>
											</div>
										</div>

										<div className="space-y-3">
											<div className="flex items-center justify-between">
												<span className="text-sm text-gray-600">Workload</span>
												<div className="flex items-center space-x-2">
													<div className="w-20 bg-gray-200 rounded-full h-2">
														<div
															className="bg-blue-600 h-2 rounded-full"
															style={{ width: `${member.workload * 100}%` }}
														></div>
													</div>
													<span className="text-sm font-medium">{Math.round(member.workload * 100)}%</span>
												</div>
											</div>

											<div className="flex items-center justify-between">
												<span className="text-sm text-gray-600">Performance</span>
												<div className="flex items-center space-x-2">
													<div className="w-20 bg-gray-200 rounded-full h-2">
														<div
															className="bg-green-600 h-2 rounded-full"
															style={{ width: `${member.performance_score * 100}%` }}
														></div>
													</div>
													<span className="text-sm font-medium">{Math.round(member.performance_score * 100)}%</span>
												</div>
											</div>

											<div className="flex items-center justify-between">
												<span className="text-sm text-gray-600">Availability</span>
												<span className={`px-2 py-1 rounded-full text-xs ${getAvailabilityColor(member.availability)}`}>
													{member.availability}
												</span>
											</div>

											<div className="flex items-center justify-between">
												<span className="text-sm text-gray-600">Timezone</span>
												<span className="text-sm font-medium">{member.timezone}</span>
											</div>
										</div>

										<div className="mt-4">
											<h4 className="text-sm font-medium text-gray-700 mb-2">Skills</h4>
											<div className="flex flex-wrap gap-1">
												{member.skills.slice(0, 4).map((skill) => (
													<span
														key={skill}
														className="px-2 py-1 bg-blue-100 text-blue-800 rounded text-xs"
													>
														{skill}
													</span>
												))}
												{member.skills.length > 4 && (
													<span className="px-2 py-1 bg-gray-100 text-gray-600 rounded text-xs">
														+{member.skills.length - 4} more
													</span>
												)}
											</div>
										</div>

										<div className="mt-4">
											<h4 className="text-sm font-medium text-gray-700 mb-2">Projects</h4>
											<div className="flex flex-wrap gap-1">
												{member.projects.map((project) => (
													<span
														key={project}
														className="px-2 py-1 bg-purple-100 text-purple-800 rounded text-xs"
													>
														{project}
													</span>
												))}
											</div>
										</div>
									</motion.div>
								))}
							</div>
						</motion.div>
					)}

					{activeTab === 'history' && (
						<motion.div
							key="history"
							initial={{ opacity: 0, x: 20 }}
							animate={{ opacity: 1, x: 0 }}
							exit={{ opacity: 0, x: -20 }}
							className="space-y-6"
						>
							<div className="bg-white rounded-xl shadow-lg overflow-hidden">
								<div className="px-6 py-4 bg-gray-50 border-b">
									<h2 className="text-xl font-semibold text-gray-900">Delegation History</h2>
								</div>
								<div className="overflow-x-auto">
									<table className="w-full">
										<thead className="bg-gray-50">
											<tr>
												<th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
													Task
												</th>
												<th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
													Delegated To
												</th>
												<th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
													Status
												</th>
												<th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
													Delegated At
												</th>
												<th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
													Completion
												</th>
											</tr>
										</thead>
										<tbody className="bg-white divide-y divide-gray-200">
											{delegationHistory.map((delegation) => {
												const member = teamMembers.find(m => m.id === delegation.delegated_to)
												return (
													<tr key={delegation.id}>
														<td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
															{delegation.task_id}
														</td>
														<td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
															{member?.name || 'Unknown'}
														</td>
														<td className="px-6 py-4 whitespace-nowrap">
															<span className={`px-2 py-1 rounded-full text-xs ${getStatusColor(delegation.status)}`}>
																{delegation.status}
															</span>
														</td>
														<td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
															{new Date(delegation.delegated_at).toLocaleDateString()}
														</td>
														<td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
															{delegation.completion_time
																? new Date(delegation.completion_time).toLocaleDateString()
																: '-'
															}
														</td>
													</tr>
												)
											})}
										</tbody>
									</table>
								</div>
							</div>
						</motion.div>
					)}

					{activeTab === 'analytics' && (
						<motion.div
							key="analytics"
							initial={{ opacity: 0, x: 20 }}
							animate={{ opacity: 1, x: 0 }}
							exit={{ opacity: 0, x: -20 }}
							className="space-y-6"
						>
							{analytics && (
								<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
									<div className="bg-white rounded-xl shadow-lg p-6">
										<div className="flex items-center">
											<div className="p-2 bg-blue-100 rounded-lg">
												<ChartBarIcon className="h-6 w-6 text-blue-600" />
											</div>
											<div className="ml-4">
												<p className="text-sm font-medium text-gray-600">Total Delegations</p>
												<p className="text-2xl font-semibold text-gray-900">{analytics.total_delegations}</p>
											</div>
										</div>
									</div>

									<div className="bg-white rounded-xl shadow-lg p-6">
										<div className="flex items-center">
											<div className="p-2 bg-green-100 rounded-lg">
												<CheckCircleIcon className="h-6 w-6 text-green-600" />
											</div>
											<div className="ml-4">
												<p className="text-sm font-medium text-gray-600">Success Rate</p>
												<p className="text-2xl font-semibold text-gray-900">{analytics.success_rate}%</p>
											</div>
										</div>
									</div>

									<div className="bg-white rounded-xl shadow-lg p-6">
										<div className="flex items-center">
											<div className="p-2 bg-yellow-100 rounded-lg">
												<ClockIcon className="h-6 w-6 text-yellow-600" />
											</div>
											<div className="ml-4">
												<p className="text-sm font-medium text-gray-600">Pending</p>
												<p className="text-2xl font-semibold text-gray-900">{analytics.pending_delegations}</p>
											</div>
										</div>
									</div>

									<div className="bg-white rounded-xl shadow-lg p-6">
										<div className="flex items-center">
											<div className="p-2 bg-purple-100 rounded-lg">
												<UsersIcon className="h-6 w-6 text-purple-600" />
											</div>
											<div className="ml-4">
												<p className="text-sm font-medium text-gray-600">Team Utilization</p>
												<p className="text-2xl font-semibold text-gray-900">{Math.round(analytics.team_utilization)}%</p>
											</div>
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

export default SmartDelegation

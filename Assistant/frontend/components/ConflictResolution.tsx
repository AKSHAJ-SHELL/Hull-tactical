'use client'

import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
	ExclamationTriangleIcon,
	CalendarIcon,
	ClockIcon,
	ChartBarIcon,
	PlusIcon,
	CheckCircleIcon,
	XCircleIcon,
	AdjustmentsHorizontalIcon,
	UsersIcon,
	ArrowPathIcon
} from '@heroicons/react/24/outline'
import api from '../lib/api'

interface Meeting {
	id: string
	title: string
	description: string
	start_time: string
	end_time: string
	attendees: string[]
	location?: string
	meeting_type: 'internal' | 'external' | 'client' | 'team'
	priority: 'low' | 'medium' | 'high' | 'urgent'
	organizer: string
	status: 'scheduled' | 'confirmed' | 'cancelled' | 'completed'
	recurring: boolean
	recurring_pattern?: string
}

interface Conflict {
	id: string
	conflict_type: 'overlap' | 'double_booking' | 'travel_time' | 'resource_conflict'
	meeting_ids: string[]
	severity: 'low' | 'medium' | 'high' | 'critical'
	description: string
	detected_at: string
	resolution_status: 'pending' | 'resolved' | 'ignored'
	resolution_suggestions: string[]
}

interface ResolutionSuggestion {
	id: string
	conflict_id: string
	suggestion_type: 'reschedule' | 'shorten' | 'merge' | 'cancel' | 'virtual'
	description: string
	impact_score: number
	affected_meetings: string[]
	new_times?: string[]
	reasoning: string
}

interface ScheduleBlock {
	start_time: string
	end_time: string
	block_type: 'meeting' | 'focus_time' | 'break' | 'travel'
	title: string
	description?: string
	attendees?: string[]
}

interface ConflictResolutionProps {
	isOpen: boolean
	onClose: () => void
}

const ConflictResolution: React.FC<ConflictResolutionProps> = ({ isOpen, onClose }) => {
	const [meetings, setMeetings] = useState<Meeting[]>([])
	const [conflicts, setConflicts] = useState<Conflict[]>([])
	const [suggestions, setSuggestions] = useState<ResolutionSuggestion[]>([])
	const [scheduleBlocks, setScheduleBlocks] = useState<ScheduleBlock[]>([])
	const [analytics, setAnalytics] = useState<any>(null)
	const [isLoading, setIsLoading] = useState(false)
	const [error, setError] = useState<string | null>(null)
	const [activeTab, setActiveTab] = useState<'conflicts' | 'schedule' | 'suggestions' | 'analytics'>('conflicts')
	const [selectedConflict, setSelectedConflict] = useState<string | null>(null)
	
	// New meeting form
	const [newMeeting, setNewMeeting] = useState({
		title: '',
		description: '',
		start_time: '',
		end_time: '',
		attendees: [] as string[],
		location: '',
		meeting_type: 'internal' as const,
		priority: 'medium' as const,
		organizer: 'current_user'
	})
	const [newAttendee, setNewAttendee] = useState('')

	useEffect(() => {
		if (isOpen) {
			fetchMeetings()
			fetchConflicts()
			fetchScheduleBlocks()
			fetchAnalytics()
		}
	}, [isOpen])

	const fetchMeetings = async () => {
		try {
			const response = await api.get('/conflict-resolution/meetings')
			setMeetings(response.data)
		} catch (err) {
			console.error('Error fetching meetings:', err)
			setError('Failed to fetch meetings')
		}
	}

	const fetchConflicts = async () => {
		try {
			const response = await api.get('/conflict-resolution/conflicts')
			setConflicts(response.data)
		} catch (err) {
			console.error('Error fetching conflicts:', err)
		}
	}

	const fetchScheduleBlocks = async () => {
		try {
			const response = await api.get('/conflict-resolution/schedule-blocks')
			setScheduleBlocks(response.data)
		} catch (err) {
			console.error('Error fetching schedule blocks:', err)
		}
	}

	const fetchAnalytics = async () => {
		try {
			const response = await api.get('/conflict-resolution/analytics/conflict-stats')
			setAnalytics(response.data)
		} catch (err) {
			console.error('Error fetching analytics:', err)
		}
	}

	const detectConflicts = async () => {
		setIsLoading(true)
		setError(null)

		try {
			const response = await api.post('/conflict-resolution/detect-conflicts')
			setConflicts(response.data.conflicts)
			alert(`Detected ${response.data.conflicts_detected} conflicts`)
		} catch (err) {
			console.error('Error detecting conflicts:', err)
			setError('Failed to detect conflicts')
		} finally {
			setIsLoading(false)
		}
	}

	const getResolutionSuggestions = async (conflictId: string) => {
		try {
			const response = await api.get(`/conflict-resolution/conflict/${conflictId}/suggestions`)
			setSuggestions(response.data)
			setSelectedConflict(conflictId)
			setActiveTab('suggestions')
		} catch (err) {
			console.error('Error fetching suggestions:', err)
			setError('Failed to fetch resolution suggestions')
		}
	}

	const resolveConflict = async (conflictId: string, resolutionType: string, newTimes?: string[]) => {
		try {
			const response = await api.post(`/conflict-resolution/resolve-conflict/${conflictId}`, null, {
				params: {
					resolution_type: resolutionType,
					new_times: newTimes
				}
			})

			alert(response.data.message)
			fetchConflicts()
			fetchMeetings()
			fetchScheduleBlocks()
			fetchAnalytics()
		} catch (err) {
			console.error('Error resolving conflict:', err)
			setError('Failed to resolve conflict')
		}
	}

	const addMeeting = async () => {
		if (!newMeeting.title || !newMeeting.start_time || !newMeeting.end_time) {
			setError('Please fill in all required fields')
			return
		}

		setIsLoading(true)
		setError(null)

		try {
			const response = await api.post('/conflict-resolution/add-meeting', newMeeting)
			alert(response.data.message)
			fetchMeetings()
			fetchConflicts()
			fetchScheduleBlocks()
			
			// Reset form
			setNewMeeting({
				title: '',
				description: '',
				start_time: '',
				end_time: '',
				attendees: [],
				location: '',
				meeting_type: 'internal',
				priority: 'medium',
				organizer: 'current_user'
			})
		} catch (err) {
			console.error('Error adding meeting:', err)
			setError('Failed to add meeting')
		} finally {
			setIsLoading(false)
		}
	}

	const addAttendee = () => {
		if (newAttendee.trim() && !newMeeting.attendees.includes(newAttendee.trim())) {
			setNewMeeting(prev => ({
				...prev,
				attendees: [...prev.attendees, newAttendee.trim()]
			}))
			setNewAttendee('')
		}
	}

	const removeAttendee = (attendee: string) => {
		setNewMeeting(prev => ({
			...prev,
			attendees: prev.attendees.filter(a => a !== attendee)
		}))
	}

	const getSeverityColor = (severity: string) => {
		switch (severity) {
			case 'critical': return 'text-red-600 bg-red-100'
			case 'high': return 'text-orange-600 bg-orange-100'
			case 'medium': return 'text-yellow-600 bg-yellow-100'
			case 'low': return 'text-green-600 bg-green-100'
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
			case 'scheduled': return 'text-blue-600 bg-blue-100'
			case 'confirmed': return 'text-green-600 bg-green-100'
			case 'cancelled': return 'text-red-600 bg-red-100'
			case 'completed': return 'text-gray-600 bg-gray-100'
			default: return 'text-gray-600 bg-gray-100'
		}
	}

	const formatTime = (dateString: string) => {
		return new Date(dateString).toLocaleString()
	}

	const formatTimeOnly = (dateString: string) => {
		return new Date(dateString).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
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
							<div className="min-h-screen bg-gradient-to-br from-red-50 via-white to-orange-50 p-6">
								{/* Header */}
								<div className="mb-8">
									<div className="flex items-center space-x-3 mb-2">
										<div className="p-2 bg-gradient-to-r from-red-500 to-orange-600 rounded-lg">
											<ExclamationTriangleIcon className="h-6 w-6 text-white" />
										</div>
										<h1 className="text-3xl font-bold text-gray-900">Conflict Resolution</h1>
									</div>
									<p className="text-gray-600">Detect and resolve scheduling conflicts automatically</p>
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

								{/* Action Buttons */}
								<div className="mb-8 flex space-x-4">
									<button
										onClick={detectConflicts}
										disabled={isLoading}
										className="bg-gradient-to-r from-red-600 to-orange-600 text-white py-2 px-4 rounded-lg font-medium hover:from-red-700 hover:to-orange-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
									>
										{isLoading ? (
											<div className="flex items-center">
												<div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
												Detecting...
											</div>
										) : (
											<div className="flex items-center">
												<ArrowPathIcon className="h-4 w-4 mr-2" />
												Detect Conflicts
											</div>
										)}
									</button>
								</div>

								{/* Tabs */}
								<div className="mb-8">
									<div className="flex space-x-1 bg-gray-100 p-1 rounded-lg">
										{[
											{ id: 'conflicts', label: 'Conflicts', icon: ExclamationTriangleIcon },
											{ id: 'schedule', label: 'Schedule', icon: CalendarIcon },
											{ id: 'suggestions', label: 'Suggestions', icon: AdjustmentsHorizontalIcon },
											{ id: 'analytics', label: 'Analytics', icon: ChartBarIcon }
										].map((tab) => (
											<button
												key={tab.id}
												onClick={() => setActiveTab(tab.id as any)}
												className={`flex items-center space-x-2 px-4 py-2 rounded-md transition-all ${
													activeTab === tab.id
														? 'bg-white text-red-600 shadow-sm'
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
									{activeTab === 'conflicts' && (
										<motion.div
											key="conflicts"
											initial={{ opacity: 0, x: 20 }}
											animate={{ opacity: 1, x: 0 }}
											exit={{ opacity: 0, x: -20 }}
											className="space-y-6"
										>
											{/* Add Meeting Form */}
											<div className="bg-white rounded-xl shadow-lg p-6">
												<h2 className="text-xl font-semibold text-gray-900 mb-6">Add New Meeting</h2>
												
												<div className="grid grid-cols-1 md:grid-cols-2 gap-6">
													<div>
														<label className="block text-sm font-medium text-gray-700 mb-2">
															Meeting Title *
														</label>
														<input
															type="text"
															value={newMeeting.title}
															onChange={(e) => setNewMeeting(prev => ({ ...prev, title: e.target.value }))}
															className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent"
															placeholder="Enter meeting title"
														/>
													</div>

													<div>
														<label className="block text-sm font-medium text-gray-700 mb-2">
															Priority
														</label>
														<select
															value={newMeeting.priority}
															onChange={(e) => setNewMeeting(prev => ({ ...prev, priority: e.target.value as any }))}
															className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent"
														>
															<option value="low">Low</option>
															<option value="medium">Medium</option>
															<option value="high">High</option>
															<option value="urgent">Urgent</option>
														</select>
													</div>

													<div>
														<label className="block text-sm font-medium text-gray-700 mb-2">
															Start Time *
														</label>
														<input
															type="datetime-local"
															value={newMeeting.start_time}
															onChange={(e) => setNewMeeting(prev => ({ ...prev, start_time: e.target.value }))}
															className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent"
														/>
													</div>

													<div>
														<label className="block text-sm font-medium text-gray-700 mb-2">
															End Time *
														</label>
														<input
															type="datetime-local"
															value={newMeeting.end_time}
															onChange={(e) => setNewMeeting(prev => ({ ...prev, end_time: e.target.value }))}
															className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent"
														/>
													</div>

													<div className="md:col-span-2">
														<label className="block text-sm font-medium text-gray-700 mb-2">
															Description
														</label>
														<textarea
															value={newMeeting.description}
															onChange={(e) => setNewMeeting(prev => ({ ...prev, description: e.target.value }))}
															rows={3}
															className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent"
															placeholder="Meeting description"
														/>
													</div>

													<div>
														<label className="block text-sm font-medium text-gray-700 mb-2">
															Attendees
														</label>
														<div className="flex space-x-2 mb-2">
															<input
																type="text"
																value={newAttendee}
																onChange={(e) => setNewAttendee(e.target.value)}
																onKeyPress={(e) => e.key === 'Enter' && addAttendee()}
																className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent"
																placeholder="Add attendee email"
															/>
															<button
																onClick={addAttendee}
																className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors"
															>
																Add
															</button>
														</div>
														<div className="flex flex-wrap gap-2">
															{newMeeting.attendees.map((attendee) => (
																<span
																	key={attendee}
																	className="inline-flex items-center px-3 py-1 rounded-full text-sm bg-red-100 text-red-800"
																>
																	{attendee}
																	<button
																		onClick={() => removeAttendee(attendee)}
																		className="ml-2 text-red-600 hover:text-red-800"
																	>
																		×
																	</button>
																</span>
															))}
														</div>
													</div>

													<div>
														<label className="block text-sm font-medium text-gray-700 mb-2">
															Meeting Type
														</label>
														<select
															value={newMeeting.meeting_type}
															onChange={(e) => setNewMeeting(prev => ({ ...prev, meeting_type: e.target.value as any }))}
															className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent"
														>
															<option value="internal">Internal</option>
															<option value="external">External</option>
															<option value="client">Client</option>
															<option value="team">Team</option>
														</select>
													</div>
												</div>

												<div className="mt-6">
													<button
														onClick={addMeeting}
														disabled={isLoading}
														className="w-full bg-gradient-to-r from-red-600 to-orange-600 text-white py-3 px-6 rounded-lg font-medium hover:from-red-700 hover:to-orange-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
													>
														{isLoading ? (
															<div className="flex items-center justify-center">
																<div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white mr-2"></div>
																Adding Meeting...
															</div>
														) : (
															<div className="flex items-center justify-center">
																<PlusIcon className="h-5 w-5 mr-2" />
																Add Meeting
															</div>
														)}
													</button>
												</div>
											</div>

											{/* Conflicts List */}
											<div className="bg-white rounded-xl shadow-lg p-6">
												<h2 className="text-xl font-semibold text-gray-900 mb-6">Detected Conflicts</h2>
												
												{conflicts.length === 0 ? (
													<div className="text-center py-8">
														<CheckCircleIcon className="h-12 w-12 text-green-500 mx-auto mb-4" />
														<p className="text-gray-600">No conflicts detected</p>
													</div>
												) : (
													<div className="space-y-4">
														{conflicts.map((conflict) => (
															<motion.div
																key={conflict.id}
																initial={{ opacity: 0, y: 20 }}
																animate={{ opacity: 1, y: 0 }}
																className="p-4 bg-gradient-to-r from-red-50 to-orange-50 rounded-lg border border-red-200"
															>
																<div className="flex items-start justify-between mb-3">
																	<div>
																		<h3 className="text-lg font-semibold text-gray-900">
																			{conflict.description}
																		</h3>
																		<p className="text-gray-600">
																			Detected: {formatTime(conflict.detected_at)}
																		</p>
																	</div>
																	<div className="flex space-x-2">
																		<span className={`px-2 py-1 rounded-full text-xs ${getSeverityColor(conflict.severity)}`}>
																			{conflict.severity}
																		</span>
																		<span className={`px-2 py-1 rounded-full text-xs ${
																			conflict.resolution_status === 'resolved' ? 'text-green-600 bg-green-100' :
																			conflict.resolution_status === 'pending' ? 'text-yellow-600 bg-yellow-100' :
																			'text-gray-600 bg-gray-100'
																		}`}>
																			{conflict.resolution_status}
																		</span>
																	</div>
																</div>

																<div className="mb-3">
																	<p className="text-sm text-gray-600 mb-2">Affected Meetings:</p>
																	<div className="flex flex-wrap gap-2">
																		{conflict.meeting_ids.map((meetingId) => {
																			const meeting = meetings.find(m => m.id === meetingId)
																			return (
																				<span
																					key={meetingId}
																					className="px-2 py-1 bg-blue-100 text-blue-800 rounded text-sm"
																				>
																					{meeting?.title || 'Unknown Meeting'}
																				</span>
																			)
																		})}
																	</div>
																</div>

																<div className="flex space-x-2">
																	<button
																		onClick={() => getResolutionSuggestions(conflict.id)}
																		className="bg-blue-600 text-white px-4 py-2 rounded-lg font-medium hover:bg-blue-700 transition-colors"
																	>
																		Get Suggestions
																	</button>
																	<button
																		onClick={() => resolveConflict(conflict.id, 'ignore')}
																		className="bg-gray-600 text-white px-4 py-2 rounded-lg font-medium hover:bg-gray-700 transition-colors"
																	>
																		Ignore
																	</button>
																</div>
															</motion.div>
														))}
													</div>
												)}
											</div>
										</motion.div>
									)}

									{activeTab === 'schedule' && (
										<motion.div
											key="schedule"
											initial={{ opacity: 0, x: 20 }}
											animate={{ opacity: 1, x: 0 }}
											exit={{ opacity: 0, x: -20 }}
											className="space-y-6"
										>
											<div className="bg-white rounded-xl shadow-lg p-6">
												<h2 className="text-xl font-semibold text-gray-900 mb-6">Schedule Overview</h2>
												
												<div className="space-y-4">
													{scheduleBlocks.map((block, index) => (
														<div
															key={index}
															className={`p-4 rounded-lg border-l-4 ${
																block.block_type === 'meeting' ? 'bg-blue-50 border-blue-500' :
																block.block_type === 'focus_time' ? 'bg-green-50 border-green-500' :
																block.block_type === 'break' ? 'bg-yellow-50 border-yellow-500' :
																'bg-gray-50 border-gray-500'
															}`}
														>
															<div className="flex items-center justify-between">
																<div>
																	<h3 className="text-lg font-semibold text-gray-900">
																		{block.title}
																	</h3>
																	{block.description && (
																		<p className="text-gray-600">{block.description}</p>
																	)}
																</div>
																<div className="text-right">
																	<div className="text-sm font-medium text-gray-900">
																		{formatTimeOnly(block.start_time)} - {formatTimeOnly(block.end_time)}
																	</div>
																	<span className={`px-2 py-1 rounded-full text-xs ${
																		block.block_type === 'meeting' ? 'bg-blue-100 text-blue-800' :
																		block.block_type === 'focus_time' ? 'bg-green-100 text-green-800' :
																		block.block_type === 'break' ? 'bg-yellow-100 text-yellow-800' :
																		'bg-gray-100 text-gray-800'
																	}`}>
																		{block.block_type.replace('_', ' ')}
																	</span>
																</div>
															</div>
															{block.attendees && block.attendees.length > 0 && (
																<div className="mt-2">
																	<div className="flex items-center text-sm text-gray-600">
																		<UsersIcon className="h-4 w-4 mr-1" />
																		{block.attendees.join(', ')}
																	</div>
																</div>
															)}
														</div>
													))}
												</div>
											</div>
										</motion.div>
									)}

									{activeTab === 'suggestions' && (
										<motion.div
											key="suggestions"
											initial={{ opacity: 0, x: 20 }}
											animate={{ opacity: 1, x: 0 }}
											exit={{ opacity: 0, x: -20 }}
											className="space-y-6"
										>
											<div className="bg-white rounded-xl shadow-lg p-6">
												<h2 className="text-xl font-semibold text-gray-900 mb-6">Resolution Suggestions</h2>
												
												{suggestions.length === 0 ? (
													<div className="text-center py-8">
														<AdjustmentsHorizontalIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
														<p className="text-gray-600">No suggestions available. Select a conflict to see suggestions.</p>
													</div>
												) : (
													<div className="space-y-4">
														{suggestions.map((suggestion) => (
															<motion.div
																key={suggestion.id}
																initial={{ opacity: 0, y: 20 }}
																animate={{ opacity: 1, y: 0 }}
																className="p-4 bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg border border-blue-200"
															>
																<div className="flex items-start justify-between mb-3">
																	<div>
																		<h3 className="text-lg font-semibold text-gray-900">
																			{suggestion.description}
																		</h3>
																		<p className="text-gray-600">{suggestion.reasoning}</p>
																	</div>
																	<div className="text-right">
																		<div className="text-2xl font-bold text-blue-600">
																			{Math.round(suggestion.impact_score * 100)}%
																		</div>
																		<div className="text-sm text-gray-500">Impact Score</div>
																	</div>
																</div>

																<div className="mb-3">
																	<span className={`px-2 py-1 rounded-full text-xs ${
																		suggestion.suggestion_type === 'reschedule' ? 'bg-green-100 text-green-800' :
																		suggestion.suggestion_type === 'shorten' ? 'bg-yellow-100 text-yellow-800' :
																		suggestion.suggestion_type === 'merge' ? 'bg-blue-100 text-blue-800' :
																		suggestion.suggestion_type === 'cancel' ? 'bg-red-100 text-red-800' :
																		'bg-gray-100 text-gray-800'
																	}`}>
																		{suggestion.suggestion_type}
																	</span>
																</div>

																<div className="flex space-x-2">
																	<button
																		onClick={() => resolveConflict(selectedConflict!, suggestion.suggestion_type, suggestion.new_times)}
																		className="bg-green-600 text-white px-4 py-2 rounded-lg font-medium hover:bg-green-700 transition-colors"
																	>
																		Apply Solution
																	</button>
																	<button
																		onClick={() => resolveConflict(selectedConflict!, 'ignore')}
																		className="bg-gray-600 text-white px-4 py-2 rounded-lg font-medium hover:bg-gray-700 transition-colors"
																	>
																		Dismiss
																	</button>
																</div>
															</motion.div>
														))}
													</div>
												)}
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
															<div className="p-2 bg-red-100 rounded-lg">
																<ExclamationTriangleIcon className="h-6 w-6 text-red-600" />
															</div>
															<div className="ml-4">
																<p className="text-sm font-medium text-gray-600">Total Conflicts</p>
																<p className="text-2xl font-semibold text-gray-900">{analytics.total_conflicts}</p>
															</div>
														</div>
													</div>

													<div className="bg-white rounded-xl shadow-lg p-6">
														<div className="flex items-center">
															<div className="p-2 bg-green-100 rounded-lg">
																<CheckCircleIcon className="h-6 w-6 text-green-600" />
															</div>
															<div className="ml-4">
																<p className="text-sm font-medium text-gray-600">Resolution Rate</p>
																<p className="text-2xl font-semibold text-gray-900">{Math.round(analytics.resolution_rate)}%</p>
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
																<p className="text-2xl font-semibold text-gray-900">{analytics.pending_conflicts}</p>
															</div>
														</div>
													</div>

													<div className="bg-white rounded-xl shadow-lg p-6">
														<div className="flex items-center">
															<div className="p-2 bg-blue-100 rounded-lg">
																<ChartBarIcon className="h-6 w-6 text-blue-600" />
															</div>
															<div className="ml-4">
																<p className="text-sm font-medium text-gray-600">Avg Resolution</p>
																<p className="text-2xl font-semibold text-gray-900">{analytics.average_resolution_time}</p>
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

export default ConflictResolution

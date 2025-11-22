import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
	DocumentTextIcon,
	UserGroupIcon,
	ClockIcon,
	MapPinIcon,
	SparklesIcon,
	ArrowDownTrayIcon,	
	ArrowPathIcon,
	ShareIcon,
	CheckCircleIcon,
	ExclamationTriangleIcon,
	ChatBubbleLeftRightIcon,
	XMarkIcon,
	CalendarDaysIcon
} from '@heroicons/react/24/outline'
import { toast } from '../utils/toast'
import api from '../lib/api'

interface Attendee {
	id: string
	name: string
	title: string
	company: string
	email: string
	linkedin_url?: string
	bio?: string
	recent_emails?: string[]
	meeting_history?: string[]
	preferences?: string[]
}

interface MeetingPrepPacket {
	id: string
	meeting_id: string
	title: string
	description: string
	date: string
	time: string
	duration: number
	location: string
	attendees: Attendee[]
	agenda: string[]
	key_talking_points: string[]
	background_info: string
	action_items: string[]
	documents: Array<{
		name: string
		type: string
		url: string
		summary: string
	}>
	ai_insights: {
		attendee_analysis: string
		conversation_starters: string[]
		potential_conflicts: string[]
		success_metrics: string[]
	}
	generated_at: string
}

interface MeetingPrepProps {
	isOpen: boolean
	onClose: () => void
	meetingId?: string
}

const MeetingPrepPackets: React.FC<MeetingPrepProps> = ({ isOpen, onClose, meetingId }) => {
	const [packets, setPackets] = useState<MeetingPrepPacket[]>([])
	const [selectedPacket, setSelectedPacket] = useState<MeetingPrepPacket | null>(null)
	const [isLoading, setIsLoading] = useState(false)
	const [isGenerating, setIsGenerating] = useState(false)
	const [selectedMeeting, setSelectedMeeting] = useState<string>('')

	// Mock meetings data
	const mockMeetings = [
		{
			id: 'meeting_1',
			title: 'Q4 Strategy Planning',
			date: '2024-12-15',
			time: '10:00 AM',
			attendees: ['Alice Johnson', 'Bob Smith', 'Carol Davis']
		},
		{
			id: 'meeting_2',
			title: 'Client Presentation Review',
			date: '2024-12-16',
			time: '2:00 PM',
			attendees: ['David Wilson', 'Eva Brown']
		},
		{
			id: 'meeting_3',
			title: 'Team Standup',
			date: '2024-12-17',
			time: '9:00 AM',
			attendees: ['Frank Miller', 'Grace Lee', 'Henry Taylor']
		}
	]

	useEffect(() => {
		if (isOpen) {
			loadMeetingPackets()
		}
	}, [isOpen])

	const loadMeetingPackets = async () => {
		setIsLoading(true)
		try {
			const response = await api.get('/api/v1/meeting-prep/packets')
			setPackets(response.data)
		} catch (error) {
			console.error('Error loading meeting packets:', error)
			// Generate mock data for demo
			setPackets(generateMockPackets())
		} finally {
			setIsLoading(false)
		}
	}

	const generateMockPackets = (): MeetingPrepPacket[] => {
		return [
			{
				id: 'packet_1',
				meeting_id: 'meeting_1',
				title: 'Q4 Strategy Planning',
				description: 'Quarterly strategy review and planning session',
				date: '2024-12-15',
				time: '10:00 AM',
				duration: 90,
				location: 'Conference Room A',
				attendees: [
					{
						id: 'attendee_1',
						name: 'Alice Johnson',
						title: 'VP of Product',
						company: 'TechCorp',
						email: 'alice@techcorp.com',
						linkedin_url: 'https://linkedin.com/in/alicejohnson',
						bio: 'Alice has 10+ years in product management and leads our core product strategy.',
						recent_emails: ['Q4 roadmap discussion', 'Budget allocation concerns'],
						meeting_history: ['Last met: Nov 15 - Product Review'],
						preferences: ['Prefers data-driven discussions', 'Values punctuality']
					},
					{
						id: 'attendee_2',
						name: 'Bob Smith',
						title: 'Head of Engineering',
						company: 'TechCorp',
						email: 'bob@techcorp.com',
						bio: 'Bob leads our engineering team and has been with the company for 5 years.',
						recent_emails: ['Technical debt concerns', 'Resource allocation'],
						meeting_history: ['Last met: Nov 20 - Engineering Sync'],
						preferences: ['Technical details', 'Clear timelines']
					},
					{
						id: 'attendee_3',
						name: 'Carol Davis',
						title: 'CFO',
						company: 'TechCorp',
						email: 'carol@techcorp.com',
						bio: 'Carol oversees all financial operations and strategic investments.',
						recent_emails: ['Budget approval needed', 'ROI analysis'],
						meeting_history: ['Last met: Nov 10 - Budget Review'],
						preferences: ['Financial metrics', 'ROI focus']
					}
				],
				agenda: [
					'Review Q3 performance metrics',
					'Discuss Q4 strategic initiatives',
					'Budget allocation for new projects',
					'Resource planning and team expansion',
					'Risk assessment and mitigation strategies'
				],
				key_talking_points: [
					'Q3 revenue exceeded targets by 15%',
					'New product launch scheduled for Q4',
					'Engineering team expansion needed',
					'Market competition analysis required'
				],
				background_info: 'This is a critical quarterly planning meeting. The team has been performing well, but there are concerns about scaling the engineering team and managing increased competition in the market.',
				action_items: [
					'Finalize Q4 budget allocation',
					'Schedule follow-up meeting for resource planning',
					'Prepare competitive analysis report',
					'Review and approve new hire requisitions'
				],
				documents: [
					{
						name: 'Q3 Performance Report',
						type: 'PDF',
						url: '/documents/q3-report.pdf',
						summary: 'Comprehensive analysis of Q3 financial and operational performance'
					},
					{
						name: 'Q4 Strategic Initiatives',
						type: 'DOCX',
						url: '/documents/q4-initiatives.docx',
						summary: 'Proposed strategic initiatives and resource requirements for Q4'
					}
				],
				ai_insights: {
					attendee_analysis: 'Alice is data-driven and will want concrete metrics. Bob focuses on technical feasibility. Carol will prioritize ROI and budget constraints.',
					conversation_starters: [
						'How do you see our Q3 performance impacting Q4 strategy?',
						'What are the biggest technical challenges we need to address?',
						'What budget adjustments are needed for our growth plans?'
					],
					potential_conflicts: [
						'Budget constraints vs. engineering team expansion needs',
						'Timeline pressure vs. quality requirements'
					],
					success_metrics: [
						'Clear Q4 budget allocation',
						'Agreed-upon hiring timeline',
						'Defined success criteria for new initiatives'
					]
				},
				generated_at: '2024-12-14T09:00:00Z'
			}
		]
	}

	const generatePacket = async () => {
		if (!selectedMeeting) {
			toast.error('Please select a meeting first')
			return
		}

		setIsGenerating(true)
		try {
			const response = await api.post('/api/v1/meeting-prep/generate', {
				meeting_id: selectedMeeting
			})
			
			toast.success('Meeting prep packet generated successfully!')
			loadMeetingPackets()
		} catch (error) {
			console.error('Error generating packet:', error)
			toast.error('Failed to generate meeting prep packet')
		} finally {
			setIsGenerating(false)
		}
	}

	const downloadPacket = (packet: MeetingPrepPacket) => {
		// In a real implementation, this would generate and download a PDF
		toast.success(`Downloading ${packet.title} prep packet...`)
	}

	const sharePacket = (packet: MeetingPrepPacket) => {
		// In a real implementation, this would share via email or link
		toast.success(`Sharing ${packet.title} prep packet...`)
	}

	const formatDate = (dateString: string) => {
		return new Date(dateString).toLocaleDateString('en-US', {
			weekday: 'long',
			year: 'numeric',
			month: 'long',
			day: 'numeric'
		})
	}

	const formatTime = (timeString: string) => {
		return new Date(`2000-01-01T${timeString}`).toLocaleTimeString('en-US', {
			hour: 'numeric',
			minute: '2-digit',
			hour12: true
		})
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
						<div className="w-10 h-10 bg-gradient-to-r from-purple-500 to-pink-600 rounded-xl flex items-center justify-center">
							<DocumentTextIcon className="w-6 h-6 text-white" />
						</div>
						<div>
							<h2 className="text-xl font-bold text-gray-900 dark:text-white">
								Meeting Prep Packets
							</h2>
							<p className="text-sm text-gray-500 dark:text-gray-400">
								AI-generated briefing documents for your meetings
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
					{!selectedPacket ? (
						<div className="space-y-6">
							{/* Generate New Packet */}
							<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-6">
								<h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
									Generate New Prep Packet
								</h3>
								<div className="grid grid-cols-1 md:grid-cols-2 gap-4">
									<div>
										<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
											Select Meeting
										</label>
										<select
											value={selectedMeeting}
											onChange={(e) => setSelectedMeeting(e.target.value)}
											className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-purple-500 focus:border-transparent"
										>
											<option value="">Choose a meeting...</option>
											{mockMeetings.map(meeting => (
												<option key={meeting.id} value={meeting.id}>
													{meeting.title} - {meeting.date} {meeting.time}
												</option>
											))}
										</select>
									</div>
									<div className="flex items-end">
										<button
											onClick={generatePacket}
											disabled={!selectedMeeting || isGenerating}
											className="w-full py-3 px-4 bg-gradient-to-r from-purple-500 to-pink-600 hover:from-purple-600 hover:to-pink-700 disabled:from-gray-300 disabled:to-gray-400 disabled:cursor-not-allowed text-white font-medium rounded-lg transition-all duration-200 shadow-lg hover:shadow-xl"
										>
											{isGenerating ? (
												<div className="flex items-center justify-center">
													<ArrowPathIcon className="w-5 h-5 animate-spin mr-2" />
													Generating...
												</div>
											) : (
												<div className="flex items-center justify-center">
													<SparklesIcon className="w-5 h-5 mr-2" />
													Generate Packet
												</div>
											)}
										</button>
									</div>
								</div>
							</div>

							{/* Existing Packets */}
							<div>
								<h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
									Existing Prep Packets
								</h3>
								{isLoading ? (
									<div className="flex items-center justify-center py-12">
										<ArrowPathIcon className="w-8 h-8 animate-spin text-purple-500 mr-4" />
										<p className="text-lg text-gray-600 dark:text-gray-300">Loading packets...</p>
									</div>
								) : packets.length > 0 ? (
									<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
										{packets.map((packet) => (
											<motion.div
												key={packet.id}
												initial={{ opacity: 0, y: 20 }}
												animate={{ opacity: 1, y: 0 }}
												className="bg-white dark:bg-gray-700 rounded-xl p-6 border border-gray-200 dark:border-gray-600 hover:shadow-lg transition-shadow cursor-pointer"
												onClick={() => setSelectedPacket(packet)}
											>
												<div className="flex items-start justify-between mb-4">
													<div className="flex-1">
														<h4 className="font-semibold text-gray-900 dark:text-white mb-2">
															{packet.title}
														</h4>
														<p className="text-sm text-gray-600 dark:text-gray-400 mb-2">
															{formatDate(packet.date)} at {packet.time}
														</p>
														<p className="text-sm text-gray-500 dark:text-gray-500">
															{packet.attendees.length} attendees • {packet.duration} min
														</p>
													</div>
													<div className="flex space-x-2">
														<button
															onClick={(e) => {
																e.stopPropagation()
																downloadPacket(packet)
															}}
															className="p-2 hover:bg-gray-100 dark:hover:bg-gray-600 rounded-lg transition-colors"
														>
															<svg
																xmlns="http://www.w3.org/2000/svg"
																fill="none"
																viewBox="0 0 24 24"
																strokeWidth={1.5}
																stroke="currentColor"
																className="w-4 h-4 text-gray-500"
															>
																<path
																	strokeLinecap="round"
																	strokeLinejoin="round"
																	d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5M7.5 12l4.5 4.5m0 0l4.5-4.5m-4.5 4.5V3"
																/>
															</svg>
														</button>
														<button
															onClick={(e) => {
																e.stopPropagation()
																sharePacket(packet)
															}}
															className="p-2 hover:bg-gray-100 dark:hover:bg-gray-600 rounded-lg transition-colors"
														>
															<ShareIcon className="w-4 h-4 text-gray-500" />
														</button>
													</div>
												</div>
												<div className="space-y-2">
													<div className="flex items-center space-x-2 text-sm text-gray-600 dark:text-gray-400">
														<MapPinIcon className="w-4 h-4" />
														<span>{packet.location}</span>
													</div>
													<div className="flex items-center space-x-2 text-sm text-gray-600 dark:text-gray-400">
														<UserGroupIcon className="w-4 h-4" />
														<span>{packet.attendees.map(a => a.name).join(', ')}</span>
													</div>
												</div>
											</motion.div>
										))}
									</div>
								) : (
									<div className="text-center py-12">
										<DocumentTextIcon className="w-16 h-16 text-gray-300 dark:text-gray-600 mx-auto mb-4" />
										<p className="text-lg text-gray-600 dark:text-gray-300 mb-2">No prep packets yet</p>
										<p className="text-sm text-gray-500 dark:text-gray-400">
											Generate your first meeting prep packet above
										</p>
									</div>
								)}
							</div>
						</div>
					) : (
						/* Packet Detail View */
						<div className="space-y-6">
							{/* Header */}
							<div className="flex items-start justify-between">
								<div>
									<h3 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">
										{selectedPacket.title}
									</h3>
									<div className="flex items-center space-x-4 text-sm text-gray-600 dark:text-gray-400">
										<div className="flex items-center space-x-1">
											<CalendarDaysIcon className="w-4 h-4" />
											<span>{formatDate(selectedPacket.date)}</span>
										</div>
										<div className="flex items-center space-x-1">
											<ClockIcon className="w-4 h-4" />
											<span>{selectedPacket.time} ({selectedPacket.duration} min)</span>
										</div>
										<div className="flex items-center space-x-1">
											<MapPinIcon className="w-4 h-4" />
											<span>{selectedPacket.location}</span>
										</div>
									</div>
								</div>
								<div className="flex space-x-2">
									<button
										onClick={() => downloadPacket(selectedPacket)}
										className="flex items-center space-x-2 px-4 py-2 bg-blue-500 hover:bg-blue-600 text-white rounded-lg transition-colors"
									>
										<svg
											className="w-4 h-4"
											fill="none"
											stroke="currentColor"
											viewBox="0 0 24 24"
											xmlns="http://www.w3.org/2000/svg"
										>
											<path
												strokeLinecap="round"
												strokeLinejoin="round"
												strokeWidth={2}
												d="M4 16v2a2 2 0 002 2h12a2 2 0 002-2v-2M7 10l5 5 5-5M12 15V3"
											/>
										</svg>
										<span>Download</span>
									</button>
									<button
										onClick={() => sharePacket(selectedPacket)}
										className="flex items-center space-x-2 px-4 py-2 bg-green-500 hover:bg-green-600 text-white rounded-lg transition-colors"
									>
										<ShareIcon className="w-4 h-4" />
										<span>Share</span>
									</button>
									<button
										onClick={() => setSelectedPacket(null)}
										className="px-4 py-2 bg-gray-500 hover:bg-gray-600 text-white rounded-lg transition-colors"
									>
										Back
									</button>
								</div>
							</div>

							{/* Content Grid */}
							<div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
								{/* Left Column - Attendees & Agenda */}
								<div className="lg:col-span-2 space-y-6">
									{/* Attendees */}
									<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-6">
										<h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
											Attendees
										</h4>
										<div className="space-y-4">
											{selectedPacket.attendees.map((attendee) => (
												<div key={attendee.id} className="bg-white dark:bg-gray-800 rounded-lg p-4">
													<div className="flex items-start justify-between">
														<div className="flex-1">
															<h5 className="font-semibold text-gray-900 dark:text-white">
																{attendee.name}
															</h5>
															<p className="text-sm text-gray-600 dark:text-gray-400">
																{attendee.title} at {attendee.company}
															</p>
															{attendee.bio && (
																<p className="text-sm text-gray-700 dark:text-gray-300 mt-2">
																	{attendee.bio}
																</p>
															)}
														</div>
														{attendee.linkedin_url && (
															<a
																href={attendee.linkedin_url}
																target="_blank"
																rel="noopener noreferrer"
																className="text-blue-500 hover:text-blue-600 text-sm"
															>
																LinkedIn
															</a>
														)}
													</div>
													{attendee.recent_emails && attendee.recent_emails.length > 0 && (
														<div className="mt-3">
															<p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">
																Recent Email Topics:
															</p>
															<div className="flex flex-wrap gap-1">
																{attendee.recent_emails.map((topic, index) => (
																	<span key={index} className="px-2 py-1 bg-blue-100 dark:bg-blue-900/20 text-blue-800 dark:text-blue-300 text-xs rounded">
																		{topic}
																	</span>
																))}
															</div>
														</div>
													)}
												</div>
											))}
										</div>
									</div>

									{/* Agenda */}
									<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-6">
										<h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
											Agenda
										</h4>
										<ol className="space-y-2">
											{selectedPacket.agenda.map((item, index) => (
												<li key={index} className="flex items-start space-x-3">
													<span className="flex-shrink-0 w-6 h-6 bg-purple-100 dark:bg-purple-900/20 text-purple-600 dark:text-purple-400 text-sm font-medium rounded-full flex items-center justify-center">
														{index + 1}
													</span>
													<span className="text-gray-700 dark:text-gray-300">{item}</span>
												</li>
											))}
										</ol>
									</div>

									{/* Key Talking Points */}
									<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-6">
										<h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
											Key Talking Points
										</h4>
										<ul className="space-y-2">
											{selectedPacket.key_talking_points.map((point, index) => (
												<li key={index} className="flex items-start space-x-3">
													<ChatBubbleLeftRightIcon className="w-5 h-5 text-blue-500 mt-0.5 flex-shrink-0" />
													<span className="text-gray-700 dark:text-gray-300">{point}</span>
												</li>
											))}
										</ul>
									</div>
								</div>

								{/* Right Column - AI Insights & Actions */}
								<div className="space-y-6">
									{/* AI Insights */}
									<div className="bg-gradient-to-br from-purple-50 to-pink-50 dark:from-purple-900/20 dark:to-pink-900/20 rounded-xl p-6 border border-purple-200 dark:border-purple-800">
										<h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
											<SparklesIcon className="w-5 h-5 text-purple-500 mr-2" />
											AI Insights
										</h4>
										<div className="space-y-4">
											<div>
												<h5 className="font-medium text-gray-900 dark:text-white mb-2">
													Attendee Analysis
												</h5>
												<p className="text-sm text-gray-700 dark:text-gray-300">
													{selectedPacket.ai_insights.attendee_analysis}
												</p>
											</div>
											<div>
												<h5 className="font-medium text-gray-900 dark:text-white mb-2">
													Conversation Starters
												</h5>
												<ul className="space-y-1">
													{selectedPacket.ai_insights.conversation_starters.map((starter, index) => (
														<li key={index} className="text-sm text-gray-700 dark:text-gray-300">
															• {starter}
														</li>
													))}
												</ul>
											</div>
											{selectedPacket.ai_insights.potential_conflicts.length > 0 && (
												<div>
													<h5 className="font-medium text-gray-900 dark:text-white mb-2 flex items-center">
														<ExclamationTriangleIcon className="w-4 h-4 text-orange-500 mr-1" />
														Potential Conflicts
													</h5>
													<ul className="space-y-1">
														{selectedPacket.ai_insights.potential_conflicts.map((conflict, index) => (
															<li key={index} className="text-sm text-orange-700 dark:text-orange-300">
																• {conflict}
															</li>
														))}
													</ul>
												</div>
											)}
										</div>
									</div>

									{/* Action Items */}
									<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-6">
										<h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
											<CheckCircleIcon className="w-5 h-5 text-green-500 mr-2" />
											Action Items
										</h4>
										<ul className="space-y-2">
											{selectedPacket.action_items.map((item, index) => (
												<li key={index} className="flex items-start space-x-3">
													<input type="checkbox" className="mt-1 rounded border-gray-300 text-green-600 focus:ring-green-500" />
													<span className="text-sm text-gray-700 dark:text-gray-300">{item}</span>
												</li>
											))}
										</ul>
									</div>

									{/* Documents */}
									{selectedPacket.documents.length > 0 && (
										<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-6">
											<h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
												Related Documents
											</h4>
											<div className="space-y-2">
												{selectedPacket.documents.map((doc, index) => (
													<div key={index} className="flex items-center justify-between p-3 bg-white dark:bg-gray-800 rounded-lg">
														<div className="flex-1">
															<p className="font-medium text-gray-900 dark:text-white text-sm">
																{doc.name}
															</p>
															<p className="text-xs text-gray-500 dark:text-gray-400">
																{doc.summary}
															</p>
														</div>
														<span className="px-2 py-1 bg-gray-100 dark:bg-gray-600 text-gray-700 dark:text-gray-300 text-xs rounded">
															{doc.type}
														</span>
													</div>
												))}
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

export default MeetingPrepPackets

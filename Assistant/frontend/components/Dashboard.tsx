import React from 'react'
import { motion } from 'framer-motion'
import { BellIcon, CogIcon, MoonIcon, SunIcon, ChatBubbleLeftRightIcon, SparklesIcon, ExclamationTriangleIcon, MapPinIcon, DocumentTextIcon, ClockIcon, ChevronDownIcon, CurrencyDollarIcon, BoltIcon, UsersIcon } from '@heroicons/react/24/outline'
import { useTheme } from 'next-themes'
import { toast } from '../utils/toast'
import ConversationalSecretary from './ConversationalSecretary'
import DailyDigest from './DailyDigest'
import DeadlineRadar from './DeadlineRadar'
import TravelCoordinator from './TravelCoordinator'
import MeetingPrepPackets from './MeetingPrepPackets'
import FollowUpTracker from './FollowUpTracker'
import ContextualReminders from './ContextualReminders'
import DocumentSummaries from './DocumentSummaries'
import ExpenseLogging from './ExpenseLogging'
import SmartDelegation from './SmartDelegation'
import EnergyScheduling from './EnergyScheduling'
import ConflictResolution from './ConflictResolution'

interface DashboardProps {
	user: {
		id: string
		email: string
		full_name: string
		first_name: string
		last_name: string
		avatar_url?: string
		timezone: string
		preferences: {
			theme: 'light' | 'dark' | 'auto'
			notifications: boolean
			email_digest: boolean
			ai_suggestions: boolean
		}
		is_active: boolean
		is_verified: boolean
		mfa_enabled: boolean
		last_login: string
		created_at: string
		stats: {
			tasks_completed: number
			messages_processed: number
			time_saved: number
			productivity_score: number
		}
	}
	activeTab: 'inbox' | 'schedule' | 'actions'
	onTabChange: (tab: 'inbox' | 'schedule' | 'actions') => void
	onLogout: () => void
	onUserUpdate?: (user: Partial<DashboardProps['user']>) => void
	currentTime?: Date
	notifications?: number
	isLoading?: boolean
	children: React.ReactNode
}

const Dashboard: React.FC<DashboardProps> = ({
	user,
	activeTab,
	onTabChange,
	onLogout,
	onUserUpdate,
	currentTime = new Date(),
	notifications: notificationCount = 0,
	isLoading = false,
	children
}) => {
	const { theme, setTheme } = useTheme()
	const [isChatOpen, setIsChatOpen] = React.useState(false)
	const [isDigestOpen, setIsDigestOpen] = React.useState(false)
	const [digestType, setDigestType] = React.useState<'morning' | 'evening'>('morning')
	const [isDeadlineRadarOpen, setIsDeadlineRadarOpen] = React.useState(false)
	const [isTravelCoordinatorOpen, setIsTravelCoordinatorOpen] = React.useState(false)
	const [isMeetingPrepOpen, setIsMeetingPrepOpen] = React.useState(false)
	const [isFollowUpTrackerOpen, setIsFollowUpTrackerOpen] = React.useState(false)
	const [isAIFeaturesExpanded, setIsAIFeaturesExpanded] = React.useState(true)
	const [isContextualRemindersOpen, setIsContextualRemindersOpen] = React.useState(false)
	const [isDocumentSummariesOpen, setIsDocumentSummariesOpen] = React.useState(false)
	const [isExpenseLoggingOpen, setIsExpenseLoggingOpen] = React.useState(false)
	const [isSmartDelegationOpen, setIsSmartDelegationOpen] = React.useState(false)
	const [isEnergySchedulingOpen, setIsEnergySchedulingOpen] = React.useState(false)
	const [isConflictResolutionOpen, setIsConflictResolutionOpen] = React.useState(false)
	const [displayTime, setDisplayTime] = React.useState<Date>(currentTime)
	const [isMounted, setIsMounted] = React.useState(false)

	// Update time on client side only to prevent hydration mismatch
	React.useEffect(() => {
		setIsMounted(true)
		setDisplayTime(new Date())
		
		// Update time every minute
		const interval = setInterval(() => {
			setDisplayTime(new Date())
		}, 60000)
		
		return () => clearInterval(interval)
	}, [])

	const tabs = [
		{ id: 'inbox', label: 'Inbox', icon: '📧' },
		{ id: 'schedule', label: 'Schedule', icon: '📅' },
		{ id: 'actions', label: 'Actions', icon: '⚡' },
	] as const

	const features = [
		{ id: 'contextual-reminders', label: 'Contextual Reminders', icon: BellIcon, color: 'from-indigo-500 to-purple-600', onClick: () => setIsContextualRemindersOpen(true) },
		{ id: 'document-summaries', label: 'Document Summaries', icon: DocumentTextIcon, color: 'from-emerald-500 to-teal-600', onClick: () => setIsDocumentSummariesOpen(true) },
		{ id: 'expense-logging', label: 'Expense Logging', icon: CurrencyDollarIcon, color: 'from-green-500 to-emerald-600', onClick: () => setIsExpenseLoggingOpen(true) },
		{ id: 'smart-delegation', label: 'Smart Delegation', icon: UsersIcon, color: 'from-blue-500 to-indigo-600', onClick: () => setIsSmartDelegationOpen(true) },
		{ id: 'energy-scheduling', label: 'Energy Scheduling', icon: BoltIcon, color: 'from-yellow-500 to-orange-600', onClick: () => setIsEnergySchedulingOpen(true) },
		{ id: 'conflict-resolution', label: 'Conflict Resolution', icon: ExclamationTriangleIcon, color: 'from-red-500 to-pink-600', onClick: () => setIsConflictResolutionOpen(true) },
		{ id: 'followup', label: 'Follow-Up Tracker', icon: ClockIcon, color: 'from-orange-500 to-red-600', onClick: () => setIsFollowUpTrackerOpen(true) },
		{ id: 'meeting-prep', label: 'Meeting Prep Packets', icon: DocumentTextIcon, color: 'from-purple-500 to-pink-600', onClick: () => setIsMeetingPrepOpen(true) },
		{ id: 'travel', label: 'Travel Coordinator', icon: MapPinIcon, color: 'from-green-500 to-teal-600', onClick: () => setIsTravelCoordinatorOpen(true) },
		{ id: 'deadline-radar', label: 'Deadline Radar', icon: ExclamationTriangleIcon, color: 'from-red-500 to-orange-600', onClick: () => setIsDeadlineRadarOpen(true) },
		{ id: 'daily-digest', label: 'Daily Digest', icon: SparklesIcon, color: 'from-yellow-400 to-orange-500', onClick: () => {
			const currentHour = new Date().getHours()
			const isMorning = currentHour < 12
			setDigestType(isMorning ? 'morning' : 'evening')
			setIsDigestOpen(true)
		}},
		{ id: 'chat', label: 'AI Secretary Chat', icon: ChatBubbleLeftRightIcon, color: 'from-blue-500 to-purple-600', onClick: () => setIsChatOpen(true) },
	] as const

	return (
		<div className="flex h-screen bg-gray-50 dark:bg-gray-900">
			{/* Sidebar */}
			<div className="w-72 bg-white dark:bg-gray-800 shadow-lg">
				<div className="p-6">
					<div className="flex items-center space-x-3">
						<div className="w-10 h-10 bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg flex items-center justify-center">
							<span className="text-white font-bold text-lg">AI</span>
						</div>
						<div>
							<h1 className="text-xl font-bold text-gray-900 dark:text-white">Secretary</h1>
							<p className="text-sm text-gray-500 dark:text-gray-400">Intelligent Assistant</p>
						</div>
					</div>
				</div>

				{/* Navigation */}
				<nav className="px-4 pb-4">
					<div className="space-y-2">
						{tabs.map((tab) => (
							<button
								key={tab.id}
								onClick={() => onTabChange(tab.id)}
								className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg text-left transition-colors ${
									activeTab === tab.id
										? 'bg-blue-50 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300'
										: 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
								}`}
							>
								<span className="text-xl">{tab.icon}</span>
								<span className="font-medium">{tab.label}</span>
								{tab.id === 'inbox' && notificationCount > 0 && (
									<span className="ml-auto bg-red-500 text-white text-xs rounded-full px-2 py-1">
										{notificationCount}
									</span>
								)}
							</button>
						))}
					</div>
				</nav>

				{/* AI Features */}
				<div className="px-4 pb-4">
					<button
						onClick={() => setIsAIFeaturesExpanded(!isAIFeaturesExpanded)}
						className="w-full flex items-center justify-between mb-3 p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
					>
						<div className="flex items-center space-x-2">
							<h3 className="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wider">
								AI Features
							</h3>
							{!isAIFeaturesExpanded && (
								<span className="bg-blue-100 dark:bg-blue-900/20 text-blue-600 dark:text-blue-400 text-xs px-2 py-0.5 rounded-full">
									{features.length}
								</span>
							)}
						</div>
						<ChevronDownIcon 
							className={`w-4 h-4 text-gray-500 dark:text-gray-400 transition-transform duration-200 ${
								isAIFeaturesExpanded ? 'rotate-0' : '-rotate-90'
							}`} 
						/>
					</button>
					
					<motion.div
						initial={false}
						animate={{
							height: isAIFeaturesExpanded ? 'auto' : 0,
							opacity: isAIFeaturesExpanded ? 1 : 0,
							marginBottom: isAIFeaturesExpanded ? 16 : 0
						}}
						transition={{ 
							duration: 0.3, 
							ease: 'easeInOut',
							height: { duration: 0.3 },
							opacity: { duration: 0.2 }
						}}
						className="overflow-hidden"
					>
						<div className="space-y-2">
							{features.map((feature) => {
								const IconComponent = feature.icon
								return (
									<button
										key={feature.id}
										onClick={feature.onClick}
										className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg text-left transition-all duration-200 hover:shadow-md group bg-gradient-to-r ${feature.color}`}
									>
										<div className="w-8 h-8 bg-white/20 rounded-lg flex items-center justify-center group-hover:bg-white/30 transition-colors">
											<IconComponent className="w-5 h-5 text-white" />
										</div>
										<span className="font-medium text-white text-sm">{feature.label}</span>
									</button>
								)
							})}
						</div>
					</motion.div>
				</div>

				{/* User Profile */}
				<div className="absolute bottom-0 left-0 right-0 p-4 border-t border-gray-200 dark:border-gray-700">
					<div className="flex items-center space-x-3">
						<div className="relative">
							<div className="w-8 h-8 bg-gradient-to-r from-blue-500 to-purple-600 rounded-full flex items-center justify-center">
								{user.avatar_url ? (
									<img 
										src={user.avatar_url} 
										alt={user.full_name}
										className="w-8 h-8 rounded-full object-cover"
									/>
								) : (
									<span className="text-sm font-medium text-white">
										{user.first_name.charAt(0)}{user.last_name.charAt(0)}
									</span>
								)}
							</div>
							{user.is_verified && (
								<div className="absolute -top-1 -right-1 w-3 h-3 bg-green-500 rounded-full flex items-center justify-center">
									<svg className="w-2 h-2 text-white" fill="currentColor" viewBox="0 0 20 20">
										<path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
									</svg>
								</div>
							)}
						</div>
						<div className="flex-1 min-w-0">
							<p className="text-sm font-medium text-gray-900 dark:text-white truncate">
								{user.full_name}
							</p>
							<p className="text-xs text-gray-500 dark:text-gray-400 truncate">
								{user.email}
							</p>
							<div className="flex items-center space-x-2 mt-1">
								<div className="flex items-center space-x-1">
									<div className="w-2 h-2 bg-green-500 rounded-full"></div>
									<span className="text-xs text-gray-500 dark:text-gray-400">
										{user.stats.productivity_score}% productive
									</span>
								</div>
							</div>
						</div>
					</div>
				</div>
			</div>

			{/* Main Content */}
			<div className="flex-1 flex flex-col">
				{/* Header */}
				<header className="bg-white dark:bg-gray-800 shadow-sm border-b border-gray-200 dark:border-gray-700">
					<div className="px-6 py-4">
						<div className="flex items-center justify-between">
							<div>
								<h2 className="text-2xl font-bold text-gray-900 dark:text-white">
									{tabs.find(tab => tab.id === activeTab)?.label}
								</h2>
								<div className="flex items-center space-x-4">
									<p className="text-sm text-gray-500 dark:text-gray-400">
										Welcome back, {user.first_name}! 
									</p>
									<div className="flex items-center space-x-2 text-sm text-gray-500 dark:text-gray-400">
										<ClockIcon className="w-4 h-4" />
										<span suppressHydrationWarning>
											{isMounted 
												? displayTime.toLocaleTimeString('en-US', { 
													hour: '2-digit', 
													minute: '2-digit',
													timeZone: user.timezone 
												})
												: currentTime.toLocaleTimeString('en-US', { 
													hour: '2-digit', 
													minute: '2-digit',
													timeZone: user.timezone 
												})
											}
										</span>
									</div>
									<div className="flex items-center space-x-2 text-sm text-gray-500 dark:text-gray-400">
										<span className="w-2 h-2 bg-green-500 rounded-full"></span>
										<span>{user.stats.tasks_completed} tasks completed</span>
									</div>
								</div>
							</div>

							<div className="flex items-center space-x-4">
								{/* Theme Toggle */}
								<button
									onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
									className="p-2 rounded-lg bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors"
								>
									{theme === 'dark' ? (
										<SunIcon className="w-5 h-5 text-gray-600 dark:text-gray-300" />
									) : (
										<MoonIcon className="w-5 h-5 text-gray-600 dark:text-gray-300" />
									)}
								</button>

								{/* Notifications */}
								<button className="p-2 rounded-lg bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors relative">
									<BellIcon className="w-5 h-5 text-gray-600 dark:text-gray-300" />
									{notificationCount > 0 && (
										<span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center">
											{notificationCount}
										</span>
									)}
								</button>

								{/* Settings */}
								<button className="p-2 rounded-lg bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors">
									<CogIcon className="w-5 h-5 text-gray-600 dark:text-gray-300" />
								</button>

								{/* Logout */}
								<button
									onClick={() => {
										toast.success('Logged out successfully')
										onLogout()
									}}
									className="px-4 py-2 text-sm font-medium text-red-600 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300 transition-colors"
								>
									Logout
								</button>
							</div>
						</div>
					</div>
				</header>

				{/* Content */}
				<main className="flex-1 overflow-hidden">
					<motion.div
						key={activeTab}
						initial={{ opacity: 0, y: 20 }}
						animate={{ opacity: 1, y: 0 }}
						exit={{ opacity: 0, y: -20 }}
						transition={{ duration: 0.2 }}
						className="h-full"
					>
						{children}
					</motion.div>
				</main>
			</div>

			{/* Conversational Secretary Chat */}
			<ConversationalSecretary 
				isOpen={isChatOpen} 
				onClose={() => setIsChatOpen(false)} 
			/>

			{/* Daily Digest */}
			<DailyDigest 
				isOpen={isDigestOpen} 
				onClose={() => setIsDigestOpen(false)}
				type={digestType}
			/>

			{/* Deadline Radar */}
			<DeadlineRadar 
				isOpen={isDeadlineRadarOpen} 
				onClose={() => setIsDeadlineRadarOpen(false)}
			/>

			{/* Travel Coordinator */}
			<TravelCoordinator 
				isOpen={isTravelCoordinatorOpen} 
				onClose={() => setIsTravelCoordinatorOpen(false)}
			/>

			{/* Meeting Prep Packets */}
			<MeetingPrepPackets 
				isOpen={isMeetingPrepOpen} 
				onClose={() => setIsMeetingPrepOpen(false)}
			/>

			{/* Follow-Up Tracker */}
			<FollowUpTracker 
				isOpen={isFollowUpTrackerOpen} 
				onClose={() => setIsFollowUpTrackerOpen(false)}
			/>

			{/* Contextual Reminders */}
			<ContextualReminders 
				isOpen={isContextualRemindersOpen} 
				onClose={() => setIsContextualRemindersOpen(false)}
			/>

			{/* Document Summaries */}
			<DocumentSummaries 
				isOpen={isDocumentSummariesOpen} 
				onClose={() => setIsDocumentSummariesOpen(false)}
			/>

			{/* Expense Logging */}
			<ExpenseLogging 
				isOpen={isExpenseLoggingOpen} 
				onClose={() => setIsExpenseLoggingOpen(false)}
			/>

			{/* Smart Delegation */}
			<SmartDelegation 
				isOpen={isSmartDelegationOpen} 
				onClose={() => setIsSmartDelegationOpen(false)}
			/>

			{/* Energy Scheduling */}
			<EnergyScheduling 
				isOpen={isEnergySchedulingOpen} 
				onClose={() => setIsEnergySchedulingOpen(false)}
			/>

			{/* Conflict Resolution */}
			<ConflictResolution 
				isOpen={isConflictResolutionOpen} 
				onClose={() => setIsConflictResolutionOpen(false)}
			/>
		</div>
	)
}

export default Dashboard

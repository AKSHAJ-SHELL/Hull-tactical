
import { 
	EnvelopeIcon, 
	ClockIcon, 
	ExclamationTriangleIcon,
	CheckIcon,
	ArchiveBoxIcon,
	ArrowPathIcon
} from '@heroicons/react/24/outline'
import { toast } from '../utils/toast'
import api from '../lib/api'
import React, { useState } from 'react'
import { motion } from 'framer-motion'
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
	citations?: Array<{
		sentence: string
		position: number
		relevance_score: number
	}>
}

interface InboxProps {
	messages: Message[]
	onRefresh: () => void
}

const Inbox: React.FC<InboxProps> = ({ messages, onRefresh }) => {
	const [selectedMessage, setSelectedMessage] = useState<Message | null>(null)
	const [filter, setFilter] = useState<'all' | 'unread' | 'high_urgency'>('all')
	const [isRefreshing, setIsRefreshing] = useState(false)

	const filteredMessages = messages.filter(message => {
		switch (filter) {
			case 'unread':
				return !message.is_read
			case 'high_urgency':
				return message.urgency_score >= 7
			default:
				return true
		}
	})

	const handleRefresh = async () => {
		setIsRefreshing(true)
		try {
			await onRefresh()
			toast.success('Messages refreshed')
		} catch (error) {
			toast.error('Failed to refresh messages')
		} finally {
			setIsRefreshing(false)
		}
	}

	const handleMarkAsRead = async (messageId: string) => {
		try {
			await api.patch(`/api/v1/messages/${messageId}/read`)
			toast.success('Marked as read')
			onRefresh()
		} catch (error) {
			toast.error('Failed to mark as read')
		}
	}

	const handleArchive = async (messageId: string) => {
		try {
			await api.patch(`/api/v1/messages/${messageId}/archive`)
			toast.success('Message archived')
			onRefresh()
		} catch (error) {
			toast.error('Failed to archive message')
		}
	}

	const getUrgencyColor = (score: number) => {
		if (score >= 8) return 'text-red-600 bg-red-100 dark:text-red-400 dark:bg-red-900/20'
		if (score >= 6) return 'text-orange-600 bg-orange-100 dark:text-orange-400 dark:bg-orange-900/20'
		if (score >= 4) return 'text-yellow-600 bg-yellow-100 dark:text-yellow-400 dark:bg-yellow-900/20'
		return 'text-green-600 bg-green-100 dark:text-green-400 dark:bg-green-900/20'
	}

	const getSourceIcon = (source: string) => {
		switch (source) {
			case 'gmail':
				return '📧'
			case 'linkedin':
				return '💼'
			case 'slack':
				return '💬'
			case 'sms':
				return '📱'
			default:
				return '📨'
		}
	}

	return (
		<div className="h-full flex">
			{/* Message List */}
			<div className="w-1/3 border-r border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800">
				{/* Header */}
				<div className="p-4 border-b border-gray-200 dark:border-gray-700">
					<div className="flex items-center justify-between mb-4">
						<h3 className="text-lg font-semibold text-gray-900 dark:text-white">
							Messages ({filteredMessages.length})
						</h3>
						<button
							onClick={handleRefresh}
							disabled={isRefreshing}
							className="p-2 rounded-lg bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors disabled:opacity-50"
						>
							<ArrowPathIcon className={`w-4 h-4 text-gray-600 dark:text-gray-300 ${isRefreshing ? 'animate-spin' : ''}`} />
						</button>
					</div>

					{/* Filters */}
					<div className="flex space-x-2">
						{['all', 'unread', 'high_urgency'].map((filterType) => (
							<button
								key={filterType}
								onClick={() => setFilter(filterType as any)}
								className={`px-3 py-1 text-sm rounded-full transition-colors ${
									filter === filterType
										? 'bg-blue-100 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300'
										: 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600'
								}`}
							>
								{filterType.replace('_', ' ')}
							</button>
						))}
					</div>
				</div>

				{/* Message List */}
				<div className="overflow-y-auto">
					{filteredMessages.map((message) => (
						<div
							key={message.id}
							className={`p-4 border-b border-gray-100 dark:border-gray-700 cursor-pointer hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors ${
								selectedMessage?.id === message.id ? 'bg-blue-50 dark:bg-blue-900/20' : ''
							} ${!message.is_read ? 'bg-blue-50/50 dark:bg-blue-900/10' : ''}`}
							onClick={() => setSelectedMessage(message)}
						>
							<div className="flex items-start space-x-3">
								<div className="text-2xl">{getSourceIcon(message.source)}</div>
								<div className="flex-1 min-w-0">
									<div className="flex items-center justify-between">
										<p className={`text-sm font-medium truncate ${
											!message.is_read ? 'text-gray-900 dark:text-white font-semibold' : 'text-gray-700 dark:text-gray-300'
										}`}>
											{message.sender}
										</p>
										<span className={`px-2 py-1 text-xs rounded-full ${getUrgencyColor(message.urgency_score)}`}>
											{message.urgency_score.toFixed(1)}
										</span>
									</div>
									<p className={`text-sm truncate ${
										!message.is_read ? 'text-gray-900 dark:text-white' : 'text-gray-600 dark:text-gray-400'
									}`}>
										{message.subject}
									</p>
									<p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
										{new Date(message.received_at).toLocaleString()}
									</p>
								</div>
							</div>
						</div>
					))}
				</div>
			</div>

			{/* Message Detail */}
			<div className="flex-1 bg-white dark:bg-gray-800">
				{selectedMessage ? (
					<div className="h-full flex flex-col">
						{/* Message Header */}
						<div className="p-6 border-b border-gray-200 dark:border-gray-700">
							<div className="flex items-start justify-between">
								<div className="flex-1">
									<div className="flex items-center space-x-3 mb-2">
										<span className="text-2xl">{getSourceIcon(selectedMessage.source)}</span>
										<div>
											<h2 className="text-xl font-semibold text-gray-900 dark:text-white">
												{selectedMessage.subject}
											</h2>
											<p className="text-sm text-gray-600 dark:text-gray-400">
												From: {selectedMessage.sender}
											</p>
										</div>
									</div>
									<div className="flex items-center space-x-4 text-sm text-gray-500 dark:text-gray-400">
										<span>{new Date(selectedMessage.received_at).toLocaleString()}</span>
										<span className={`px-2 py-1 rounded-full ${getUrgencyColor(selectedMessage.urgency_score)}`}>
											Urgency: {selectedMessage.urgency_score.toFixed(1)}
										</span>
									</div>
								</div>
								<div className="flex space-x-2">
									<button
										onClick={() => handleMarkAsRead(selectedMessage.id)}
										className="p-2 rounded-lg bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors"
									>
										<CheckIcon className="w-4 h-4 text-gray-600 dark:text-gray-300" />
									</button>
									<button
										onClick={() => handleArchive(selectedMessage.id)}
										className="p-2 rounded-lg bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors"
									>
										<ArchiveBoxIcon className="w-4 h-4 text-gray-600 dark:text-gray-300" />
									</button>
								</div>
							</div>
						</div>

						{/* Message Content */}
						<div className="flex-1 overflow-y-auto p-6">
							{selectedMessage.summary && (
								<div className="mb-6 p-4 bg-blue-50 dark:bg-blue-900/20 rounded-lg">
									<h3 className="text-sm font-semibold text-blue-900 dark:text-blue-300 mb-2">
										AI Summary
									</h3>
									<p className="text-sm text-blue-800 dark:text-blue-200">
										{selectedMessage.summary}
									</p>
									{selectedMessage.citations && selectedMessage.citations.length > 0 && (
										<div className="mt-3">
											<h4 className="text-xs font-semibold text-blue-900 dark:text-blue-300 mb-2">
												Key Citations:
											</h4>
											<ul className="space-y-1">
												{selectedMessage.citations.map((citation, index) => (
													<li key={index} className="text-xs text-blue-700 dark:text-blue-300">
														{citation.sentence}
													</li>
												))}
											</ul>
										</div>
									)}
								</div>
							)}

							<div className="prose dark:prose-invert max-w-none">
								<div className="whitespace-pre-wrap text-gray-700 dark:text-gray-300">
									{selectedMessage.body}
								</div>
							</div>
						</div>
					</div>
				) : (
					<div className="h-full flex items-center justify-center">
						<div className="text-center">
							<EnvelopeIcon className="w-16 h-16 text-gray-400 dark:text-gray-500 mx-auto mb-4" />
							<h3 className="text-lg font-medium text-gray-900 dark:text-white mb-2">
								Select a message
							</h3>
							<p className="text-gray-500 dark:text-gray-400">
								Choose a message from the list to view its details
							</p>
						</div>
					</div>
				)}
			</div>
		</div>
	)
}

export default Inbox

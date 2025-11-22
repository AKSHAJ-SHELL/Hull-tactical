import React from 'react'
import type { NextPage } from 'next'
import Head from 'next/head'
import { useState, useEffect } from 'react'
import { useQuery } from 'react-query'
import api from '../lib/api'

// Components
import Dashboard from '../components/Dashboard'
import Inbox from '../components/Inbox'
import Schedule from '../components/Schedule'
import ActionCenter from '../components/ActionCenter'
import ToastContainer from '../components/ToastContainer'

// Types
interface User {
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

const Home: NextPage = () => {
	// Dynamic user state with real-time updates
	const [user, setUser] = useState<User>({
		id: '1',
		email: 'user@example.com',
		full_name: 'John Doe',
		first_name: 'John',
		last_name: 'Doe',
		avatar_url: undefined,
		timezone: 'America/New_York',
		preferences: {
			theme: 'auto',
			notifications: true,
			email_digest: true,
			ai_suggestions: true
		},
		is_active: true,
		is_verified: true,
		mfa_enabled: false,
		last_login: new Date().toISOString(),
		created_at: '2024-01-01T00:00:00Z',
		stats: {
			tasks_completed: 0,
			messages_processed: 0,
			time_saved: 0,
			productivity_score: 0
		}
	})
	
	const [activeTab, setActiveTab] = useState<'inbox' | 'schedule' | 'actions'>('inbox')
	const [isLoading, setIsLoading] = useState(false)
	const [currentTime, setCurrentTime] = useState(new Date())
	const [notifications, setNotifications] = useState(0)

	// Real-time clock update
	useEffect(() => {
		const timer = setInterval(() => {
			setCurrentTime(new Date())
		}, 1000)
		return () => clearInterval(timer)
	}, [])

	// Fetch user profile and stats
	const { data: userProfile, refetch: refetchUser } = useQuery<User>(
		'user-profile',
		async () => {
			try {
				const response = await api.get('/api/v1/user/profile')
				return response.data
			} catch (error) {
				// Return mock data if API fails
				return user
			}
		},
		{
			enabled: true,
			refetchInterval: 300000, // Refetch every 5 minutes
			onSuccess: (data) => {
				setUser(data)
			}
		}
	)

	// Fetch user stats
	const { data: userStats } = useQuery(
		'user-stats',
		async () => {
			try {
				const response = await api.get('/api/v1/user/stats')
				return response.data
			} catch (error) {
				// Return mock stats
				return {
					tasks_completed: Math.floor(Math.random() * 50) + 20,
					messages_processed: Math.floor(Math.random() * 200) + 100,
					time_saved: Math.floor(Math.random() * 20) + 10,
					productivity_score: Math.floor(Math.random() * 30) + 70
				}
			}
		},
		{
			enabled: true,
			refetchInterval: 60000, // Refetch every minute
			onSuccess: (data) => {
				setUser(prev => ({
					...prev,
					stats: data
				}))
			}
		}
	)

	// Fetch messages
	const { data: messages, refetch: refetchMessages } = useQuery<Message[]>(
		'messages',
		async () => {
			const response = await api.get('/api/v1/messages')
			return response.data
		},
		{
			enabled: true,
			refetchInterval: 30000, // Refetch every 30 seconds
		}
	)

	// Update notifications count based on unread messages
	useEffect(() => {
		if (messages) {
			const unreadCount = messages.filter(msg => !msg.is_read).length
			setNotifications(unreadCount)
		}
	}, [messages])

	// Fetch schedule
	const { data: schedule, refetch: refetchSchedule } = useQuery<ScheduleEvent[]>(
		'schedule',
		async () => {
			const response = await api.get('/api/v1/schedule')
			return response.data
		},
		{
			enabled: true,
			refetchInterval: 60000, // Refetch every minute
		}
	)

	// Fetch tasks
	const { data: tasks, refetch: refetchTasks } = useQuery<Task[]>(
		'tasks',
		async () => {
			const response = await api.get('/api/v1/tasks')
			return response.data
		},
		{
			enabled: true,
			refetchInterval: 60000, // Refetch every minute
		}
	)

	const handleLogout = () => {
		// Since we're bypassing authentication, logout just refreshes the page
		window.location.reload()
	}

	const handleUserUpdate = (updatedUser: Partial<User>) => {
		setUser(prev => ({ ...prev, ...updatedUser }))
	}

	const handleTabChange = (tab: 'inbox' | 'schedule' | 'actions') => {
		setActiveTab(tab)
		// Track analytics
		console.log(`User switched to ${tab} tab`)
	}

	return (
		<>
			<Head>
				<title>AI Secretary - Your Intelligent Assistant</title>
				<meta name="description" content="AI-powered personal assistant for managing your daily tasks, messages, and schedule" />
				<meta name="viewport" content="width=device-width, initial-scale=1" />
				<link rel="icon" href="/favicon.ico" />
			</Head>

			<main className="min-h-screen bg-gray-50 dark:bg-gray-900">
				<Dashboard
					user={user}
					activeTab={activeTab}
					onTabChange={handleTabChange}
					onLogout={handleLogout}
					onUserUpdate={handleUserUpdate}
					currentTime={currentTime}
					notifications={notifications}
					isLoading={isLoading}
				>
					{activeTab === 'inbox' && (
						<Inbox
							messages={messages || []}
							onRefresh={refetchMessages}
						/>
					)}
					{activeTab === 'schedule' && (
						<Schedule
							events={schedule || []}
							tasks={tasks || []}
							onRefresh={refetchSchedule}
						/>
					)}
					{activeTab === 'actions' && (
						<ActionCenter
							tasks={tasks || []}
							messages={messages || []}
							onRefresh={() => {
								refetchTasks()
								refetchMessages()
							}}
						/>
					)}
				</Dashboard>
				<ToastContainer />
			</main>
		</>
	)
}

export default Home

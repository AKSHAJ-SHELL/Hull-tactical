import React, { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
	PlusIcon,
	XMarkIcon,
	CalendarIcon,
	ClockIcon,
	TagIcon,
	ExclamationTriangleIcon,
	CheckCircleIcon,
	ArrowUpIcon,
	ArrowDownIcon
} from '@heroicons/react/24/outline'
import { toast } from '../utils/toast'
import api from '../lib/api'

interface TaskFormData {
	title: string
	description: string
	importance: number
	due_date: string
	estimated_duration: number
	tags: string[]
	category: string
	priority: 'low' | 'medium' | 'high' | 'urgent'
}

interface TaskIntakeFormProps {
	isOpen: boolean
	onClose: () => void
	onTaskCreated?: (task: any) => void
}

const TaskIntakeForm: React.FC<TaskIntakeFormProps> = ({ isOpen, onClose, onTaskCreated }) => {
	const [formData, setFormData] = useState<TaskFormData>({
		title: '',
		description: '',
		importance: 5,
		due_date: '',
		estimated_duration: 30,
		tags: [],
		category: 'work',
		priority: 'medium'
	})
	const [isSubmitting, setIsSubmitting] = useState(false)
	const [currentTag, setCurrentTag] = useState('')
	const [aiSuggestions, setAiSuggestions] = useState<any>(null)

	const categories = [
		{ id: 'work', label: 'Work', icon: '💼', color: 'blue' },
		{ id: 'personal', label: 'Personal', icon: '🏠', color: 'green' },
		{ id: 'health', label: 'Health', icon: '🏥', color: 'red' },
		{ id: 'finance', label: 'Finance', icon: '💰', color: 'yellow' },
		{ id: 'learning', label: 'Learning', icon: '📚', color: 'purple' },
		{ id: 'urgent', label: 'Urgent', icon: '⚡', color: 'orange' }
	]

	const priorityLevels = [
		{ id: 'low', label: 'Low', color: 'green', description: 'Can be done later' },
		{ id: 'medium', label: 'Medium', color: 'yellow', description: 'Normal priority' },
		{ id: 'high', label: 'High', color: 'orange', description: 'Important task' },
		{ id: 'urgent', label: 'Urgent', color: 'red', description: 'Needs immediate attention' }
	]

	const handleInputChange = (field: keyof TaskFormData, value: any) => {
		setFormData(prev => ({ ...prev, [field]: value }))
		
		// Auto-generate AI suggestions when title or description changes
		if ((field === 'title' || field === 'description') && value.length > 10) {
			generateAISuggestions()
		}
	}

	const generateAISuggestions = async () => {
		try {
			// Simulate AI analysis of task content
			const response = await api.post('/api/v1/ml/analyze-task', {
				title: formData.title,
				description: formData.description,
				category: formData.category
			})
			
			setAiSuggestions(response.data)
		} catch (error) {
			// Fallback to local analysis if API fails
			const suggestions = analyzeTaskLocally()
			setAiSuggestions(suggestions)
		}
	}

	const analyzeTaskLocally = () => {
		const title = formData.title.toLowerCase()
		const description = formData.description.toLowerCase()
		
		// Simple keyword-based analysis
		let suggestedImportance = 5
		let suggestedPriority = 'medium'
		let suggestedDuration = 30
		let suggestedTags: string[] = []
		
		// Analyze urgency keywords
		if (title.includes('urgent') || title.includes('asap') || title.includes('immediately')) {
			suggestedImportance = 9
			suggestedPriority = 'urgent'
		} else if (title.includes('important') || title.includes('deadline')) {
			suggestedImportance = 7
			suggestedPriority = 'high'
		}
		
		// Analyze duration keywords
		if (description.includes('quick') || description.includes('brief')) {
			suggestedDuration = 15
		} else if (description.includes('detailed') || description.includes('comprehensive')) {
			suggestedDuration = 120
		}
		
		// Extract tags from content
		const tagKeywords = ['meeting', 'email', 'call', 'review', 'create', 'update', 'fix', 'research']
		tagKeywords.forEach(keyword => {
			if (title.includes(keyword) || description.includes(keyword)) {
				suggestedTags.push(keyword)
			}
		})
		
		return {
			importance: suggestedImportance,
			priority: suggestedPriority,
			estimated_duration: suggestedDuration,
			tags: suggestedTags,
			reasoning: `Based on keywords like "${title.split(' ').slice(0, 3).join(', ')}", I suggest ${suggestedPriority} priority with ${suggestedDuration} minutes duration.`
		}
	}

	const addTag = () => {
		if (currentTag.trim() && !formData.tags.includes(currentTag.trim())) {
			setFormData(prev => ({
				...prev,
				tags: [...prev.tags, currentTag.trim()]
			}))
			setCurrentTag('')
		}
	}

	const removeTag = (tagToRemove: string) => {
		setFormData(prev => ({
			...prev,
			tags: prev.tags.filter(tag => tag !== tagToRemove)
		}))
	}

	const applyAISuggestions = () => {
		if (aiSuggestions) {
			setFormData(prev => ({
				...prev,
				importance: aiSuggestions.importance,
				priority: aiSuggestions.priority,
				estimated_duration: aiSuggestions.estimated_duration,
				tags: Array.from(new Set([...prev.tags, ...aiSuggestions.tags]))
			}))
			toast.success('AI suggestions applied!')
		}
	}

	const handleSubmit = async (e: React.FormEvent) => {
		e.preventDefault()
		setIsSubmitting(true)

		try {
			const taskData = {
				...formData,
				user_id: '1', // Mock user ID
				status: 'pending',
				created_at: new Date().toISOString()
			}

			const response = await api.post('/api/v1/tasks', taskData)
			
			toast.success('Task created successfully!')
			onTaskCreated?.(response.data)
			
			// Reset form
			setFormData({
				title: '',
				description: '',
				importance: 5,
				due_date: '',
				estimated_duration: 30,
				tags: [],
				category: 'work',
				priority: 'medium'
			})
			setAiSuggestions(null)
			onClose()
		} catch (error) {
			console.error('Error creating task:', error)
			toast.error('Failed to create task')
		} finally {
			setIsSubmitting(false)
		}
	}

	const adjustImportance = (direction: 'up' | 'down') => {
		const newValue = direction === 'up' 
			? Math.min(formData.importance + 1, 10)
			: Math.max(formData.importance - 1, 1)
		
		setFormData(prev => ({ ...prev, importance: newValue }))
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
				className="bg-white dark:bg-gray-800 rounded-2xl shadow-2xl w-full max-w-2xl max-h-[90vh] overflow-y-auto"
			>
				{/* Header */}
				<div className="flex items-center justify-between p-6 border-b border-gray-200 dark:border-gray-700">
					<div className="flex items-center space-x-3">
						<div className="w-10 h-10 bg-gradient-to-r from-green-500 to-blue-600 rounded-xl flex items-center justify-center">
							<PlusIcon className="w-6 h-6 text-white" />
						</div>
						<div>
							<h2 className="text-xl font-bold text-gray-900 dark:text-white">
								Create New Task
							</h2>
							<p className="text-sm text-gray-500 dark:text-gray-400">
								AI-powered task creation and prioritization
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

				<form onSubmit={handleSubmit} className="p-6 space-y-6">
					{/* AI Suggestions */}
					{aiSuggestions && (
						<motion.div
							initial={{ opacity: 0, y: -10 }}
							animate={{ opacity: 1, y: 0 }}
							className="bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg p-4"
						>
							<div className="flex items-start justify-between">
								<div className="flex-1">
									<h3 className="text-sm font-medium text-blue-900 dark:text-blue-100 mb-2">
										🤖 AI Suggestions
									</h3>
									<p className="text-sm text-blue-700 dark:text-blue-300 mb-3">
										{aiSuggestions.reasoning}
									</p>
									<div className="flex items-center space-x-4 text-sm">
										<span className="text-blue-600 dark:text-blue-400">
											Priority: <strong>{aiSuggestions.priority}</strong>
										</span>
										<span className="text-blue-600 dark:text-blue-400">
											Importance: <strong>{aiSuggestions.importance}/10</strong>
										</span>
										<span className="text-blue-600 dark:text-blue-400">
											Duration: <strong>{aiSuggestions.estimated_duration}min</strong>
										</span>
									</div>
								</div>
								<button
									type="button"
									onClick={applyAISuggestions}
									className="px-3 py-1 bg-blue-500 hover:bg-blue-600 text-white text-xs rounded-lg transition-colors"
								>
									Apply
								</button>
							</div>
						</motion.div>
					)}

					{/* Task Title */}
					<div>
						<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
							Task Title *
						</label>
						<input
							type="text"
							value={formData.title}
							onChange={(e) => handleInputChange('title', e.target.value)}
							required
							className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white placeholder-gray-500 dark:placeholder-gray-400 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
							placeholder="What needs to be done?"
						/>
					</div>

					{/* Description */}
					<div>
						<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
							Description
						</label>
						<textarea
							value={formData.description}
							onChange={(e) => handleInputChange('description', e.target.value)}
							rows={3}
							className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white placeholder-gray-500 dark:placeholder-gray-400 focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
							placeholder="Provide more details about this task..."
						/>
					</div>

					{/* Category and Priority */}
					<div className="grid grid-cols-2 gap-4">
						<div>
							<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
								Category
							</label>
							<select
								value={formData.category}
								onChange={(e) => handleInputChange('category', e.target.value)}
								className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-blue-500 focus:border-transparent"
							>
								{categories.map(category => (
									<option key={category.id} value={category.id}>
										{category.icon} {category.label}
									</option>
								))}
							</select>
						</div>

						<div>
							<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
								Priority Level
							</label>
							<select
								value={formData.priority}
								onChange={(e) => handleInputChange('priority', e.target.value)}
								className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-blue-500 focus:border-transparent"
							>
								{priorityLevels.map(level => (
									<option key={level.id} value={level.id}>
										{level.label} - {level.description}
									</option>
								))}
							</select>
						</div>
					</div>

					{/* Importance Rating */}
					<div>
						<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
							Importance Rating: {formData.importance}/10
						</label>
						<div className="flex items-center space-x-4">
							<button
								type="button"
								onClick={() => adjustImportance('down')}
								className="p-2 bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 rounded-lg transition-colors"
							>
								<ArrowDownIcon className="w-4 h-4 text-gray-600 dark:text-gray-300" />
							</button>
							
							<div className="flex-1 bg-gray-200 dark:bg-gray-700 rounded-full h-3">
								<div 
									className="bg-gradient-to-r from-red-500 via-yellow-500 to-green-500 h-3 rounded-full transition-all duration-300"
									style={{ width: `${(formData.importance / 10) * 100}%` }}
								/>
							</div>
							
							<button
								type="button"
								onClick={() => adjustImportance('up')}
								className="p-2 bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 rounded-lg transition-colors"
							>
								<ArrowUpIcon className="w-4 h-4 text-gray-600 dark:text-gray-300" />
							</button>
						</div>
						<p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
							{formData.importance <= 3 ? 'Low importance' : 
							 formData.importance <= 6 ? 'Medium importance' : 
							 formData.importance <= 8 ? 'High importance' : 'Critical importance'}
						</p>
					</div>

					{/* Due Date and Duration */}
					<div className="grid grid-cols-2 gap-4">
						<div>
							<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
								<CalendarIcon className="w-4 h-4 inline mr-1" />
								Due Date
							</label>
							<input
								type="datetime-local"
								value={formData.due_date}
								onChange={(e) => handleInputChange('due_date', e.target.value)}
								className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-blue-500 focus:border-transparent"
							/>
						</div>

						<div>
							<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
								<ClockIcon className="w-4 h-4 inline mr-1" />
								Estimated Duration (minutes)
							</label>
							<input
								type="number"
								min="5"
								max="480"
								step="5"
								value={formData.estimated_duration}
								onChange={(e) => handleInputChange('estimated_duration', parseInt(e.target.value))}
								className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-blue-500 focus:border-transparent"
							/>
						</div>
					</div>

					{/* Tags */}
					<div>
						<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
							<TagIcon className="w-4 h-4 inline mr-1" />
							Tags
						</label>
						<div className="flex items-center space-x-2 mb-3">
							<input
								type="text"
								value={currentTag}
								onChange={(e) => setCurrentTag(e.target.value)}
								onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addTag())}
								className="flex-1 px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white placeholder-gray-500 dark:placeholder-gray-400 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
								placeholder="Add a tag..."
							/>
							<button
								type="button"
								onClick={addTag}
								className="px-4 py-2 bg-blue-500 hover:bg-blue-600 text-white rounded-lg transition-colors"
							>
								Add
							</button>
						</div>
						
						{formData.tags.length > 0 && (
							<div className="flex flex-wrap gap-2">
								{formData.tags.map((tag, index) => (
									<span
										key={index}
										className="inline-flex items-center px-3 py-1 bg-blue-100 dark:bg-blue-900/30 text-blue-800 dark:text-blue-200 text-sm rounded-full"
									>
										{tag}
										<button
											type="button"
											onClick={() => removeTag(tag)}
											className="ml-2 hover:text-blue-600 dark:hover:text-blue-300"
										>
											<XMarkIcon className="w-3 h-3" />
										</button>
									</span>
								))}
							</div>
						)}
					</div>

					{/* Submit Buttons */}
					<div className="flex items-center justify-end space-x-3 pt-6 border-t border-gray-200 dark:border-gray-700">
						<button
							type="button"
							onClick={onClose}
							className="px-6 py-3 text-gray-600 dark:text-gray-400 hover:text-gray-800 dark:hover:text-gray-200 transition-colors"
						>
							Cancel
						</button>
						<button
							type="submit"
							disabled={!formData.title.trim() || isSubmitting}
							className="px-6 py-3 bg-gradient-to-r from-green-500 to-blue-600 hover:from-green-600 hover:to-blue-700 disabled:from-gray-300 disabled:to-gray-400 disabled:cursor-not-allowed text-white font-medium rounded-lg transition-all duration-200 shadow-lg hover:shadow-xl"
						>
							{isSubmitting ? (
								<div className="flex items-center">
									<div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin mr-2"></div>
									Creating...
								</div>
							) : (
								<div className="flex items-center">
									<CheckCircleIcon className="w-5 h-5 mr-2" />
									Create Task
								</div>
							)}
						</button>
					</div>
				</form>
			</motion.div>
		</motion.div>
	)
}

export default TaskIntakeForm

import React, { useState, useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
	DocumentTextIcon,
	DocumentArrowUpIcon,
	SparklesIcon,
	XMarkIcon,
	EyeIcon,
	ShareIcon,
	TrashIcon,
	MagnifyingGlassIcon,
	ClockIcon,
	TagIcon,
	ArrowPathIcon,
	CheckCircleIcon,
	ExclamationTriangleIcon,
	DocumentIcon,
	PhotoIcon,
	TableCellsIcon
} from '@heroicons/react/24/outline'
import { toast } from '../utils/toast'
import api from '../lib/api'

interface DocumentSummary {
	id: string
	title: string
	original_filename: string
	file_type: string
	file_size: number
	upload_date: string
	summary: string
	key_points: string[]
	extracted_text: string
	metadata: {
		page_count?: number
		word_count: number
		language: string
		authors?: string[]
		created_date?: string
		modified_date?: string
	}
	tags: string[]
	category: string
	processing_status: 'processing' | 'completed' | 'failed'
	processing_time?: number
	confidence_score: number
	related_documents?: string[]
	ai_insights: {
		main_topic: string
		sentiment: 'positive' | 'neutral' | 'negative'
		urgency_level: 'low' | 'medium' | 'high'
		action_items: string[]
		questions_answered: string[]
	}
}

interface DocumentSummariesProps {
	isOpen: boolean
	onClose: () => void
}

const DocumentSummaries: React.FC<DocumentSummariesProps> = ({ isOpen, onClose }) => {
	const [summaries, setSummaries] = useState<DocumentSummary[]>([])
	const [isLoading, setIsLoading] = useState(false)
	const [isUploading, setIsUploading] = useState(false)
	const [selectedSummary, setSelectedSummary] = useState<DocumentSummary | null>(null)
	const [searchQuery, setSearchQuery] = useState('')
	const [filterCategory, setFilterCategory] = useState('all')
	const [uploadProgress, setUploadProgress] = useState(0)
	const fileInputRef = useRef<HTMLInputElement>(null)

	const categories = [
		{ id: 'all', label: 'All Documents', count: summaries.length },
		{ id: 'work', label: 'Work Documents', count: summaries.filter(s => s.category === 'work').length },
		{ id: 'personal', label: 'Personal', count: summaries.filter(s => s.category === 'personal').length },
		{ id: 'legal', label: 'Legal', count: summaries.filter(s => s.category === 'legal').length },
		{ id: 'financial', label: 'Financial', count: summaries.filter(s => s.category === 'financial').length },
		{ id: 'research', label: 'Research', count: summaries.filter(s => s.category === 'research').length }
	]

	useEffect(() => {
		if (isOpen) {
			loadSummaries()
		}
	}, [isOpen])

	const loadSummaries = async () => {
		setIsLoading(true)
		try {
			const response = await api.get('/api/v1/document-summaries/')
			setSummaries(response.data)
		} catch (error) {
			console.error('Error loading summaries:', error)
			// Generate mock data for demo
			setSummaries(generateMockSummaries())
		} finally {
			setIsLoading(false)
		}
	}

	const generateMockSummaries = (): DocumentSummary[] => {
		return [
			{
				id: 'summary_1',
				title: 'Q4 Financial Report',
				original_filename: 'Q4_Financial_Report_2024.pdf',
				file_type: 'PDF',
				file_size: 2048576,
				upload_date: '2024-12-10T09:00:00Z',
				summary: 'This comprehensive financial report covers Q4 2024 performance, showing strong revenue growth of 15% year-over-year. Key highlights include increased market share in enterprise segment, successful product launches, and improved operational efficiency.',
				key_points: [
					'Revenue increased 15% YoY to $2.4M',
					'Enterprise segment grew 23%',
					'New product line contributed $400K',
					'Operating margin improved to 18%',
					'Customer acquisition cost decreased 12%'
				],
				extracted_text: 'Q4 2024 Financial Report Executive Summary...',
				metadata: {
					page_count: 45,
					word_count: 12500,
					language: 'en',
					authors: ['Finance Team', 'CFO'],
					created_date: '2024-12-01',
					modified_date: '2024-12-10'
				},
				tags: ['finance', 'quarterly', 'revenue', 'growth'],
				category: 'financial',
				processing_status: 'completed',
				processing_time: 12.5,
				confidence_score: 0.94,
				ai_insights: {
					main_topic: 'Financial Performance Analysis',
					sentiment: 'positive',
					urgency_level: 'medium',
					action_items: [
						'Review budget allocation for Q1 2025',
						'Prepare investor presentation',
						'Update financial projections'
					],
					questions_answered: [
						'What was the revenue growth?',
						'Which segment performed best?',
						'What are the key financial metrics?'
					]
				}
			},
			{
				id: 'summary_2',
				title: 'Product Requirements Document',
				original_filename: 'PRD_AI_Secretary_v2.docx',
				file_type: 'DOCX',
				file_size: 1536000,
				upload_date: '2024-12-08T14:30:00Z',
				summary: 'Detailed product requirements for AI Secretary v2.0, outlining new features including contextual reminders, document processing, and enhanced AI capabilities. Includes user stories, technical specifications, and implementation timeline.',
				key_points: [
					'15 new features planned for v2.0',
					'Timeline: 6-month development cycle',
					'Focus on AI-powered automation',
					'Enhanced user experience design',
					'Integration with 10+ third-party services'
				],
				extracted_text: 'Product Requirements Document AI Secretary v2.0...',
				metadata: {
					page_count: 28,
					word_count: 8500,
					language: 'en',
					authors: ['Product Team', 'Engineering Lead'],
					created_date: '2024-11-15',
					modified_date: '2024-12-08'
				},
				tags: ['product', 'requirements', 'ai', 'features'],
				category: 'work',
				processing_status: 'completed',
				processing_time: 8.2,
				confidence_score: 0.91,
				ai_insights: {
					main_topic: 'Product Development Planning',
					sentiment: 'positive',
					urgency_level: 'high',
					action_items: [
						'Review technical feasibility',
						'Estimate development resources',
						'Create detailed user stories'
					],
					questions_answered: [
						'What are the key features?',
						'What is the development timeline?',
						'What resources are needed?'
					]
				}
			},
			{
				id: 'summary_3',
				title: 'Contract Agreement - Vendor Services',
				original_filename: 'Vendor_Contract_2024.pdf',
				file_type: 'PDF',
				file_size: 1024000,
				upload_date: '2024-12-05T11:15:00Z',
				summary: 'Service agreement with TechVendor Inc. for cloud infrastructure services. Includes terms for data processing, security requirements, service level agreements, and pricing structure for the next 24 months.',
				key_points: [
					'24-month service agreement',
					'99.9% uptime SLA guarantee',
					'Data processing compliance (GDPR)',
					'Monthly cost: $5,000',
					'Automatic renewal clause'
				],
				extracted_text: 'SERVICE AGREEMENT This Agreement is made...',
				metadata: {
					page_count: 12,
					word_count: 4200,
					language: 'en',
					authors: ['Legal Team', 'Procurement'],
					created_date: '2024-11-20',
					modified_date: '2024-12-05'
				},
				tags: ['contract', 'vendor', 'legal', 'services'],
				category: 'legal',
				processing_status: 'completed',
				processing_time: 5.8,
				confidence_score: 0.88,
				ai_insights: {
					main_topic: 'Legal Contract Review',
					sentiment: 'neutral',
					urgency_level: 'medium',
					action_items: [
						'Review renewal terms',
						'Verify compliance requirements',
						'Schedule contract review meeting'
					],
					questions_answered: [
						'What are the key terms?',
						'What is the contract duration?',
						'What are the compliance requirements?'
					]
				}
			}
		]
	}

	const handleFileUpload = async (files: FileList) => {
		if (!files.length) return

		const file = files[0]
		const maxSize = 50 * 1024 * 1024 // 50MB

		if (file.size > maxSize) {
			toast.error('File size must be less than 50MB')
			return
		}

		setIsUploading(true)
		setUploadProgress(0)

		try {
			const formData = new FormData()
			formData.append('file', file)
			formData.append('category', 'work') // Default category

			// Simulate upload progress
			const progressInterval = setInterval(() => {
				setUploadProgress(prev => {
					if (prev >= 90) {
						clearInterval(progressInterval)
						return 90
					}
					return prev + 10
				})
			}, 200)

			const response = await api.post('/api/v1/document-summaries/upload', formData, {
				headers: {
					'Content-Type': 'multipart/form-data'
				}
			})

			clearInterval(progressInterval)
			setUploadProgress(100)

			setSummaries(prev => [response.data, ...prev])
			toast.success(`Document "${file.name}" uploaded and processed successfully!`)
			
			// Reset file input
			if (fileInputRef.current) {
				fileInputRef.current.value = ''
			}
		} catch (error) {
			console.error('Error uploading file:', error)
			toast.error('Failed to upload document')
		} finally {
			setIsUploading(false)
			setUploadProgress(0)
		}
	}

	const deleteSummary = async (id: string) => {
		try {
			await api.delete(`/api/v1/document-summaries/${id}`)
			setSummaries(prev => prev.filter(s => s.id !== id))
			toast.success('Document summary deleted successfully!')
		} catch (error) {
			console.error('Error deleting summary:', error)
			toast.error('Failed to delete document summary')
		}
	}

	const getFileIcon = (fileType: string) => {
		switch (fileType.toLowerCase()) {
			case 'pdf': return <DocumentTextIcon className="w-6 h-6 text-red-500" />
			case 'docx':
			case 'doc': return <DocumentTextIcon className="w-6 h-6 text-blue-500" />
			case 'xlsx':
			case 'xls': return <TableCellsIcon className="w-6 h-6 text-green-500" />
			case 'pptx':
			case 'ppt': return <DocumentIcon className="w-6 h-6 text-orange-500" />
			case 'jpg':
			case 'jpeg':
			case 'png': return <PhotoIcon className="w-6 h-6 text-purple-500" />
			default: return <DocumentIcon className="w-6 h-6 text-gray-500" />
		}
	}

	const getStatusColor = (status: string) => {
		switch (status) {
			case 'completed': return 'text-green-600 bg-green-100 dark:text-green-400 dark:bg-green-900/20'
			case 'processing': return 'text-yellow-600 bg-yellow-100 dark:text-yellow-400 dark:bg-yellow-900/20'
			case 'failed': return 'text-red-600 bg-red-100 dark:text-red-400 dark:bg-red-900/20'
			default: return 'text-gray-600 bg-gray-100 dark:text-gray-400 dark:bg-gray-900/20'
		}
	}

	const getSentimentColor = (sentiment: string) => {
		switch (sentiment) {
			case 'positive': return 'text-green-600 bg-green-100 dark:text-green-400 dark:bg-green-900/20'
			case 'negative': return 'text-red-600 bg-red-100 dark:text-red-400 dark:bg-red-900/20'
			case 'neutral': return 'text-gray-600 bg-gray-100 dark:text-gray-400 dark:bg-gray-900/20'
			default: return 'text-gray-600 bg-gray-100 dark:text-gray-400 dark:bg-gray-900/20'
		}
	}

	const formatFileSize = (bytes: number) => {
		const sizes = ['Bytes', 'KB', 'MB', 'GB']
		if (bytes === 0) return '0 Bytes'
		const i = Math.floor(Math.log(bytes) / Math.log(1024))
		return Math.round(bytes / Math.pow(1024, i) * 100) / 100 + ' ' + sizes[i]
	}

	const filteredSummaries = summaries.filter(summary => {
		const matchesSearch = summary.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
			summary.summary.toLowerCase().includes(searchQuery.toLowerCase()) ||
			summary.tags.some(tag => tag.toLowerCase().includes(searchQuery.toLowerCase()))
		
		const matchesCategory = filterCategory === 'all' || summary.category === filterCategory
		
		return matchesSearch && matchesCategory
	})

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
				className="bg-white dark:bg-gray-800 rounded-2xl shadow-2xl w-full max-w-7xl max-h-[90vh] overflow-y-auto"
			>
				{/* Header */}
				<div className="flex items-center justify-between p-6 border-b border-gray-200 dark:border-gray-700">
					<div className="flex items-center space-x-3">
						<div className="w-10 h-10 bg-gradient-to-r from-emerald-500 to-teal-600 rounded-xl flex items-center justify-center">
							<DocumentTextIcon className="w-6 h-6 text-white" />
						</div>
						<div>
							<h2 className="text-xl font-bold text-gray-900 dark:text-white">
								Document Summaries
							</h2>
							<p className="text-sm text-gray-500 dark:text-gray-400">
								AI-powered document analysis and summarization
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
					{!selectedSummary ? (
						<div className="space-y-6">
							{/* Upload Area */}
							<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-6">
								<div className="text-center">
									<DocumentArrowUpIcon className="w-12 h-12 text-gray-400 mx-auto mb-4" />
									<h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
										Upload Documents for AI Analysis
									</h3>
									<p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
										Supported formats: PDF, DOCX, TXT, XLSX, PPTX (Max 50MB)
									</p>
									
									<input
										ref={fileInputRef}
										type="file"
										accept=".pdf,.docx,.doc,.txt,.xlsx,.xls,.pptx,.ppt"
										onChange={(e) => e.target.files && handleFileUpload(e.target.files)}
										className="hidden"
									/>
									
									<button
										onClick={() => fileInputRef.current?.click()}
										disabled={isUploading}
										className="px-6 py-3 bg-emerald-500 hover:bg-emerald-600 disabled:bg-gray-300 disabled:cursor-not-allowed text-white rounded-lg transition-colors"
									>
										{isUploading ? 'Processing...' : 'Choose File'}
									</button>
									
									{isUploading && (
										<div className="mt-4">
											<div className="w-full bg-gray-200 dark:bg-gray-600 rounded-full h-2">
												<div 
													className="bg-emerald-500 h-2 rounded-full transition-all duration-300"
													style={{ width: `${uploadProgress}%` }}
												></div>
											</div>
											<p className="text-sm text-gray-600 dark:text-gray-400 mt-2">
												{uploadProgress}% complete
											</p>
										</div>
									)}
								</div>
							</div>

							{/* Filters */}
							<div className="flex items-center justify-between">
								<div className="flex items-center space-x-4">
									<div className="relative">
										<MagnifyingGlassIcon className="w-5 h-5 text-gray-400 absolute left-3 top-1/2 transform -translate-y-1/2" />
										<input
											type="text"
											value={searchQuery}
											onChange={(e) => setSearchQuery(e.target.value)}
											placeholder="Search documents..."
											className="pl-10 pr-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white placeholder-gray-500 focus:ring-2 focus:ring-emerald-500 focus:border-transparent"
										/>
									</div>
									
									<div className="flex space-x-2">
										{categories.map((category) => (
											<button
												key={category.id}
												onClick={() => setFilterCategory(category.id)}
												className={`px-3 py-1 rounded-full text-sm font-medium transition-colors ${
													filterCategory === category.id
														? 'bg-emerald-500 text-white'
														: 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600'
												}`}
											>
												{category.label} ({category.count})
											</button>
										))}
									</div>
								</div>
								
								<button
									onClick={loadSummaries}
									disabled={isLoading}
									className="flex items-center space-x-2 px-4 py-2 bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 text-gray-700 dark:text-gray-300 rounded-lg transition-colors disabled:opacity-50"
								>
									<ArrowPathIcon className={`w-4 h-4 ${isLoading ? 'animate-spin' : ''}`} />
									<span>Refresh</span>
								</button>
							</div>

							{/* Documents List */}
							{isLoading ? (
								<div className="flex items-center justify-center py-12">
									<div className="w-8 h-8 border-4 border-emerald-500 border-t-transparent rounded-full animate-spin mr-4"></div>
									<p className="text-lg text-gray-600 dark:text-gray-300">Loading documents...</p>
								</div>
							) : filteredSummaries.length > 0 ? (
								<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
									{filteredSummaries.map((summary) => (
										<motion.div
											key={summary.id}
											initial={{ opacity: 0, y: 20 }}
											animate={{ opacity: 1, y: 0 }}
											className="bg-white dark:bg-gray-700 rounded-xl p-6 border border-gray-200 dark:border-gray-600 hover:shadow-lg transition-shadow cursor-pointer"
											onClick={() => setSelectedSummary(summary)}
										>
											<div className="flex items-start justify-between mb-4">
												<div className="flex items-center space-x-3">
													{getFileIcon(summary.file_type)}
													<div>
														<h4 className="font-semibold text-gray-900 dark:text-white text-sm">
															{summary.title}
														</h4>
														<p className="text-xs text-gray-500 dark:text-gray-400">
															{summary.original_filename}
														</p>
													</div>
												</div>
												<div className="flex space-x-1">
													<button
														onClick={(e) => {
															e.stopPropagation()
															setSelectedSummary(summary)
														}}
														className="p-1 hover:bg-gray-100 dark:hover:bg-gray-600 rounded transition-colors"
														title="View Details"
													>
														<EyeIcon className="w-4 h-4 text-gray-500" />
													</button>
													<button
														onClick={(e) => {
															e.stopPropagation()
															deleteSummary(summary.id)
														}}
														className="p-1 hover:bg-red-100 dark:hover:bg-red-900/20 rounded transition-colors"
														title="Delete"
													>
														<TrashIcon className="w-4 h-4 text-red-500" />
													</button>
												</div>
											</div>
											
											<p className="text-sm text-gray-600 dark:text-gray-400 mb-4 line-clamp-3">
												{summary.summary}
											</p>
											
											<div className="space-y-2">
												<div className="flex items-center justify-between text-xs text-gray-500 dark:text-gray-400">
													<span>{formatFileSize(summary.file_size)}</span>
													<span>{summary.metadata.word_count} words</span>
												</div>
												
												<div className="flex items-center space-x-2">
													<span className={`px-2 py-1 text-xs font-medium rounded-full ${getStatusColor(summary.processing_status)}`}>
														{summary.processing_status}
													</span>
													<span className={`px-2 py-1 text-xs font-medium rounded-full ${getSentimentColor(summary.ai_insights.sentiment)}`}>
														{summary.ai_insights.sentiment}
													</span>
													<span className="px-2 py-1 bg-gray-100 dark:bg-gray-600 text-gray-700 dark:text-gray-300 text-xs rounded">
														{summary.category}
													</span>
												</div>
												
												<div className="flex flex-wrap gap-1">
													{summary.tags.slice(0, 3).map((tag) => (
														<span key={tag} className="px-2 py-1 bg-emerald-100 dark:bg-emerald-900/20 text-emerald-700 dark:text-emerald-400 text-xs rounded">
															{tag}
														</span>
													))}
													{summary.tags.length > 3 && (
														<span className="px-2 py-1 bg-gray-100 dark:bg-gray-600 text-gray-600 dark:text-gray-400 text-xs rounded">
															+{summary.tags.length - 3}
														</span>
													)}
												</div>
											</div>
										</motion.div>
									))}
								</div>
							) : (
								<div className="text-center py-12">
									<DocumentTextIcon className="w-16 h-16 text-gray-300 dark:text-gray-600 mx-auto mb-4" />
									<p className="text-lg text-gray-600 dark:text-gray-300 mb-2">No documents found</p>
									<p className="text-sm text-gray-500 dark:text-gray-400">
										Upload your first document to get started with AI-powered summaries
									</p>
								</div>
							)}
						</div>
					) : (
						/* Document Detail View */
						<div className="space-y-6">
							{/* Header */}
							<div className="flex items-start justify-between">
								<div className="flex items-center space-x-4">
									{getFileIcon(selectedSummary.file_type)}
									<div>
										<h3 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">
											{selectedSummary.title}
										</h3>
										<div className="flex items-center space-x-4 text-sm text-gray-600 dark:text-gray-400">
											<span>{selectedSummary.original_filename}</span>
											<span>•</span>
											<span>{formatFileSize(selectedSummary.file_size)}</span>
											<span>•</span>
											<span>{selectedSummary.metadata.word_count} words</span>
											<span>•</span>
											<span>{selectedSummary.metadata.page_count} pages</span>
										</div>
									</div>
								</div>
								<div className="flex space-x-2">
									<button
										onClick={() => {/* Download original file */}}
										className="flex items-center space-x-2 px-4 py-2 bg-blue-500 hover:bg-blue-600 text-white rounded-lg transition-colors"
									>
										<svg className="w-4 h-4" fill="none" stroke="currentColor" strokeWidth={2} viewBox="0 0 24 24">
											<path strokeLinecap="round" strokeLinejoin="round" d="M4 16v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2M7 10l5 5 5-5M12 15V3" />
										</svg>
										<span>Download</span>
									</button>
									<button
										onClick={() => {/* Share document */}}
										className="flex items-center space-x-2 px-4 py-2 bg-green-500 hover:bg-green-600 text-white rounded-lg transition-colors"
									>
										<ShareIcon className="w-4 h-4" />
										<span>Share</span>
									</button>
									<button
										onClick={() => setSelectedSummary(null)}
										className="px-4 py-2 bg-gray-500 hover:bg-gray-600 text-white rounded-lg transition-colors"
									>
										Back
									</button>
								</div>
							</div>

							{/* Content Grid */}
							<div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
								{/* Left Column - Summary & Key Points */}
								<div className="lg:col-span-2 space-y-6">
									{/* AI Summary */}
									<div className="bg-gradient-to-br from-emerald-50 to-teal-50 dark:from-emerald-900/20 dark:to-teal-900/20 rounded-xl p-6 border border-emerald-200 dark:border-emerald-800">
										<h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
											<SparklesIcon className="w-5 h-5 text-emerald-500 mr-2" />
											AI Summary
										</h4>
										<p className="text-gray-700 dark:text-gray-300 leading-relaxed">
											{selectedSummary.summary}
										</p>
									</div>

									{/* Key Points */}
									<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-6">
										<h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
											Key Points
										</h4>
										<ul className="space-y-2">
											{selectedSummary.key_points.map((point, index) => (
												<li key={index} className="flex items-start space-x-3">
													<CheckCircleIcon className="w-5 h-5 text-emerald-500 mt-0.5 flex-shrink-0" />
													<span className="text-gray-700 dark:text-gray-300">{point}</span>
												</li>
											))}
										</ul>
									</div>

									{/* Action Items */}
									{selectedSummary.ai_insights.action_items.length > 0 && (
										<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-6">
											<h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
												Action Items
											</h4>
											<ul className="space-y-2">
												{selectedSummary.ai_insights.action_items.map((item, index) => (
													<li key={index} className="flex items-start space-x-3">
														<input type="checkbox" className="mt-1 rounded border-gray-300 text-emerald-600 focus:ring-emerald-500" />
														<span className="text-gray-700 dark:text-gray-300">{item}</span>
													</li>
												))}
											</ul>
										</div>
									)}
								</div>

								{/* Right Column - Metadata & Insights */}
								<div className="space-y-6">
									{/* AI Insights */}
									<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-6">
										<h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
											AI Insights
										</h4>
										<div className="space-y-4">
											<div>
												<h5 className="font-medium text-gray-900 dark:text-white mb-1">Main Topic</h5>
												<p className="text-sm text-gray-600 dark:text-gray-400">
													{selectedSummary.ai_insights.main_topic}
												</p>
											</div>
											<div>
												<h5 className="font-medium text-gray-900 dark:text-white mb-1">Sentiment</h5>
												<span className={`px-2 py-1 text-xs font-medium rounded-full ${getSentimentColor(selectedSummary.ai_insights.sentiment)}`}>
													{selectedSummary.ai_insights.sentiment}
												</span>
											</div>
											<div>
												<h5 className="font-medium text-gray-900 dark:text-white mb-1">Urgency Level</h5>
												<span className={`px-2 py-1 text-xs font-medium rounded-full ${
													selectedSummary.ai_insights.urgency_level === 'high' 
														? 'text-red-600 bg-red-100 dark:text-red-400 dark:bg-red-900/20'
														: selectedSummary.ai_insights.urgency_level === 'medium'
														? 'text-yellow-600 bg-yellow-100 dark:text-yellow-400 dark:bg-yellow-900/20'
														: 'text-green-600 bg-green-100 dark:text-green-400 dark:bg-green-900/20'
												}`}>
													{selectedSummary.ai_insights.urgency_level}
												</span>
											</div>
											<div>
												<h5 className="font-medium text-gray-900 dark:text-white mb-1">Confidence Score</h5>
												<div className="flex items-center space-x-2">
													<div className="flex-1 bg-gray-200 dark:bg-gray-600 rounded-full h-2">
														<div 
															className="bg-emerald-500 h-2 rounded-full"
															style={{ width: `${selectedSummary.confidence_score * 100}%` }}
														></div>
													</div>
													<span className="text-sm text-gray-600 dark:text-gray-400">
														{Math.round(selectedSummary.confidence_score * 100)}%
													</span>
												</div>
											</div>
										</div>
									</div>

									{/* Document Metadata */}
									<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-6">
										<h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
											Document Info
										</h4>
										<div className="space-y-2 text-sm">
											<div className="flex justify-between">
												<span className="text-gray-600 dark:text-gray-400">Type:</span>
												<span className="text-gray-900 dark:text-white">{selectedSummary.file_type}</span>
											</div>
											<div className="flex justify-between">
												<span className="text-gray-600 dark:text-gray-400">Size:</span>
												<span className="text-gray-900 dark:text-white">{formatFileSize(selectedSummary.file_size)}</span>
											</div>
											<div className="flex justify-between">
												<span className="text-gray-600 dark:text-gray-400">Pages:</span>
												<span className="text-gray-900 dark:text-white">{selectedSummary.metadata.page_count}</span>
											</div>
											<div className="flex justify-between">
												<span className="text-gray-600 dark:text-gray-400">Words:</span>
												<span className="text-gray-900 dark:text-white">{selectedSummary.metadata.word_count}</span>
											</div>
											<div className="flex justify-between">
												<span className="text-gray-600 dark:text-gray-400">Language:</span>
												<span className="text-gray-900 dark:text-white">{selectedSummary.metadata.language}</span>
											</div>
											<div className="flex justify-between">
												<span className="text-gray-600 dark:text-gray-400">Processing Time:</span>
												<span className="text-gray-900 dark:text-white">{selectedSummary.processing_time}s</span>
											</div>
										</div>
									</div>

									{/* Tags */}
									<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-6">
										<h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
											Tags
										</h4>
										<div className="flex flex-wrap gap-2">
											{selectedSummary.tags.map((tag) => (
												<span key={tag} className="px-3 py-1 bg-emerald-100 dark:bg-emerald-900/20 text-emerald-700 dark:text-emerald-400 text-sm rounded-full">
													{tag}
												</span>
											))}
										</div>
									</div>
								</div>
							</div>
						</div>
					)}
				</div>
			</motion.div>
		</motion.div>
	)
}

export default DocumentSummaries

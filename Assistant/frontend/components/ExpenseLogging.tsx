import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
	CurrencyDollarIcon,
	ReceiptPercentIcon,
	PlusIcon,
	XMarkIcon,
	EyeIcon,
	PencilIcon,
	TrashIcon,
	MagnifyingGlassIcon,
	CalendarIcon,
	TagIcon,
	ArrowPathIcon,
	CheckCircleIcon,
	ExclamationTriangleIcon,
	DocumentTextIcon,
	PhotoIcon,
	ChartBarIcon,
	BanknotesIcon,
	CreditCardIcon,
	BuildingOfficeIcon,
	TruckIcon,
	HomeIcon,
	ShoppingBagIcon,
	AcademicCapIcon,
	HeartIcon,
	WrenchScrewdriverIcon
} from '@heroicons/react/24/outline'
import { toast } from '../utils/toast'
import api from '../lib/api'

interface Expense {
	id: string
	amount: number
	currency: string
	description: string
	category: string
	subcategory?: string
	date: string
	merchant: string
	location?: string
	payment_method: string
	receipt_image?: string
	receipt_text?: string
	status: 'pending' | 'approved' | 'rejected' | 'reimbursed'
	created_at: string
	updated_at: string
	tags: string[]
	notes?: string
	project?: string
	client?: string
	expense_type: 'business' | 'personal' | 'mixed'
	reimbursable: boolean
	receipt_source: 'email' | 'manual' | 'ocr' | 'api'
	confidence_score: number
	ai_extracted: boolean
	duplicate_of?: string
	attachments?: string[]
}

interface ExpenseAnalytics {
	total_expenses: number
	total_amount: number
	average_expense: number
	expenses_by_category: Record<string, { count: number; amount: number }>
	expenses_by_month: Record<string, { count: number; amount: number }>
	top_merchants: Array<{ name: string; count: number; amount: number }>
	payment_methods: Record<string, { count: number; amount: number }>
	reimbursement_rate: number
	duplicate_rate: number
}

interface ExpenseLoggingProps {
	isOpen: boolean
	onClose: () => void
}

const ExpenseLogging: React.FC<ExpenseLoggingProps> = ({ isOpen, onClose }) => {
	const [expenses, setExpenses] = useState<Expense[]>([])
	const [isLoading, setIsLoading] = useState(false)
	const [isCreating, setIsCreating] = useState(false)
	const [selectedExpense, setSelectedExpense] = useState<Expense | null>(null)
	const [showCreateForm, setShowCreateForm] = useState(false)
	const [searchQuery, setSearchQuery] = useState('')
	const [filterCategory, setFilterCategory] = useState('all')
	const [filterStatus, setFilterStatus] = useState('all')
	const [analytics, setAnalytics] = useState<ExpenseAnalytics | null>(null)
	const [showAnalytics, setShowAnalytics] = useState(false)

	const categories = [
		{ id: 'all', label: 'All Categories', icon: ChartBarIcon, color: 'gray' },
		{ id: 'travel', label: 'Travel', icon: TruckIcon, color: 'blue' },
		{ id: 'meals', label: 'Meals & Entertainment', icon: ShoppingBagIcon, color: 'green' },
		{ id: 'office', label: 'Office Supplies', icon: BuildingOfficeIcon, color: 'purple' },
		{ id: 'software', label: 'Software & Subscriptions', icon: AcademicCapIcon, color: 'indigo' },
		{ id: 'utilities', label: 'Utilities', icon: HomeIcon, color: 'yellow' },
		{ id: 'healthcare', label: 'Healthcare', icon: HeartIcon, color: 'red' },
		{ id: 'maintenance', label: 'Maintenance', icon: WrenchScrewdriverIcon, color: 'orange' },
		{ id: 'other', label: 'Other', icon: TagIcon, color: 'gray' }
	]

	const statuses = [
		{ id: 'all', label: 'All Status', color: 'gray' },
		{ id: 'pending', label: 'Pending', color: 'yellow' },
		{ id: 'approved', label: 'Approved', color: 'green' },
		{ id: 'rejected', label: 'Rejected', color: 'red' },
		{ id: 'reimbursed', label: 'Reimbursed', color: 'blue' }
	]

	// Form state
	const [formData, setFormData] = useState({
		amount: '',
		currency: 'USD',
		description: '',
		category: 'other',
		subcategory: '',
		date: new Date().toISOString().split('T')[0],
		merchant: '',
		location: '',
		payment_method: 'credit_card',
		notes: '',
		project: '',
		client: '',
		expense_type: 'business' as 'business' | 'personal' | 'mixed',
		reimbursable: true,
		tags: [] as string[]
	})

	useEffect(() => {
		if (isOpen) {
			loadExpenses()
			loadAnalytics()
		}
	}, [isOpen])

	const loadExpenses = async () => {
		setIsLoading(true)
		try {
			const response = await api.get('/api/v1/expense-logging/')
			setExpenses(response.data)
		} catch (error) {
			console.error('Error loading expenses:', error)
			// Generate mock data for demo
			setExpenses(generateMockExpenses())
		} finally {
			setIsLoading(false)
		}
	}

	const generateMockExpenses = (): Expense[] => {
		return [
			{
				id: 'expense_1',
				amount: 45.67,
				currency: 'USD',
				description: 'Business lunch with client',
				category: 'meals',
				subcategory: 'client_entertainment',
				date: '2024-12-14',
				merchant: 'The Bistro Downtown',
				location: 'San Francisco, CA',
				payment_method: 'credit_card',
				receipt_image: '/receipts/lunch_receipt.jpg',
				receipt_text: 'The Bistro Downtown\n123 Main St\nSan Francisco, CA\n\nBusiness Lunch - $45.67\nTax: $3.65\nTotal: $49.32',
				status: 'approved',
				created_at: '2024-12-14T12:30:00Z',
				updated_at: '2024-12-14T12:30:00Z',
				tags: ['client', 'lunch', 'business'],
				notes: 'Meeting with potential client to discuss project requirements',
				project: 'AI Secretary v2.0',
				client: 'TechCorp Inc',
				expense_type: 'business',
				reimbursable: true,
				receipt_source: 'email',
				confidence_score: 0.95,
				ai_extracted: true,
				attachments: ['receipt_lunch_20241214.pdf']
			},
			{
				id: 'expense_2',
				amount: 129.99,
				currency: 'USD',
				description: 'Monthly software subscription',
				category: 'software',
				subcategory: 'subscription',
				date: '2024-12-01',
				merchant: 'Adobe Creative Cloud',
				location: 'Online',
				payment_method: 'credit_card',
				receipt_image: '/receipts/adobe_receipt.jpg',
				receipt_text: 'Adobe Creative Cloud\nMonthly Subscription\n$129.99\nBilled on Dec 1, 2024',
				status: 'reimbursed',
				created_at: '2024-12-01T00:00:00Z',
				updated_at: '2024-12-05T10:15:00Z',
				tags: ['software', 'subscription', 'monthly'],
				notes: 'Design software for project work',
				project: 'AI Secretary v2.0',
				expense_type: 'business',
				reimbursable: true,
				receipt_source: 'email',
				confidence_score: 0.98,
				ai_extracted: true,
				attachments: ['adobe_invoice_20241201.pdf']
			},
			{
				id: 'expense_3',
				amount: 89.50,
				currency: 'USD',
				description: 'Uber ride to client meeting',
				category: 'travel',
				subcategory: 'transportation',
				date: '2024-12-13',
				merchant: 'Uber',
				location: 'San Francisco, CA',
				payment_method: 'credit_card',
				receipt_image: '/receipts/uber_receipt.jpg',
				receipt_text: 'Uber Trip\nFrom: Office\nTo: Client Office\nFare: $89.50\nTip: $10.00\nTotal: $99.50',
				status: 'pending',
				created_at: '2024-12-13T14:20:00Z',
				updated_at: '2024-12-13T14:20:00Z',
				tags: ['transportation', 'client', 'uber'],
				notes: 'Ride to client meeting downtown',
				project: 'AI Secretary v2.0',
				client: 'TechCorp Inc',
				expense_type: 'business',
				reimbursable: true,
				receipt_source: 'email',
				confidence_score: 0.92,
				ai_extracted: true,
				attachments: ['uber_receipt_20241213.pdf']
			},
			{
				id: 'expense_4',
				amount: 25.00,
				currency: 'USD',
				description: 'Office supplies - notebooks and pens',
				category: 'office',
				subcategory: 'supplies',
				date: '2024-12-12',
				merchant: 'Office Depot',
				location: 'San Francisco, CA',
				payment_method: 'credit_card',
				receipt_image: '/receipts/office_depot_receipt.jpg',
				receipt_text: 'Office Depot\nNotebooks (3x) - $15.00\nPens (2x) - $8.00\nTax: $2.00\nTotal: $25.00',
				status: 'approved',
				created_at: '2024-12-12T16:45:00Z',
				updated_at: '2024-12-12T16:45:00Z',
				tags: ['office', 'supplies', 'stationery'],
				notes: 'Basic office supplies for team',
				expense_type: 'business',
				reimbursable: true,
				receipt_source: 'manual',
				confidence_score: 1.0,
				ai_extracted: false,
				attachments: ['office_depot_receipt_20241212.pdf']
			},
			{
				id: 'expense_5',
				amount: 150.00,
				currency: 'USD',
				description: 'Team dinner after project completion',
				category: 'meals',
				subcategory: 'team_building',
				date: '2024-12-10',
				merchant: 'The Golden Dragon',
				location: 'San Francisco, CA',
				payment_method: 'credit_card',
				receipt_image: '/receipts/dinner_receipt.jpg',
				receipt_text: 'The Golden Dragon\nTeam Dinner\nAppetizers: $25.00\nMain Courses: $100.00\nDesserts: $15.00\nTax: $10.00\nTotal: $150.00',
				status: 'approved',
				created_at: '2024-12-10T19:30:00Z',
				updated_at: '2024-12-10T19:30:00Z',
				tags: ['team', 'dinner', 'celebration'],
				notes: 'Celebrating successful project completion',
				project: 'AI Secretary v1.0',
				expense_type: 'business',
				reimbursable: true,
				receipt_source: 'email',
				confidence_score: 0.88,
				ai_extracted: true,
				attachments: ['dinner_receipt_20241210.pdf']
			}
		]
	}

	const loadAnalytics = async () => {
		try {
			const response = await api.get('/api/v1/expense-logging/analytics')
			setAnalytics(response.data)
		} catch (error) {
			console.error('Error loading analytics:', error)
			// Generate mock analytics
			setAnalytics({
				total_expenses: 5,
				total_amount: 440.16,
				average_expense: 88.03,
				expenses_by_category: {
					meals: { count: 2, amount: 195.67 },
					software: { count: 1, amount: 129.99 },
					travel: { count: 1, amount: 89.50 },
					office: { count: 1, amount: 25.00 }
				},
				expenses_by_month: {
					'2024-12': { count: 5, amount: 440.16 }
				},
				top_merchants: [
					{ name: 'The Bistro Downtown', count: 1, amount: 45.67 },
					{ name: 'Adobe Creative Cloud', count: 1, amount: 129.99 },
					{ name: 'Uber', count: 1, amount: 89.50 },
					{ name: 'Office Depot', count: 1, amount: 25.00 },
					{ name: 'The Golden Dragon', count: 1, amount: 150.00 }
				],
				payment_methods: {
					credit_card: { count: 5, amount: 440.16 }
				},
				reimbursement_rate: 0.8,
				duplicate_rate: 0.0
			})
		}
	}

	const createExpense = async () => {
		if (!formData.amount || !formData.description || !formData.merchant) {
			toast.error('Please fill in all required fields')
			return
		}

		setIsCreating(true)
		try {
			const expenseData = {
				...formData,
				amount: parseFloat(formData.amount),
				tags: formData.tags.join(',').split(',').filter(tag => tag.trim())
			}
			
			const response = await api.post('/api/v1/expense-logging/', expenseData)
			setExpenses(prev => [response.data, ...prev])
			setShowCreateForm(false)
			resetForm()
			toast.success('Expense logged successfully!')
		} catch (error) {
			console.error('Error creating expense:', error)
			toast.error('Failed to log expense')
		} finally {
			setIsCreating(false)
		}
	}

	const updateExpense = async (id: string, updates: Partial<Expense>) => {
		try {
			const response = await api.patch(`/api/v1/expense-logging/${id}`, updates)
			setExpenses(prev => prev.map(e => e.id === id ? response.data : e))
			toast.success('Expense updated successfully!')
		} catch (error) {
			console.error('Error updating expense:', error)
			toast.error('Failed to update expense')
		}
	}

	const deleteExpense = async (id: string) => {
		try {
			await api.delete(`/api/v1/expense-logging/${id}`)
			setExpenses(prev => prev.filter(e => e.id !== id))
			toast.success('Expense deleted successfully!')
		} catch (error) {
			console.error('Error deleting expense:', error)
			toast.error('Failed to delete expense')
		}
	}

	const resetForm = () => {
		setFormData({
			amount: '',
			currency: 'USD',
			description: '',
			category: 'other',
			subcategory: '',
			date: new Date().toISOString().split('T')[0],
			merchant: '',
			location: '',
			payment_method: 'credit_card',
			notes: '',
			project: '',
			client: '',
			expense_type: 'business',
			reimbursable: true,
			tags: []
		})
	}

	const getCategoryIcon = (category: string) => {
		const categoryData = categories.find(c => c.id === category)
		return categoryData?.icon || TagIcon
	}

	const getCategoryColor = (category: string) => {
		const categoryData = categories.find(c => c.id === category)
		return categoryData?.color || 'gray'
	}

	const getStatusColor = (status: string) => {
		const statusData = statuses.find(s => s.id === status)
		return statusData?.color || 'gray'
	}

	const getPaymentMethodIcon = (method: string) => {
		switch (method) {
			case 'credit_card': return <CreditCardIcon className="w-4 h-4" />
			case 'debit_card': return <CreditCardIcon className="w-4 h-4" />
			case 'cash': return <BanknotesIcon className="w-4 h-4" />
			case 'check': return <DocumentTextIcon className="w-4 h-4" />
			default: return <CreditCardIcon className="w-4 h-4" />
		}
	}

	const formatCurrency = (amount: number, currency: string = 'USD') => {
		return new Intl.NumberFormat('en-US', {
			style: 'currency',
			currency: currency
		}).format(amount)
	}

	const filteredExpenses = expenses.filter(expense => {
		const matchesSearch = expense.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
			expense.merchant.toLowerCase().includes(searchQuery.toLowerCase()) ||
			expense.tags.some(tag => tag.toLowerCase().includes(searchQuery.toLowerCase()))
		
		const matchesCategory = filterCategory === 'all' || expense.category === filterCategory
		const matchesStatus = filterStatus === 'all' || expense.status === filterStatus
		
		return matchesSearch && matchesCategory && matchesStatus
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
						<div className="w-10 h-10 bg-gradient-to-r from-green-500 to-emerald-600 rounded-xl flex items-center justify-center">
							<CurrencyDollarIcon className="w-6 h-6 text-white" />
						</div>
						<div>
							<h2 className="text-xl font-bold text-gray-900 dark:text-white">
								Expense Logging
							</h2>
							<p className="text-sm text-gray-500 dark:text-gray-400">
								AI-powered expense tracking and receipt processing
							</p>
						</div>
					</div>
					<div className="flex items-center space-x-2">
						<button
							onClick={() => setShowAnalytics(!showAnalytics)}
							className={`px-4 py-2 rounded-lg transition-colors ${
								showAnalytics 
									? 'bg-blue-500 text-white' 
									: 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600'
							}`}
						>
							<ChartBarIcon className="w-4 h-4 mr-2 inline" />
							Analytics
						</button>
						<button
							onClick={onClose}
							className="p-2 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg transition-colors"
						>
							<XMarkIcon className="w-6 h-6 text-gray-500" />
						</button>
					</div>
				</div>

				{/* Content */}
				<div className="p-6">
					{showAnalytics && analytics ? (
						/* Analytics View */
						<div className="space-y-6">
							<div className="grid grid-cols-1 md:grid-cols-4 gap-6">
								<div className="bg-gradient-to-br from-blue-50 to-blue-100 dark:from-blue-900/20 dark:to-blue-800/20 rounded-xl p-6 border border-blue-200 dark:border-blue-800">
									<div className="flex items-center justify-between">
										<div>
											<p className="text-sm text-blue-600 dark:text-blue-400 font-medium">Total Expenses</p>
											<p className="text-2xl font-bold text-blue-900 dark:text-blue-100">{analytics.total_expenses}</p>
										</div>
										<ReceiptPercentIcon className="w-8 h-8 text-blue-500" />
									</div>
								</div>
								
								<div className="bg-gradient-to-br from-green-50 to-green-100 dark:from-green-900/20 dark:to-green-800/20 rounded-xl p-6 border border-green-200 dark:border-green-800">
									<div className="flex items-center justify-between">
										<div>
											<p className="text-sm text-green-600 dark:text-green-400 font-medium">Total Amount</p>
											<p className="text-2xl font-bold text-green-900 dark:text-green-100">{formatCurrency(analytics.total_amount)}</p>
										</div>
										<CurrencyDollarIcon className="w-8 h-8 text-green-500" />
									</div>
								</div>
								
								<div className="bg-gradient-to-br from-purple-50 to-purple-100 dark:from-purple-900/20 dark:to-purple-800/20 rounded-xl p-6 border border-purple-200 dark:border-purple-800">
									<div className="flex items-center justify-between">
										<div>
											<p className="text-sm text-purple-600 dark:text-purple-400 font-medium">Average Expense</p>
											<p className="text-2xl font-bold text-purple-900 dark:text-purple-100">{formatCurrency(analytics.average_expense)}</p>
										</div>
										<ChartBarIcon className="w-8 h-8 text-purple-500" />
									</div>
								</div>
								
								<div className="bg-gradient-to-br from-orange-50 to-orange-100 dark:from-orange-900/20 dark:to-orange-800/20 rounded-xl p-6 border border-orange-200 dark:border-orange-800">
									<div className="flex items-center justify-between">
										<div>
											<p className="text-sm text-orange-600 dark:text-orange-400 font-medium">Reimbursement Rate</p>
											<p className="text-2xl font-bold text-orange-900 dark:text-orange-100">{Math.round(analytics.reimbursement_rate * 100)}%</p>
										</div>
										<CheckCircleIcon className="w-8 h-8 text-orange-500" />
									</div>
								</div>
							</div>

							<div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
								{/* Expenses by Category */}
								<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-6">
									<h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Expenses by Category</h3>
									<div className="space-y-3">
										{Object.entries(analytics.expenses_by_category).map(([category, data]) => (
											<div key={category} className="flex items-center justify-between">
												<div className="flex items-center space-x-3">
													<div className={`w-3 h-3 rounded-full bg-${getCategoryColor(category)}-500`}></div>
													<span className="text-sm font-medium text-gray-900 dark:text-white capitalize">{category}</span>
												</div>
												<div className="text-right">
													<p className="text-sm font-semibold text-gray-900 dark:text-white">{formatCurrency(data.amount)}</p>
													<p className="text-xs text-gray-500 dark:text-gray-400">{data.count} expenses</p>
												</div>
											</div>
										))}
									</div>
								</div>

								{/* Top Merchants */}
								<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-6">
									<h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Top Merchants</h3>
									<div className="space-y-3">
										{analytics.top_merchants.slice(0, 5).map((merchant, index) => (
											<div key={index} className="flex items-center justify-between">
												<div className="flex items-center space-x-3">
													<span className="w-6 h-6 bg-gray-200 dark:bg-gray-600 rounded-full flex items-center justify-center text-xs font-semibold text-gray-700 dark:text-gray-300">
														{index + 1}
													</span>
													<span className="text-sm font-medium text-gray-900 dark:text-white">{merchant.name}</span>
												</div>
												<div className="text-right">
													<p className="text-sm font-semibold text-gray-900 dark:text-white">{formatCurrency(merchant.amount)}</p>
													<p className="text-xs text-gray-500 dark:text-gray-400">{merchant.count} times</p>
												</div>
											</div>
										))}
									</div>
								</div>
							</div>
						</div>
					) : !showCreateForm ? (
						<div className="space-y-6">
							{/* Controls */}
							<div className="flex items-center justify-between">
								<div className="flex items-center space-x-4">
									<h3 className="text-lg font-semibold text-gray-900 dark:text-white">
										Expenses ({filteredExpenses.length})
									</h3>
									<span className="text-sm text-gray-500 dark:text-gray-400">
										Total: {formatCurrency(expenses.reduce((sum, e) => sum + e.amount, 0))}
									</span>
								</div>
								<button
									onClick={() => setShowCreateForm(true)}
									className="flex items-center space-x-2 px-4 py-2 bg-green-500 hover:bg-green-600 text-white rounded-lg transition-colors"
								>
									<PlusIcon className="w-4 h-4" />
									<span>Add Expense</span>
								</button>
							</div>

							{/* Filters */}
							<div className="flex items-center space-x-4">
								<div className="relative flex-1 max-w-md">
									<MagnifyingGlassIcon className="w-5 h-5 text-gray-400 absolute left-3 top-1/2 transform -translate-y-1/2" />
									<input
										type="text"
										value={searchQuery}
										onChange={(e) => setSearchQuery(e.target.value)}
										placeholder="Search expenses..."
										className="w-full pl-10 pr-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white placeholder-gray-500 focus:ring-2 focus:ring-green-500 focus:border-transparent"
									/>
								</div>
								
								<div className="flex space-x-2">
									{categories.map((category) => {
										const IconComponent = category.icon
										return (
											<button
												key={category.id}
												onClick={() => setFilterCategory(category.id)}
												className={`flex items-center space-x-2 px-3 py-1 rounded-full text-sm font-medium transition-colors ${
													filterCategory === category.id
														? `bg-${category.color}-500 text-white`
														: 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600'
												}`}
											>
												<IconComponent className="w-4 h-4" />
												<span>{category.label}</span>
											</button>
										)
									})}
								</div>
								
								<div className="flex space-x-2">
									{statuses.map((status) => (
										<button
											key={status.id}
											onClick={() => setFilterStatus(status.id)}
											className={`px-3 py-1 rounded-full text-sm font-medium transition-colors ${
												filterStatus === status.id
													? `bg-${status.color}-500 text-white`
													: 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600'
											}`}
										>
											{status.label}
										</button>
									))}
								</div>
							</div>

							{/* Expenses List */}
							{isLoading ? (
								<div className="flex items-center justify-center py-12">
									<div className="w-8 h-8 border-4 border-green-500 border-t-transparent rounded-full animate-spin mr-4"></div>
									<p className="text-lg text-gray-600 dark:text-gray-300">Loading expenses...</p>
								</div>
							) : filteredExpenses.length > 0 ? (
								<div className="space-y-4">
									{filteredExpenses.map((expense) => {
										const CategoryIcon = getCategoryIcon(expense.category)
										const categoryColor = getCategoryColor(expense.category)
										const statusColor = getStatusColor(expense.status)
										
										return (
											<motion.div
												key={expense.id}
												initial={{ opacity: 0, y: 20 }}
												animate={{ opacity: 1, y: 0 }}
												className="bg-white dark:bg-gray-700 rounded-xl p-6 border border-gray-200 dark:border-gray-600 hover:shadow-lg transition-shadow"
											>
												<div className="flex items-start justify-between">
													<div className="flex-1">
														<div className="flex items-center space-x-3 mb-3">
															<div className={`w-10 h-10 bg-${categoryColor}-100 dark:bg-${categoryColor}-900/20 rounded-lg flex items-center justify-center`}>
																<CategoryIcon className={`w-5 h-5 text-${categoryColor}-600 dark:text-${categoryColor}-400`} />
															</div>
															<div>
																<h4 className="font-semibold text-gray-900 dark:text-white">
																	{expense.description}
																</h4>
																<p className="text-sm text-gray-600 dark:text-gray-400">
																	{expense.merchant} • {new Date(expense.date).toLocaleDateString()}
																</p>
															</div>
														</div>
														
														<div className="flex items-center space-x-4 mb-3">
															<span className="text-2xl font-bold text-gray-900 dark:text-white">
																{formatCurrency(expense.amount, expense.currency)}
															</span>
															<span className={`px-2 py-1 text-xs font-medium rounded-full bg-${statusColor}-100 dark:bg-${statusColor}-900/20 text-${statusColor}-700 dark:text-${statusColor}-400`}>
																{expense.status}
															</span>
															<span className={`px-2 py-1 text-xs font-medium rounded-full bg-${categoryColor}-100 dark:bg-${categoryColor}-900/20 text-${categoryColor}-700 dark:text-${categoryColor}-400`}>
																{expense.category}
															</span>
															{expense.ai_extracted && (
																<span className="px-2 py-1 text-xs font-medium rounded-full bg-blue-100 dark:bg-blue-900/20 text-blue-700 dark:text-blue-400">
																	AI Extracted
																</span>
															)}
														</div>
														
														<div className="flex items-center space-x-4 text-sm text-gray-500 dark:text-gray-400">
															<div className="flex items-center space-x-1">
																{getPaymentMethodIcon(expense.payment_method)}
																<span className="capitalize">{expense.payment_method.replace('_', ' ')}</span>
															</div>
															{expense.location && (
																<div className="flex items-center space-x-1">
																	<CalendarIcon className="w-4 h-4" />
																	<span>{expense.location}</span>
																</div>
															)}
															{expense.project && (
																<div className="flex items-center space-x-1">
																	<TagIcon className="w-4 h-4" />
																	<span>{expense.project}</span>
																</div>
															)}
														</div>
														
														{expense.tags.length > 0 && (
															<div className="flex flex-wrap gap-1 mt-3">
																{expense.tags.map((tag) => (
																	<span key={tag} className="px-2 py-1 bg-gray-100 dark:bg-gray-600 text-gray-700 dark:text-gray-300 text-xs rounded">
																		{tag}
																	</span>
																))}
															</div>
														)}
													</div>
													
													<div className="flex items-center space-x-2 ml-4">
														<button
															onClick={() => setSelectedExpense(expense)}
															className="p-2 bg-blue-100 dark:bg-blue-900/20 hover:bg-blue-200 dark:hover:bg-blue-900/30 rounded-lg transition-colors"
															title="View Details"
														>
															<EyeIcon className="w-4 h-4 text-blue-600 dark:text-blue-400" />
														</button>
														<button
															onClick={() => {/* Edit expense */}}
															className="p-2 bg-yellow-100 dark:bg-yellow-900/20 hover:bg-yellow-200 dark:hover:bg-yellow-900/30 rounded-lg transition-colors"
															title="Edit"
														>
															<PencilIcon className="w-4 h-4 text-yellow-600 dark:text-yellow-400" />
														</button>
														<button
															onClick={() => deleteExpense(expense.id)}
															className="p-2 bg-red-100 dark:bg-red-900/20 hover:bg-red-200 dark:hover:bg-red-900/30 rounded-lg transition-colors"
															title="Delete"
														>
															<TrashIcon className="w-4 h-4 text-red-600 dark:text-red-400" />
														</button>
													</div>
												</div>
											</motion.div>
										)
									})}
								</div>
							) : (
								<div className="text-center py-12">
									<CurrencyDollarIcon className="w-16 h-16 text-gray-300 dark:text-gray-600 mx-auto mb-4" />
									<p className="text-lg text-gray-600 dark:text-gray-300 mb-2">No expenses found</p>
									<p className="text-sm text-gray-500 dark:text-gray-400 mb-4">
										Start logging your expenses to track your spending
									</p>
									<button
										onClick={() => setShowCreateForm(true)}
										className="px-4 py-2 bg-green-500 hover:bg-green-600 text-white rounded-lg transition-colors"
									>
										Add Your First Expense
									</button>
								</div>
							)}
						</div>
					) : (
						/* Create Form */
						<div className="space-y-6">
							<div className="flex items-center justify-between">
								<h3 className="text-lg font-semibold text-gray-900 dark:text-white">
									Add New Expense
								</h3>
								<button
									onClick={() => { setShowCreateForm(false); resetForm(); }}
									className="p-2 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg transition-colors"
								>
									<XMarkIcon className="w-5 h-5 text-gray-500" />
								</button>
							</div>

							<div className="grid grid-cols-1 md:grid-cols-2 gap-6">
								<div>
									<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
										Amount *
									</label>
									<div className="flex">
										<select
											value={formData.currency}
											onChange={(e) => setFormData(prev => ({ ...prev, currency: e.target.value }))}
											className="px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-l-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white border-r-0"
										>
											<option value="USD">USD</option>
											<option value="EUR">EUR</option>
											<option value="GBP">GBP</option>
											<option value="CAD">CAD</option>
										</select>
										<input
											type="number"
											step="0.01"
											value={formData.amount}
											onChange={(e) => setFormData(prev => ({ ...prev, amount: e.target.value }))}
											className="flex-1 px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-r-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-green-500 focus:border-transparent"
											placeholder="0.00"
										/>
									</div>
								</div>

								<div>
									<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
										Category *
									</label>
									<select
										value={formData.category}
										onChange={(e) => setFormData(prev => ({ ...prev, category: e.target.value }))}
										className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-green-500 focus:border-transparent"
									>
										{categories.filter(c => c.id !== 'all').map((category) => (
											<option key={category.id} value={category.id}>{category.label}</option>
										))}
									</select>
								</div>

								<div>
									<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
										Description *
									</label>
									<input
										type="text"
										value={formData.description}
										onChange={(e) => setFormData(prev => ({ ...prev, description: e.target.value }))}
										className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-green-500 focus:border-transparent"
										placeholder="e.g., Business lunch with client"
									/>
								</div>

								<div>
									<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
										Merchant *
									</label>
									<input
										type="text"
										value={formData.merchant}
										onChange={(e) => setFormData(prev => ({ ...prev, merchant: e.target.value }))}
										className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-green-500 focus:border-transparent"
										placeholder="e.g., The Bistro Downtown"
									/>
								</div>

								<div>
									<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
										Date *
									</label>
									<input
										type="date"
										value={formData.date}
										onChange={(e) => setFormData(prev => ({ ...prev, date: e.target.value }))}
										className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-green-500 focus:border-transparent"
									/>
								</div>

								<div>
									<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
										Payment Method
									</label>
									<select
										value={formData.payment_method}
										onChange={(e) => setFormData(prev => ({ ...prev, payment_method: e.target.value }))}
										className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-green-500 focus:border-transparent"
									>
										<option value="credit_card">Credit Card</option>
										<option value="debit_card">Debit Card</option>
										<option value="cash">Cash</option>
										<option value="check">Check</option>
										<option value="bank_transfer">Bank Transfer</option>
									</select>
								</div>

								<div>
									<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
										Location
									</label>
									<input
										type="text"
										value={formData.location}
										onChange={(e) => setFormData(prev => ({ ...prev, location: e.target.value }))}
										className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-green-500 focus:border-transparent"
										placeholder="e.g., San Francisco, CA"
									/>
								</div>

								<div>
									<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
										Project
									</label>
									<input
										type="text"
										value={formData.project}
										onChange={(e) => setFormData(prev => ({ ...prev, project: e.target.value }))}
										className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-green-500 focus:border-transparent"
										placeholder="e.g., AI Secretary v2.0"
									/>
								</div>

								<div className="md:col-span-2">
									<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
										Notes
									</label>
									<textarea
										value={formData.notes}
										onChange={(e) => setFormData(prev => ({ ...prev, notes: e.target.value }))}
										rows={3}
										className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-green-500 focus:border-transparent"
										placeholder="Additional notes about this expense..."
									/>
								</div>

								<div className="md:col-span-2">
									<div className="flex items-center space-x-6">
										<label className="flex items-center space-x-2">
											<input
												type="checkbox"
												checked={formData.reimbursable}
												onChange={(e) => setFormData(prev => ({ ...prev, reimbursable: e.target.checked }))}
												className="rounded border-gray-300 text-green-600 focus:ring-green-500"
											/>
											<span className="text-sm text-gray-700 dark:text-gray-300">Reimbursable</span>
										</label>
										
										<div className="flex items-center space-x-2">
											<label className="text-sm text-gray-700 dark:text-gray-300">Type:</label>
											<select
												value={formData.expense_type}
												onChange={(e) => setFormData(prev => ({ ...prev, expense_type: e.target.value as any }))}
												className="px-3 py-1 border border-gray-300 dark:border-gray-600 rounded bg-white dark:bg-gray-800 text-gray-900 dark:text-white text-sm"
											>
												<option value="business">Business</option>
												<option value="personal">Personal</option>
												<option value="mixed">Mixed</option>
											</select>
										</div>
									</div>
								</div>
							</div>

							<div className="flex items-center justify-end space-x-3">
								<button
									onClick={() => { setShowCreateForm(false); resetForm(); }}
									className="px-4 py-2 text-gray-600 dark:text-gray-400 hover:text-gray-800 dark:hover:text-gray-200 transition-colors"
								>
									Cancel
								</button>
								<button
									onClick={createExpense}
									disabled={isCreating}
									className="px-6 py-2 bg-green-500 hover:bg-green-600 disabled:bg-gray-300 disabled:cursor-not-allowed text-white rounded-lg transition-colors"
								>
									{isCreating ? 'Adding...' : 'Add Expense'}
								</button>
							</div>
						</div>
					)}
				</div>
			</motion.div>
		</motion.div>
	)
}

export default ExpenseLogging

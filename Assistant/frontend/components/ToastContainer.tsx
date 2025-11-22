import React from 'react'
import { motion } from 'framer-motion'
import { useToast, toast } from '../utils/toast'

const ToastContainer: React.FC = () => {
	const { toasts } = useToast()

	const getPositionClasses = (pos: 'top' | 'bottom' | 'top-left' | 'top-right' | 'bottom-left' | 'bottom-right') => {
		switch (pos) {
			case 'top-left':
				return 'top-4 left-4'
			case 'top-right':
				return 'top-4 right-4'
			case 'bottom-left':
				return 'bottom-4 left-4'
			case 'bottom-right':
				return 'bottom-4 right-4'
			case 'top':
				return 'top-4 left-1/2 transform -translate-x-1/2'
			case 'bottom':
				return 'bottom-4 left-1/2 transform -translate-x-1/2'
			default:
				return 'top-4 right-4'
		}
	}

	const getToastClasses = (type: 'success' | 'error' | 'warning' | 'info') => {
		const baseClasses = 'max-w-sm w-full bg-white dark:bg-gray-800 shadow-lg rounded-lg pointer-events-auto ring-1 ring-black ring-opacity-5 overflow-hidden'
		switch (type) {
			case 'success':
				return `${baseClasses} bg-green-50 border border-green-200 text-green-800 dark:bg-green-900/20 dark:border-green-800 dark:text-green-200`
			case 'error':
				return `${baseClasses} bg-red-50 border border-red-200 text-red-800 dark:bg-red-900/20 dark:border-red-800 dark:text-red-200`
			case 'warning':
				return `${baseClasses} bg-yellow-50 border border-yellow-200 text-yellow-800 dark:bg-yellow-900/20 dark:border-yellow-800 dark:text-yellow-200`
			case 'info':
				return `${baseClasses} bg-blue-50 border border-blue-200 text-blue-800 dark:bg-blue-900/20 dark:border-blue-800 dark:text-blue-200`
			default:
				return `${baseClasses} bg-gray-50 border border-gray-200 text-gray-800 dark:bg-gray-900/20 dark:border-gray-800 dark:text-gray-200`
		}
	}

	const getIcon = (type: 'success' | 'error' | 'warning' | 'info') => {
		switch (type) {
			case 'success':
				return '✅'
			case 'error':
				return '❌'
			case 'warning':
				return '⚠️'
			case 'info':
				return 'ℹ️'
			default:
				return '📢'
		}
	}

	if (toasts.length === 0) return null

	return (
		<div className={`fixed ${getPositionClasses('top-right')} z-50 space-y-2`}>
			{toasts.map(toastItem => (
				<div
					key={toastItem.id}
					className={getToastClasses(toastItem.type)}
					role="alert"
					aria-live="polite"
				>
					<div className="flex items-start space-x-2">
						<span className="text-lg">{getIcon(toastItem.type)}</span>
						<div className="flex-1">
							<p className="text-sm font-medium">{toastItem.message}</p>
							{toastItem.options.action && (
								<button
									onClick={toastItem.options.action.onClick}
									className="mt-2 text-xs underline hover:no-underline"
								>
									{toastItem.options.action.label}
								</button>
							)}
						</div>
						<button
							onClick={() => toast.remove(toastItem.id)}
							className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-300"
							aria-label="Close notification"
						>
							×
						</button>
					</div>
				</div>
			))}
		</div>
	)
}

export default ToastContainer

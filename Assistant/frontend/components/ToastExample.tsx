// Example usage of toast utilities in AI Secretary components
import { motion } from 'framer-motion'
import React from 'react'
import { toast, toastUtils } from '../utils/toast'

const ExampleComponent: React.FC = () => {
	// Basic toast usage
	const handleBasicToast = () => {
		toast.success('Operation completed successfully!')
		toast.error('Something went wrong!')
		toast.warning('Please check your input')
		toast.info('Here is some information')
	}

	// Promise-based toast (shows loading, then success/error)
	const handlePromiseToast = async () => {
		const apiCall = fetch('/api/v1/some-endpoint')
		
		await toast.promise(apiCall, {
			loading: 'Processing your request...',
			success: 'Request completed successfully!',
			error: 'Failed to process request'
		})
	}

	// Using utility functions
	const handleApiCall = async () => {
		const promise = fetch('/api/v1/data')
		await toastUtils.apiCall(promise, 'Data loaded successfully!')
	}

	const handleFormSubmit = async () => {
		const promise = fetch('/api/v1/submit', { method: 'POST' })
		await toastUtils.formSubmit(promise, 'Form submitted successfully!')
	}

	const handleFileUpload = async () => {
		const promise = fetch('/api/v1/upload', { method: 'POST' })
		await toastUtils.fileUpload(promise, 'document.pdf')
	}

	const handleDataSave = async () => {
		const promise = fetch('/api/v1/save', { method: 'PUT' })
		await toastUtils.dataSave(promise, 'user profile')
	}

	const handleDataDelete = async () => {
		const promise = fetch('/api/v1/delete', { method: 'DELETE' })
		await toastUtils.dataDelete(promise, 'task')
	}

	const handleCopyToClipboard = async () => {
		await toastUtils.copyToClipboard('Hello World!', 'text')
	}

	// Toast with custom options
	const handleCustomToast = () => {
		toast.success('Custom toast!', {
			duration: 6000,
			position: 'top-left',
			action: {
				label: 'Undo',
				onClick: () => console.log('Undo clicked')
			}
		})
	}

	// Error handling
	const handleError = (error: any) => {
		toastUtils.networkError(error)
	}

	const handleValidationError = () => {
		const errors = {
			email: ['Email is required'],
			password: ['Password must be at least 8 characters']
		}
		toastUtils.validationError(errors)
	}

	return (
		<div className="p-6 space-y-4">
			<h2 className="text-2xl font-bold mb-4">Toast Examples</h2>
			
			<div className="grid grid-cols-2 gap-4">
				<button
					onClick={handleBasicToast}
					className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
				>
					Basic Toasts
				</button>
				
				<button
					onClick={handlePromiseToast}
					className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700"
				>
					Promise Toast
				</button>
				
				<button
					onClick={handleApiCall}
					className="px-4 py-2 bg-purple-600 text-white rounded hover:bg-purple-700"
				>
					API Call Toast
				</button>
				
				<button
					onClick={handleFormSubmit}
					className="px-4 py-2 bg-orange-600 text-white rounded hover:bg-orange-700"
				>
					Form Submit Toast
				</button>
				
				<button
					onClick={handleFileUpload}
					className="px-4 py-2 bg-teal-600 text-white rounded hover:bg-teal-700"
				>
					File Upload Toast
				</button>
				
				<button
					onClick={handleDataSave}
					className="px-4 py-2 bg-indigo-600 text-white rounded hover:bg-indigo-700"
				>
					Data Save Toast
				</button>
				
				<button
					onClick={handleDataDelete}
					className="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700"
				>
					Data Delete Toast
				</button>
				
				<button
					onClick={handleCopyToClipboard}
					className="px-4 py-2 bg-pink-600 text-white rounded hover:bg-pink-700"
				>
					Copy to Clipboard
				</button>
				
				<button
					onClick={handleCustomToast}
					className="px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700"
				>
					Custom Toast
				</button>
				
				<button
					onClick={() => handleError(new Error('Network error'))}
					className="px-4 py-2 bg-red-500 text-white rounded hover:bg-red-600"
				>
					Error Toast
				</button>
				
				<button
					onClick={handleValidationError}
					className="px-4 py-2 bg-yellow-500 text-white rounded hover:bg-yellow-600"
				>
					Validation Error
				</button>
			</div>
		</div>
	)
}

export default ExampleComponent

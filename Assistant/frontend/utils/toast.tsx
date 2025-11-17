// Toast utilities for AI Secretary
// Provides consistent toast notifications across the application
import React from 'react'

export interface ToastOptions {
	duration?: number
	position?: 'top' | 'bottom' | 'top-left' | 'top-right' | 'bottom-left' | 'bottom-right'
	theme?: 'light' | 'dark' | 'auto'
	className?: string
	icon?: string
	action?: {
		label: string
		onClick: () => void
	}
}

export interface Toast {
	id: string
	message: string
	type: 'success' | 'error' | 'warning' | 'info'
	options: ToastOptions
	timestamp: number
}

class ToastManager {
	private toasts: Toast[] = []
	private listeners: ((toasts: Toast[]) => void)[] = []
	private nextId = 1

	// Subscribe to toast changes
	subscribe(listener: (toasts: Toast[]) => void) {
		this.listeners.push(listener)
		return () => {
			this.listeners = this.listeners.filter(l => l !== listener)
		}
	}

	// Get current toasts
	getToasts(): Toast[] {
		return [...this.toasts]
	}

	// Add a toast
	private addToast(message: string, type: Toast['type'], options: ToastOptions = {}) {
		const toast: Toast = {
			id: `toast-${this.nextId++}`,
			message,
			type,
			options: {
				duration: 4000,
				position: 'top-right',
				theme: 'auto',
				...options
			},
			timestamp: Date.now()
		}

		this.toasts.push(toast)
		this.notifyListeners()

		// Auto remove after duration
		if (toast.options.duration && toast.options.duration > 0) {
			setTimeout(() => {
				this.removeToast(toast.id)
			}, toast.options.duration)
		}

		return toast.id
	}

	// Remove a toast
	removeToast(id: string) {
		this.toasts = this.toasts.filter(toast => toast.id !== id)
		this.notifyListeners()
	}

	// Clear all toasts
	clear() {
		this.toasts = []
		this.notifyListeners()
	}

	// Notify listeners
	private notifyListeners() {
		this.listeners.forEach(listener => listener(this.toasts))
	}

	// Success toast
	success(message: string, options?: ToastOptions) {
		return this.addToast(message, 'success', options)
	}

	// Error toast
	error(message: string, options?: ToastOptions) {
		return this.addToast(message, 'error', options)
	}

	// Warning toast
	warning(message: string, options?: ToastOptions) {
		return this.addToast(message, 'warning', options)
	}

	// Info toast
	info(message: string, options?: ToastOptions) {
		return this.addToast(message, 'info', options)
	}

	// Promise-based toast (shows loading, then success/error)
	promise(
		promise: Promise<any>,
		messages: {
			loading: string
			success: string | ((data: any) => string)
			error: string | ((error: any) => string)
		},
		options?: ToastOptions
	) {
		const loadingId = this.addToast(messages.loading, 'info', {
			...options,
			duration: 0 // Don't auto-dismiss loading toast
		})

		promise
			.then(data => {
				this.removeToast(loadingId)
				const successMessage = typeof messages.success === 'function' 
					? messages.success(data) 
					: messages.success
				this.success(successMessage, options)
			})
			.catch(error => {
				this.removeToast(loadingId)
				const errorMessage = typeof messages.error === 'function' 
					? messages.error(error) 
					: messages.error
				this.error(errorMessage, options)
			})

		return promise
	}
}

// Create singleton instance
const toastManager = new ToastManager()

// Export the toast functions
export const toast = {
	success: (message: string, options?: ToastOptions) => toastManager.success(message, options),
	error: (message: string, options?: ToastOptions) => toastManager.error(message, options),
	warning: (message: string, options?: ToastOptions) => toastManager.warning(message, options),
	info: (message: string, options?: ToastOptions) => toastManager.info(message, options),
	promise: (
		promise: Promise<any>,
		messages: {
			loading: string
			success: string | ((data: any) => string)
			error: string | ((error: any) => string)
		},
		options?: ToastOptions
	) => toastManager.promise(promise, messages, options),
	remove: (id: string) => toastManager.removeToast(id),
	clear: () => toastManager.clear(),
	subscribe: (listener: (toasts: Toast[]) => void) => toastManager.subscribe(listener),
	getToasts: () => toastManager.getToasts()
}

// Fallback implementation for environments without toast library
export const fallbackToast = {
	success: (message: string) => {
		console.log(`✅ ${message}`)
		// In browser, show a simple alert or console log
		if (typeof window !== 'undefined') {
			// You could replace this with a custom notification
			console.log(`Success: ${message}`)
		}
	},
	error: (message: string) => {
		console.error(`❌ ${message}`)
		if (typeof window !== 'undefined') {
			console.error(`Error: ${message}`)
		}
	},
	warning: (message: string) => {
		console.warn(`⚠️ ${message}`)
		if (typeof window !== 'undefined') {
			console.warn(`Warning: ${message}`)
		}
	},
	info: (message: string) => {
		console.info(`ℹ️ ${message}`)
		if (typeof window !== 'undefined') {
			console.info(`Info: ${message}`)
		}
	},
	promise: (
		promise: Promise<any>,
		messages: {
			loading: string
			success: string | ((data: any) => string)
			error: string | ((error: any) => string)
		}
	) => {
		console.log(`⏳ ${messages.loading}`)
		return promise
			.then(data => {
				const successMessage = typeof messages.success === 'function' 
					? messages.success(data) 
					: messages.success
				fallbackToast.success(successMessage)
				return data
			})
			.catch(error => {
				const errorMessage = typeof messages.error === 'function' 
					? messages.error(error) 
					: messages.error
				fallbackToast.error(errorMessage)
				throw error
			})
	}
}

// React Hook for using toasts
export const useToast = () => {
	const [toasts, setToasts] = React.useState<Toast[]>([])

	React.useEffect(() => {
		const unsubscribe = toastManager.subscribe(setToasts)
		return unsubscribe
	}, [])

	return {
		toasts,
		toast: {
			success: toast.success,
			error: toast.error,
			warning: toast.warning,
			info: toast.info,
			promise: toast.promise,
			remove: toast.remove,
			clear: toast.clear
		}
	}
}

// Utility functions for common toast patterns
export const toastUtils = {
	// API call success/error
	apiCall: (
		promise: Promise<any>,
		successMessage: string,
		errorMessage?: string
	) => {
		return toast.promise(promise, {
			loading: 'Processing...',
			success: successMessage,
			error: errorMessage || 'An error occurred'
		})
	},

	// Form submission
	formSubmit: (
		promise: Promise<any>,
		successMessage: string = 'Form submitted successfully'
	) => {
		return toast.promise(promise, {
			loading: 'Submitting...',
			success: successMessage,
			error: 'Failed to submit form'
		})
	},

	// File upload
	fileUpload: (
		promise: Promise<any>,
		fileName?: string
	) => {
		return toast.promise(promise, {
			loading: `Uploading ${fileName || 'file'}...`,
			success: `${fileName || 'File'} uploaded successfully`,
			error: 'Upload failed'
		})
	},

	// Data save
	dataSave: (
		promise: Promise<any>,
		itemName: string = 'data'
	) => {
		return toast.promise(promise, {
			loading: `Saving ${itemName}...`,
			success: `${itemName} saved successfully`,
			error: `Failed to save ${itemName}`
		})
	},

	// Data delete
	dataDelete: (
		promise: Promise<any>,
		itemName: string = 'item'
	) => {
		return toast.promise(promise, {
			loading: `Deleting ${itemName}...`,
			success: `${itemName} deleted successfully`,
			error: `Failed to delete ${itemName}`
		})
	},

	// Network error
	networkError: (error: any) => {
		const message = error?.response?.data?.message || error?.message || 'Network error'
		toast.error(message)
	},

	// Validation error
	validationError: (errors: Record<string, string[]>) => {
		const firstError = Object.values(errors)[0]?.[0]
		if (firstError) {
			toast.error(firstError)
		}
	},

	// Copy to clipboard
	copyToClipboard: async (text: string, label: string = 'text') => {
		try {
			await navigator.clipboard.writeText(text)
			toast.success(`${label} copied to clipboard`)
		} catch (error) {
			toast.error(`Failed to copy ${label}`)
		}
	}
}

// Export default toast instance
export default toast

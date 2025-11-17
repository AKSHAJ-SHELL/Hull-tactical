import React from 'react'
import { motion } from 'framer-motion'
const LoadingSpinner: React.FC = () => {
	return (
		<div className="min-h-screen bg-gray-50 dark:bg-gray-900 flex items-center justify-center">
			<div className="text-center">
				<div className="w-16 h-16 bg-gradient-to-r from-blue-500 to-purple-600 rounded-2xl flex items-center justify-center mx-auto mb-4">
					<span className="text-white font-bold text-2xl">AI</span>
				</div>
				<div className="w-8 h-8 border-4 border-blue-600 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
				<h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-2">
					Loading AI Secretary
				</h2>
				<p className="text-gray-600 dark:text-gray-400">
					Initializing your intelligent assistant...
				</p>
			</div>
		</div>
	)
}

export default LoadingSpinner

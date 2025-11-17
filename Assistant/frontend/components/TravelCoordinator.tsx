import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
	MapPinIcon,
	ClockIcon,
	ExclamationTriangleIcon,
	CheckCircleIcon,
	ArrowPathIcon,
	XMarkIcon,
	SparklesIcon
} from '@heroicons/react/24/outline'
import { toast } from '../utils/toast'
import api from '../lib/api'

interface TravelOption {
	id: string
	type: 'driving' | 'public_transit' | 'ride_share' | 'flight' | 'walking'
	provider?: string
	duration: number
	distance: number
	cost: number
	route: string[]
	traffic_delay?: number
	departure_time: string
	arrival_time: string
	status: 'available' | 'delayed' | 'cancelled'
	booking_url?: string
}

interface TravelRequest {
	origin: string
	destination: string
	departure_time: string
	preferred_mode?: string
	budget_limit?: number
	accessibility_needs?: string[]
}

interface TravelCoordinatorProps {
	isOpen: boolean
	onClose: () => void
}

const TravelCoordinator: React.FC<TravelCoordinatorProps> = ({ isOpen, onClose }) => {
	const [travelRequest, setTravelRequest] = useState<TravelRequest>({
		origin: '',
		destination: '',
		departure_time: '',
		preferred_mode: '',
		budget_limit: 0,
		accessibility_needs: []
	})
	const [travelOptions, setTravelOptions] = useState<TravelOption[]>([])
	const [isLoading, setIsLoading] = useState(false)
	const [isBooking, setIsBooking] = useState(false)
	const [selectedOption, setSelectedOption] = useState<TravelOption | null>(null)
	const [trafficAlerts, setTrafficAlerts] = useState<string[]>([])
	const [weatherAlerts, setWeatherAlerts] = useState<string[]>([])

	const travelModes = [
		{ id: 'driving', label: 'Driving', icon: '🚗', color: 'blue' },
		{ id: 'public_transit', label: 'Public Transit', icon: '🚌', color: 'green' },
		{ id: 'ride_share', label: 'Ride Share', icon: '🚕', color: 'purple' },
		{ id: 'flight', label: 'Flight', icon: '✈️', color: 'sky' },
		{ id: 'walking', label: 'Walking', icon: '🚶', color: 'gray' }
	]

	const accessibilityOptions = [
		{ id: 'wheelchair', label: 'Wheelchair Accessible' },
		{ id: 'visual', label: 'Visual Impairment Support' },
		{ id: 'hearing', label: 'Hearing Impairment Support' },
		{ id: 'mobility', label: 'Mobility Assistance' }
	]

	// Load traffic and weather alerts when component opens
	useEffect(() => {
		if (isOpen) {
			loadTravelAlerts()
		}
	}, [isOpen])

	const loadTravelAlerts = async () => {
		try {
			const response = await api.get('/api/v1/travel/alerts')
			setTrafficAlerts(response.data.traffic_alerts || [])
			setWeatherAlerts(response.data.weather_alerts || [])
		} catch (error) {
			console.error('Error loading travel alerts:', error)
			// Generate mock alerts for demo
			setTrafficAlerts([
				'Heavy traffic on I-280 Northbound near San Francisco',
				'Construction delays on Highway 101 Southbound',
				'Accident reported on Bay Bridge - expect 30min delays'
			])
			setWeatherAlerts([
				'Rain expected this afternoon - consider indoor alternatives',
				'High winds may affect flight schedules',
				'Fog advisory for coastal routes'
			])
		}
	}

	const searchTravelOptions = async () => {
		if (!travelRequest.origin || !travelRequest.destination) {
			toast.error('Please enter both origin and destination')
			return
		}

		setIsLoading(true)
		try {
			const response = await api.post('/api/v1/travel/search', travelRequest)
			setTravelOptions(response.data.options)
		} catch (error) {
			console.error('Error searching travel options:', error)
			// Generate mock data for demo
			setTravelOptions(generateMockTravelOptions())
		} finally {
			setIsLoading(false)
		}
	}

	const generateMockTravelOptions = (): TravelOption[] => {
		const baseTime = new Date(travelRequest.departure_time || new Date())
		return [
			{
				id: '1',
				type: 'driving',
				duration: 45,
				distance: 25.3,
				cost: 8.50,
				route: ['I-280 N', 'US-101 N', 'Exit 15'],
				traffic_delay: 12,
				departure_time: baseTime.toISOString(),
				arrival_time: new Date(baseTime.getTime() + 45 * 60000).toISOString(),
				status: 'available'
			},
			{
				id: '2',
				type: 'ride_share',
				provider: 'Uber',
				duration: 38,
				distance: 25.3,
				cost: 24.50,
				route: ['Direct route via I-280'],
				departure_time: baseTime.toISOString(),
				arrival_time: new Date(baseTime.getTime() + 38 * 60000).toISOString(),
				status: 'available',
				booking_url: 'https://uber.com'
			},
			{
				id: '3',
				type: 'public_transit',
				provider: 'BART',
				duration: 65,
				distance: 0,
				cost: 4.25,
				route: ['BART Red Line', 'Transfer at Powell St', 'Bus 38'],
				departure_time: baseTime.toISOString(),
				arrival_time: new Date(baseTime.getTime() + 65 * 60000).toISOString(),
				status: 'available'
			},
			{
				id: '4',
				type: 'flight',
				provider: 'Southwest',
				duration: 180,
				distance: 0,
				cost: 89.00,
				route: ['SFO → LAX'],
				departure_time: baseTime.toISOString(),
				arrival_time: new Date(baseTime.getTime() + 180 * 60000).toISOString(),
				status: 'available',
				booking_url: 'https://southwest.com'
			}
		]
	}

	const bookTravel = async (option: TravelOption) => {
		setIsBooking(true)
		try {
			const response = await api.post('/api/v1/travel/book', {
				option_id: option.id,
				passenger_info: {
					name: 'AI Secretary User',
					email: 'user@example.com'
				}
			})
			
			toast.success(`Successfully booked ${option.type} travel!`)
			setSelectedOption(option)
		} catch (error) {
			console.error('Error booking travel:', error)
			toast.error('Failed to book travel. Please try again.')
		} finally {
			setIsBooking(false)
		}
	}

	const getModeIcon = (type: string) => {
		switch (type) {
			case 'driving': return '🚗'
			case 'public_transit': return '🚌'
			case 'ride_share': return '🚕'
			case 'flight': return '✈️'
			case 'walking': return '🚶'
			default: return '🚗'
		}
	}

	const getModeColor = (type: string) => {
		switch (type) {
			case 'driving': return 'text-blue-600 bg-blue-100 dark:text-blue-400 dark:bg-blue-900/20'
			case 'public_transit': return 'text-green-600 bg-green-100 dark:text-green-400 dark:bg-green-900/20'
			case 'ride_share': return 'text-purple-600 bg-purple-100 dark:text-purple-400 dark:bg-purple-900/20'
			case 'flight': return 'text-sky-600 bg-sky-100 dark:text-sky-400 dark:bg-sky-900/20'
			case 'walking': return 'text-gray-600 bg-gray-100 dark:text-gray-400 dark:bg-gray-900/20'
			default: return 'text-gray-600 bg-gray-100 dark:text-gray-400 dark:bg-gray-900/20'
		}
	}

	const formatDuration = (minutes: number) => {
		const hours = Math.floor(minutes / 60)
		const mins = minutes % 60
		return hours > 0 ? `${hours}h ${mins}m` : `${mins}m`
	}

	const formatDistance = (miles: number) => {
		return miles > 0 ? `${miles.toFixed(1)} mi` : 'N/A'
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
				className="bg-white dark:bg-gray-800 rounded-2xl shadow-2xl w-full max-w-4xl max-h-[90vh] overflow-y-auto"
			>
				{/* Header */}
				<div className="flex items-center justify-between p-6 border-b border-gray-200 dark:border-gray-700">
					<div className="flex items-center space-x-3">
						<div className="w-10 h-10 bg-gradient-to-r from-green-500 to-blue-600 rounded-xl flex items-center justify-center">
							<MapPinIcon className="w-6 h-6 text-white" />
						</div>
						<div>
							<h2 className="text-xl font-bold text-gray-900 dark:text-white">
								Travel Coordinator
							</h2>
							<p className="text-sm text-gray-500 dark:text-gray-400">
								AI-powered travel planning and booking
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
				<div className="p-6 space-y-6">
					{/* Travel Alerts */}
					{(trafficAlerts.length > 0 || weatherAlerts.length > 0) && (
						<div className="space-y-3">
							{trafficAlerts.map((alert, index) => (
								<div key={`traffic-${index}`} className="flex items-start space-x-3 p-3 bg-orange-50 dark:bg-orange-900/20 border border-orange-200 dark:border-orange-800 rounded-lg">
									<ExclamationTriangleIcon className="w-5 h-5 text-orange-600 dark:text-orange-400 mt-0.5" />
									<p className="text-sm text-orange-800 dark:text-orange-200">{alert}</p>
								</div>
							))}
							{weatherAlerts.map((alert, index) => (
								<div key={`weather-${index}`} className="flex items-start space-x-3 p-3 bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg">
									<SparklesIcon className="w-5 h-5 text-blue-600 dark:text-blue-400 mt-0.5" />
									<p className="text-sm text-blue-800 dark:text-blue-200">{alert}</p>
								</div>
							))}
						</div>
					)}

					{/* Travel Request Form */}
					<div className="bg-gray-50 dark:bg-gray-700 rounded-xl p-6">
						<h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
							Plan Your Trip
						</h3>
						<div className="grid grid-cols-1 md:grid-cols-2 gap-4">
							<div>
								<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
									<MapPinIcon className="w-4 h-4 inline mr-1" />
									From
								</label>
								<input
									type="text"
									value={travelRequest.origin}
									onChange={(e) => setTravelRequest(prev => ({ ...prev, origin: e.target.value }))}
									placeholder="Enter origin address"
									className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white placeholder-gray-500 dark:placeholder-gray-400 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
								/>
							</div>
							<div>
								<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
									<MapPinIcon className="w-4 h-4 inline mr-1" />
									To
								</label>
								<input
									type="text"
									value={travelRequest.destination}
									onChange={(e) => setTravelRequest(prev => ({ ...prev, destination: e.target.value }))}
									placeholder="Enter destination address"
									className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white placeholder-gray-500 dark:placeholder-gray-400 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
								/>
							</div>
							<div>
								<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
									<ClockIcon className="w-4 h-4 inline mr-1" />
									Departure Time
								</label>
								<input
									type="datetime-local"
									value={travelRequest.departure_time}
									onChange={(e) => setTravelRequest(prev => ({ ...prev, departure_time: e.target.value }))}
									className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-blue-500 focus:border-transparent"
								/>
							</div>
							<div>
								<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
									Preferred Mode
								</label>
								<select
									value={travelRequest.preferred_mode || ''}
									onChange={(e) => setTravelRequest(prev => ({ ...prev, preferred_mode: e.target.value }))}
									className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-blue-500 focus:border-transparent"
								>
									<option value="">Any mode</option>
									{travelModes.map(mode => (
										<option key={mode.id} value={mode.id}>
											{mode.icon} {mode.label}
										</option>
									))}
								</select>
							</div>
						</div>

						{/* Accessibility Options */}
						<div className="mt-4">
							<label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
								Accessibility Needs
							</label>
							<div className="flex flex-wrap gap-2">
								{accessibilityOptions.map(option => (
									<label key={option.id} className="flex items-center space-x-2">
										<input
											type="checkbox"
											checked={travelRequest.accessibility_needs?.includes(option.id) || false}
											onChange={(e) => {
												const needs = travelRequest.accessibility_needs || []
												if (e.target.checked) {
													setTravelRequest(prev => ({ 
														...prev, 
														accessibility_needs: [...needs, option.id] 
													}))
												} else {
													setTravelRequest(prev => ({ 
														...prev, 
														accessibility_needs: needs.filter(n => n !== option.id) 
													}))
												}
											}}
											className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
										/>
										<span className="text-sm text-gray-700 dark:text-gray-300">{option.label}</span>
									</label>
								))}
							</div>
						</div>

						<button
							onClick={searchTravelOptions}
							disabled={isLoading}
							className="mt-4 w-full py-3 px-4 bg-gradient-to-r from-green-500 to-blue-600 hover:from-green-600 hover:to-blue-700 disabled:from-gray-300 disabled:to-gray-400 disabled:cursor-not-allowed text-white font-medium rounded-lg transition-all duration-200 shadow-lg hover:shadow-xl"
						>
							{isLoading ? (
								<div className="flex items-center justify-center">
									<ArrowPathIcon className="w-5 h-5 animate-spin mr-2" />
									Searching...
								</div>
							) : (
								'Search Travel Options'
							)}
						</button>
					</div>

					{/* Travel Options */}
					{travelOptions.length > 0 && (
						<div className="space-y-4">
							<h3 className="text-lg font-semibold text-gray-900 dark:text-white">
								Available Options
							</h3>
							{travelOptions.map((option) => (
								<motion.div
									key={option.id}
									initial={{ opacity: 0, y: 20 }}
									animate={{ opacity: 1, y: 0 }}
									className="bg-white dark:bg-gray-700 rounded-xl p-6 border border-gray-200 dark:border-gray-600"
								>
									<div className="flex items-start justify-between">
										<div className="flex-1">
											<div className="flex items-center space-x-3 mb-3">
												<span className="text-2xl">{getModeIcon(option.type)}</span>
												<div>
													<h4 className="font-semibold text-gray-900 dark:text-white">
														{option.type.charAt(0).toUpperCase() + option.type.slice(1).replace('_', ' ')}
														{option.provider && ` - ${option.provider}`}
													</h4>
													{option.traffic_delay && (
														<p className="text-sm text-orange-600 dark:text-orange-400">
															⚠️ Traffic delay: +{option.traffic_delay} minutes
														</p>
													)}
												</div>
											</div>

											<div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
												<div className="flex items-center space-x-2">
													<ClockIcon className="w-4 h-4 text-gray-500" />
													<span className="text-gray-600 dark:text-gray-400">
														{formatDuration(option.duration)}
													</span>
												</div>
												<div className="flex items-center space-x-2">
													<MapPinIcon className="w-4 h-4 text-gray-500" />
													<span className="text-gray-600 dark:text-gray-400">
														{formatDistance(option.distance)}
													</span>
												</div>
												<div className="flex items-center space-x-2">
													<span className="text-gray-500">💰</span>
													<span className="text-gray-600 dark:text-gray-400">
														${option.cost.toFixed(2)}
													</span>
												</div>
												<div className="flex items-center space-x-2">
													<span className={`px-2 py-1 rounded-full text-xs font-medium ${getModeColor(option.type)}`}>
														{option.status}
													</span>
												</div>
											</div>

											{option.route.length > 0 && (
												<div className="mt-3">
													<p className="text-sm text-gray-600 dark:text-gray-400 mb-1">Route:</p>
													<div className="flex flex-wrap gap-1">
														{option.route.map((step, index) => (
															<span key={index} className="px-2 py-1 bg-gray-100 dark:bg-gray-600 text-gray-700 dark:text-gray-300 text-xs rounded">
																{step}
															</span>
														))}
													</div>
												</div>
											)}
										</div>

										<div className="flex items-center space-x-2 ml-4">
											{option.booking_url && (
												<button
													onClick={() => window.open(option.booking_url, '_blank')}
													className="px-4 py-2 bg-blue-500 hover:bg-blue-600 text-white text-sm rounded-lg transition-colors"
												>
													Book Now
												</button>
											)}
											<button
												onClick={() => bookTravel(option)}
												disabled={isBooking}
												className="px-4 py-2 bg-green-500 hover:bg-green-600 disabled:bg-gray-300 disabled:cursor-not-allowed text-white text-sm rounded-lg transition-colors"
											>
												{isBooking ? 'Booking...' : 'Book'}
											</button>
										</div>
									</div>
								</motion.div>
							))}
						</div>
					)}
				</div>
			</motion.div>
		</motion.div>
	)
}

export default TravelCoordinator

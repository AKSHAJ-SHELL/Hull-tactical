/** @type {import('next').NextConfig} */
const nextConfig = {
	// Remove static export for development
	// output: 'export',
	trailingSlash: true,
	images: {
		unoptimized: true
	},
	env: {
		NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
		NEXT_PUBLIC_ML_URL: process.env.NEXT_PUBLIC_ML_URL || 'http://localhost:8001'
	},
	// Add API rewrites for development
	async rewrites() {
		return [
			{
				source: '/api/:path*',
				destination: 'http://api:8000/api/:path*',
			},
		]
	},
}

module.exports = nextConfig

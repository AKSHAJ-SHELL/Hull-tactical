from fastapi import FastAPI
import structlog
import uvicorn

logger = structlog.get_logger()

def create_app() -> FastAPI:
	"""Create and configure FastAPI application"""
	
	app = FastAPI(
		title='AI Secretary ML Service',
		description='Machine Learning service for AI Secretary',
		version='1.0.0',
		docs_url='/docs',
		redoc_url='/redoc'
	)

	@app.get('/health')
	async def health_check():
		"""Health check endpoint"""
		return {'status': 'healthy', 'version': '1.0.0', 'service': 'ml'}

	return app

app = create_app()

if __name__ == '__main__':
	uvicorn.run(
		'main:app',
		host='0.0.0.0',
		port=8001,
		reload=True,
		log_level='info'
	)

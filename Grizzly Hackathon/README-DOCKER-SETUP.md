# Docker Setup Guide

Complete Docker containerization for the AI Agent Task Scheduler.

## Services

1. **PostgreSQL Database** (`db`) - Port 5432
2. **FastAPI Backend** (`backend`) - Port 8000
3. **React Frontend** (`frontend`) - Port 3000 (production) or 5173 (development)

## Quick Start

### Development Mode (with hot reload)

```bash
# Start all services
docker-compose -f docker-compose.dev.yml up --build

# Or start in background
docker-compose -f docker-compose.dev.yml up -d --build
```

Access:
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- Database: localhost:5432

### Production Mode

```bash
# Build and start all services
docker-compose up --build

# Or start in background
docker-compose up -d --build
```

Access:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Database: localhost:5432

## Individual Services

### Start only database
```bash
docker-compose up -d db
```

### Start backend only
```bash
docker-compose up -d db backend
```

### Start frontend only (development)
```bash
docker-compose -f docker-compose.dev.yml up -d frontend
```

## Environment Variables

Create a `.env` file in the project root:

```env
# Gemini API
GEMINI_API_KEY=your_gemini_api_key_here

# Sentiment Analysis API
SENTIMENT_API_ENDPOINT=https://api.sentiment.example/v1/analyze
SENTIMENT_API_KEY=your_sentiment_api_key_here

# Timezone
TIMEZONE=America/Los_Angeles

# Database (automatically set in Docker)
DATABASE_URL=postgresql://grizzly_user:grizzly_password@db:5432/grizzly_db
```

## Useful Commands

```bash
# View logs
docker-compose logs -f [service_name]

# Stop all services
docker-compose down

# Stop and remove volumes (deletes database data)
docker-compose down -v

# Rebuild specific service
docker-compose build [service_name]

# Execute command in container
docker-compose exec backend python main.py
docker-compose exec db psql -U grizzly_user -d grizzly_db
```

## Network

All services are on the `grizzly-network` bridge network and can communicate using service names:
- Frontend → Backend: `http://backend:8000`
- Backend → Database: `postgresql://grizzly_user:grizzly_password@db:5432/grizzly_db`

## Volumes

- `postgres_data`: Persistent database storage
- `./src:/app/src`: Backend source code (development hot reload)
- `./frontend/ui:/app`: Frontend source code (development hot reload)

## Health Checks

- Database: Checks PostgreSQL readiness
- Backend: Checks `/health` endpoint

Services wait for dependencies to be healthy before starting.


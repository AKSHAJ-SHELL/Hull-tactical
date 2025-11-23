#!/bin/bash
# Quick start script for Docker containers (development mode)

echo "🚀 Starting AI Agent Task Scheduler (Development Mode)..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  Warning: .env file not found. Creating from env.example..."
    cp env.example .env
    echo "📝 Please update .env with your API keys before starting!"
fi

# Start services
echo "🐳 Starting Docker containers in development mode..."
docker-compose -f docker-compose.dev.yml up --build

echo ""
echo "✅ Services started!"
echo ""
echo "📍 Access points:"
echo "   Frontend:  http://localhost:5173 (with hot reload)"
echo "   Backend:   http://localhost:8000 (with hot reload)"
echo "   Database:  localhost:5432"
echo ""
echo "📊 View logs: docker-compose -f docker-compose.dev.yml logs -f"
echo "🛑 Stop:      docker-compose -f docker-compose.dev.yml down"


#!/bin/bash
# Quick start script for Docker containers

echo "🚀 Starting AI Agent Task Scheduler..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  Warning: .env file not found. Creating from env.example..."
    cp env.example .env
    echo "📝 Please update .env with your API keys before starting!"
fi

# Start services
echo "🐳 Starting Docker containers..."
docker-compose up --build -d

echo ""
echo "✅ Services started!"
echo ""
echo "📍 Access points:"
echo "   Frontend:  http://localhost:3000"
echo "   Backend:   http://localhost:8000"
echo "   Database:  localhost:5432"
echo ""
echo "📊 View logs: docker-compose logs -f"
echo "🛑 Stop:      docker-compose down"


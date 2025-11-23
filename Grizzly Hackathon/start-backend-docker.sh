#!/bin/bash

# Start AI Backend in Docker
echo "🐳 Starting AI Backend in Docker..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker."
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from env.example..."
    if [ -f env.example ]; then
        cp env.example .env
        echo "✅ Created .env file. Please update it with your configuration."
    else
        echo "❌ env.example not found. Please create a .env file."
        exit 1
    fi
fi

# Stop existing container if running
echo "🛑 Stopping existing container (if any)..."
docker-compose -f docker-compose.backend.yml down 2>/dev/null

# Build and start the container
echo "🔨 Building and starting AI Backend container..."
docker-compose -f docker-compose.backend.yml up -d --build

# Wait for health check
echo "⏳ Waiting for backend to be healthy..."
max_attempts=30
attempt=0
healthy=false

while [ $attempt -lt $max_attempts ] && [ "$healthy" = false ]; do
    sleep 2
    attempt=$((attempt + 1))
    
    if curl -f http://localhost:8000/health > /dev/null 2>&1; then
        healthy=true
        echo "✅ Backend is healthy and running!"
        echo "📍 Backend URL: http://localhost:8000"
        echo "📚 API Docs: http://localhost:8000/docs"
    else
        echo -n "."
    fi
done

if [ "$healthy" = false ]; then
    echo ""
    echo "⚠️  Backend may still be starting. Check logs with:"
    echo "   docker-compose -f docker-compose.backend.yml logs -f"
else
    echo ""
    echo "🎉 AI Backend is ready!"
    echo ""
    echo "Useful commands:"
    echo "  View logs:    docker-compose -f docker-compose.backend.yml logs -f"
    echo "  Stop backend: docker-compose -f docker-compose.backend.yml down"
    echo "  Restart:      docker-compose -f docker-compose.backend.yml restart"
fi


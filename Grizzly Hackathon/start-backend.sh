#!/bin/bash
# Bash script to start the FastAPI backend server

echo "🚀 Starting AI Agent Backend Server..."
echo ""

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found. Creating from env.example..."
    if [ -f "env.example" ]; then
        cp env.example .env
        echo "✅ Created .env file. Please update it with your API keys."
    else
        echo "❌ Error: env.example not found. Please create .env file manually."
        exit 1
    fi
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install/upgrade dependencies
echo "📥 Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

echo ""
echo "✅ Dependencies installed!"
echo ""
echo "🌐 Starting FastAPI server on http://localhost:8000"
echo "📖 API docs available at http://localhost:8000/docs"
echo "💬 Chat endpoint: http://localhost:8000/api/chat"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the server
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000


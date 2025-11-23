#!/bin/bash
# Bash script to start the Flask Form Handler server

echo "🚀 Starting Flask Form Handler Server..."
echo ""

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found. Creating from env.example..."
    if [ -f "env.example" ]; then
        cp env.example .env
        echo "✅ Created .env file. Please update it with your configuration."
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

# Install Flask dependencies
echo "📥 Installing Flask dependencies..."
pip install -q --upgrade pip
pip install -q -r flask_requirements.txt

echo ""
echo "✅ Dependencies installed!"
echo ""
echo "🌐 Starting Flask server on http://localhost:${FLASK_PORT:-5000}"
echo "📖 Backend URL: ${BACKEND_URL:-http://localhost:8000}"
echo ""
echo "Available endpoints:"
echo "  POST /api/configure/openai - Configure OpenAI API key"
echo "  GET  /api/configure/openai/status - Check OpenAI API key status"
echo "  POST /api/forms/tasks - Submit task form"
echo "  POST /api/forms/habits - Submit habit form"
echo "  POST /api/forms/schedule - Submit full schedule request"
echo "  GET  /health - Health check"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Load environment variables
export $(cat .env | grep -v '^#' | xargs)

# Start the Flask server
python flask_app.py


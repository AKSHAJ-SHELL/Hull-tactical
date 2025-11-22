#!/bin/bash

# AI Secretary Startup Script
# This script sets up and starts the AI Secretary application

set -e

echo "🚀 Starting AI Secretary..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is installed
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    print_success "Docker and Docker Compose are installed"
}

# Check if required ports are available
check_ports() {
    local ports=(3000 8000 8001 5432 6379 9000 9001)
    local occupied_ports=()
    
    for port in "${ports[@]}"; do
        if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
            occupied_ports+=($port)
        fi
    done
    
    if [ ${#occupied_ports[@]} -ne 0 ]; then
        print_warning "The following ports are already in use: ${occupied_ports[*]}"
        print_warning "You may need to stop the services using these ports or change the port configuration"
    else
        print_success "All required ports are available"
    fi
}

# Create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    
    mkdir -p logs
    mkdir -p data/postgres
    mkdir -p data/redis
    mkdir -p data/minio
    mkdir -p models
    mkdir -p shared
    
    print_success "Directories created"
}

# Create environment files
create_env_files() {
    print_status "Creating environment files..."
    
    # Backend .env
    if [ ! -f backend/.env ]; then
        cat > backend/.env << EOF
# Environment
ENVIRONMENT=development
DEBUG=true

# Database
DATABASE_URL=postgresql://postgres:postgres@postgres:5432/ai_secretary

# Redis
REDIS_URL=redis://redis:6379

# MinIO/S3
MINIO_ENDPOINT=minio:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin123
MINIO_BUCKET=ai-secretary

# Security
SECRET_KEY=your-secret-key-change-in-production-$(openssl rand -hex 32)
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS
CORS_ORIGINS=["http://localhost:3000", "http://localhost:3010"]
ALLOWED_HOSTS=["localhost", "127.0.0.1"]

# Rate Limiting
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=60

# ML Service
ML_SERVICE_URL=http://ml-service:8001

# External APIs (Add your API keys here)
GMAIL_CLIENT_ID=
GMAIL_CLIENT_SECRET=
LINKEDIN_CLIENT_ID=
LINKEDIN_CLIENT_SECRET=
SLACK_CLIENT_ID=
SLACK_CLIENT_SECRET=

# Encryption
ENCRYPTION_KEY=$(openssl rand -hex 32)

# Monitoring
JAEGER_ENDPOINT=
PROMETHEUS_PORT=9090
EOF
        print_success "Backend .env file created"
    fi
    
    # ML Pipeline .env
    if [ ! -f ml-pipeline/.env ]; then
        cat > ml-pipeline/.env << EOF
# Environment
ENVIRONMENT=development
DEBUG=true

# Database
DATABASE_URL=postgresql://postgres:postgres@postgres:5432/ai_secretary

# Redis
REDIS_URL=redis://redis:6379

# MinIO/S3
MINIO_ENDPOINT=minio:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin123
MINIO_BUCKET=ai-secretary-ml

# ML Configuration
MODEL_REGISTRY_PATH=./models
MLFLOW_TRACKING_URI=http://localhost:5000
WANDB_PROJECT=ai-secretary

# Model Settings
MAX_SEQUENCE_LENGTH=512
BATCH_SIZE=16
LEARNING_RATE=2e-5
NUM_EPOCHS=3

# CORS
CORS_ORIGINS=["http://localhost:3000", "http://localhost:3010"]
ALLOWED_HOSTS=["localhost", "127.0.0.1"]

# Rate Limiting
RATE_LIMIT_REQUESTS=50
RATE_LIMIT_WINDOW=60

# External APIs (Add your API keys here)
OPENAI_API_KEY=
HUGGINGFACE_API_KEY=

# Monitoring
JAEGER_ENDPOINT=
PROMETHEUS_PORT=9091
EOF
        print_success "ML Pipeline .env file created"
    fi
    
    # Frontend .env.local
    if [ ! -f frontend/.env.local ]; then
        cat > frontend/.env.local << EOF
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_ML_URL=http://localhost:8001
EOF
        print_success "Frontend .env.local file created"
    fi
}

# Build Docker images
build_images() {
    print_status "Building Docker images..."
    
    docker-compose build --parallel
    
    print_success "Docker images built"
}

# Start services
start_services() {
    print_status "Starting services..."
    
    # Start infrastructure services first
    docker-compose up -d postgres redis minio
    
    # Wait for services to be ready
    print_status "Waiting for infrastructure services to be ready..."
    sleep 10
    
    # Start application services
    docker-compose up -d api ml-service worker frontend nginx
    
    print_success "All services started"
}

# Wait for services to be healthy
wait_for_services() {
    print_status "Waiting for services to be healthy..."
    
    local max_attempts=30
    local attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        if curl -f http://localhost:8000/health >/dev/null 2>&1 && \
           curl -f http://localhost:8001/health >/dev/null 2>&1 && \
           curl -f http://localhost:3010 >/dev/null 2>&1; then
            print_success "All services are healthy"
            return 0
        fi
        
        print_status "Attempt $attempt/$max_attempts - Services not ready yet..."
        sleep 10
        attempt=$((attempt + 1))
    done
    
    print_error "Services failed to become healthy within the timeout period"
    return 1
}

# Show service status
show_status() {
    print_status "Service Status:"
    echo ""
    
    # Check if services are running
    if docker-compose ps | grep -q "Up"; then
        docker-compose ps
    else
        print_error "No services are running"
        return 1
    fi
    
    echo ""
    print_status "Service URLs:"
    echo "  Frontend: http://localhost:3010"
    echo "  API: http://localhost:8000"
    echo "  ML Service: http://localhost:8001"
    echo "  API Docs: http://localhost:8000/docs"
    echo "  ML Docs: http://localhost:8001/docs"
    echo "  MinIO Console: http://localhost:9001"
    echo ""
}

# Open browser
open_browser() {
    if command -v xdg-open &> /dev/null; then
        xdg-open http://localhost:3010
    elif command -v open &> /dev/null; then
        open http://localhost:3010
    elif command -v start &> /dev/null; then
        start http://localhost:3010
    else
        print_warning "Could not automatically open browser. Please visit http://localhost:3010"
    fi
}

# Main execution
main() {
    echo "🔑 AI Secretary - Intelligent Personal Assistant"
    echo "================================================"
    echo ""
    
    # Pre-flight checks
    check_docker
    check_ports
    
    # Setup
    create_directories
    create_env_files
    
    # Build and start
    build_images
    start_services
    
    # Wait for services
    if wait_for_services; then
        show_status
        print_success "AI Secretary is ready!"
        echo ""
        print_status "Opening browser..."
        open_browser
    else
        print_error "Failed to start AI Secretary"
        echo ""
        print_status "Troubleshooting:"
        echo "  1. Check Docker logs: docker-compose logs"
        echo "  2. Check service status: docker-compose ps"
        echo "  3. Restart services: docker-compose restart"
        echo "  4. Full restart: docker-compose down && docker-compose up -d"
        exit 1
    fi
}

# Handle script arguments
case "${1:-}" in
    "stop")
        print_status "Stopping AI Secretary..."
        docker-compose down
        print_success "AI Secretary stopped"
        ;;
    "restart")
        print_status "Restarting AI Secretary..."
        docker-compose restart
        print_success "AI Secretary restarted"
        ;;
    "logs")
        docker-compose logs -f
        ;;
    "status")
        show_status
        ;;
    "clean")
        print_status "Cleaning up AI Secretary..."
        docker-compose down -v
        docker system prune -f
        print_success "Cleanup completed"
        ;;
    "help"|"-h"|"--help")
        echo "AI Secretary Management Script"
        echo ""
        echo "Usage: $0 [command]"
        echo ""
        echo "Commands:"
        echo "  (no args)  Start AI Secretary"
        echo "  stop       Stop all services"
        echo "  restart    Restart all services"
        echo "  logs       Show service logs"
        echo "  status     Show service status"
        echo "  clean      Stop and remove all data"
        echo "  help       Show this help message"
        ;;
    *)
        main
        ;;
esac

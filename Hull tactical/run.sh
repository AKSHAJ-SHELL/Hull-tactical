#!/bin/bash

# Shell script for running the full Hull Tactical Pipeline
# Captures logs and handles errors gracefully

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="${SCRIPT_DIR}/artifacts/logs"
LOG_FILE="${LOG_DIR}/pipeline_$(date +%Y%m%d_%H%M%S).log"

# Create log directory
mkdir -p "${LOG_DIR}"

# Function to log messages
log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1" | tee -a "${LOG_FILE}"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1" | tee -a "${LOG_FILE}"
}

warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1" | tee -a "${LOG_FILE}"
}

# Check Python
if ! command -v python3 &> /dev/null; then
    error "Python 3 is not installed"
    exit 1
fi

log "Starting Hull Tactical Market Prediction Pipeline"
log "Log file: ${LOG_FILE}"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    log "Activating virtual environment..."
    source venv/bin/activate
elif [ -d ".venv" ]; then
    log "Activating virtual environment..."
    source .venv/bin/activate
fi

# Check if requirements are installed
if ! python3 -c "import pandas, lightgbm, torch" 2>/dev/null; then
    warning "Some dependencies may be missing. Installing requirements..."
    pip install -q -r requirements.txt
fi

# Change to script directory
cd "${SCRIPT_DIR}"

# Run pipeline
log "Executing pipeline..."
if python3 pipeline.py "$@" 2>&1 | tee -a "${LOG_FILE}"; then
    log "Pipeline completed successfully!"
    exit 0
else
    error "Pipeline failed. Check log file: ${LOG_FILE}"
    exit 1
fi


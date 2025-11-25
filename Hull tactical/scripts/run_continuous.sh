#!/bin/bash

# Shell script for running continuous training
# Monitors data and retrains models automatically

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="${SCRIPT_DIR}/../artifacts/logs"

# Default values
TRAIN_FILE="${1:-data/raw/train.csv}"
TEST_FILE="${2:-data/raw/test.csv}"
TARGET_COL="${3:-target}"
RETRAIN_INTERVAL="${4:-24}"
MIN_IMPROVEMENT="${5:-0.01}"

log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

log "Starting Continuous Training"
log "Train file: ${TRAIN_FILE}"
log "Test file: ${TEST_FILE}"
log "Target column: ${TARGET_COL}"
log "Retrain interval: ${RETRAIN_INTERVAL} hours"
log "Min improvement: ${MIN_IMPROVEMENT}"

# Activate virtual environment if exists
if [ -d "venv" ]; then
    source venv/bin/activate
elif [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# Change to script directory
cd "${SCRIPT_DIR}/.."

# Run continuous training
python scripts/continuous_training.py \
    --train_file "${TRAIN_FILE}" \
    --test_file "${TEST_FILE}" \
    --target_col "${TARGET_COL}" \
    --retrain_interval "${RETRAIN_INTERVAL}" \
    --min_improvement "${MIN_IMPROVEMENT}"


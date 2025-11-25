# Dockerfile for Hull Tactical Market Prediction Pipeline
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    gcc \
    g++ \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy project code
COPY . .

# Create necessary directories
RUN mkdir -p data/raw data/processed data/external \
    models/lightgbm models/lstm models/ensemble \
    artifacts/metrics artifacts/backtests artifacts/submissions artifacts/logs

# Expose Flask API port
EXPOSE 5000

# Default command (can be overridden)
CMD ["python", "pipeline.py"]

# Alternative: Run Flask API
# CMD ["python", "api/app.py"]


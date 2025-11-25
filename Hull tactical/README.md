# Hull Tactical Market Prediction Pipeline

A production-ready, leaderboard-competitive pipeline for the "Hull Tactical Market Prediction" competition on Kaggle. This pipeline implements an ensemble of LightGBM and LSTM models with comprehensive feature engineering, walk-forward cross-validation, risk-aware backtesting, and automated submission handling.

## Features

- **Ensemble Models**: LightGBM + LSTM with weighted predictions
- **Feature Engineering**: Technical indicators (RSI, MACD, Bollinger Bands, ATR, ADX), Hull Moving Average, momentum, volatility features
- **Hyperparameter Tuning**: Optuna-based Bayesian optimization
- **Walk-Forward CV**: Realistic forward-looking validation
- **Risk Metrics**: Sharpe ratio, volatility, max drawdown, Calmar ratio
- **Prefect Orchestration**: DAG-based workflow management
- **Flask API**: RESTful API for serving predictions
- **Interactive Dashboard**: Streamlit dashboard for metrics visualization
- **Artifact Versioning**: Timestamp and hash-based versioning for reproducibility
- **Kaggle Integration**: Automated submission with max 5 submissions guard
- **Docker Support**: Fully reproducible containerized environment

## Project Structure

```
hull_tactical/
├── data/
│   ├── raw/              # Raw competition data
│   ├── processed/        # Processed features (cached)
│   └── external/         # Allowed external data sources
├── models/
│   ├── lightgbm/         # LightGBM model artifacts
│   ├── lstm/             # LSTM model artifacts
│   └── ensemble/         # Ensemble weights/config
├── artifacts/
│   ├── metrics/          # CV metrics, backtest results (timestamped)
│   ├── backtests/        # Backtest reports and charts
│   ├── submissions/      # Submission CSVs with versioning
│   └── logs/             # Pipeline execution logs
├── scripts/
│   ├── extract_features.py
│   ├── train_lightgbm.py
│   ├── train_lstm.py
│   ├── backtest.py
│   ├── predict.py
│   └── submit_kaggle.py
├── dags/
│   └── hull_pipeline_flow.py  # Prefect DAG
├── api/
│   └── app.py            # Flask API for serving predictions
├── dashboard/
│   └── dashboard.py      # Streamlit interactive dashboard
├── utils/
│   ├── data_loader.py
│   ├── feature_utils.py
│   ├── model_utils.py
│   ├── metrics_utils.py
│   └── versioning.py
├── pipeline.py           # Local orchestrator
├── run.sh                # Shell script for full pipeline
├── Dockerfile
├── requirements.txt
└── README.md
```

## Installation

### Prerequisites

- Python 3.9+
- pip
- (Optional) Docker for containerized execution

### Setup

1. **Clone the repository** (or navigate to project directory)

2. **Create virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Set up Kaggle API** (for submissions):
```bash
# Install Kaggle CLI
pip install kaggle

# Configure Kaggle credentials
# Place kaggle.json in ~/.kaggle/ (or set KAGGLE_USERNAME and KAGGLE_KEY environment variables)
```

## Usage

### Quick Start

Run the full pipeline:
```bash
# Using shell script
./run.sh

# Or using Python directly
python pipeline.py

# With custom target column (if your target is not named "target")
python pipeline.py --target_col forward_returns

# With custom file paths
python pipeline.py \
    --train_file "data/raw/train (2).csv" \
    --test_file "data/raw/test (2).csv" \
    --target_col forward_returns
```

### Individual Steps

#### 1. Feature Extraction
```bash
python scripts/extract_features.py \
    --train_file data/raw/train.csv \
    --test_file data/raw/test.csv \
    --cache
```

#### 2. Train LightGBM
```bash
python scripts/train_lightgbm.py \
    --features_file data/processed/train_features.csv \
    --n_trials 50
```

#### 3. Train LSTM
```bash
python scripts/train_lstm.py \
    --features_file data/processed/train_features.csv \
    --n_trials 30 \
    --sequence_length 60
```

#### 4. Backtest
```bash
python scripts/backtest.py \
    --features_file data/processed/train_features.csv \
    --lightgbm_model models/lightgbm/lightgbm_YYYYMMDD_HHMMSS.txt \
    --lstm_model models/lstm/lstm_YYYYMMDD_HHMMSS.pth
```

#### 5. Generate Predictions
```bash
python scripts/predict.py \
    --test_features_file data/processed/test_features.csv \
    --lightgbm_model models/lightgbm/lightgbm_YYYYMMDD_HHMMSS.txt \
    --lstm_model models/lstm/lstm_YYYYMMDD_HHMMSS.pth \
    --output_file artifacts/submissions/submission.csv
```

#### 6. Submit to Kaggle
```bash
python scripts/submit_kaggle.py \
    --submission_file artifacts/submissions/submission.csv \
    --competition hull-tactical-market-prediction \
    --message "Ensemble submission"
```

### Using Prefect DAG

```bash
# Run Prefect flow
python dags/hull_pipeline_flow.py

# Or use Prefect CLI
prefect deployment build dags/hull_pipeline_flow.py:hull_pipeline_flow -n hull-pipeline
prefect deployment apply hull_pipeline_flow-deployment.yaml
prefect deployment run hull_pipeline_flow/hull-pipeline
```

### Flask API

Start the API server:
```bash
python api/app.py
```

API endpoints:
- `GET /health` - Health check
- `POST /predict` - Single prediction
- `POST /predict_batch` - Batch predictions
- `GET /metrics` - Latest model metrics
- `POST /reload` - Reload models

Example:
```bash
curl -X POST http://localhost:5000/predict \
    -H "Content-Type: application/json" \
    -d '{"features": {"feature1": 1.0, "feature2": 2.0, ...}}'
```

### Streamlit Dashboard

Launch the interactive dashboard:
```bash
streamlit run dashboard/dashboard.py
```

Access at `http://localhost:8501`

## Docker Usage

### Build Image
```bash
docker build -t hull-tactical-pipeline .
```

### Run Pipeline
```bash
docker run --rm \
    -v $(pwd)/data:/app/data \
    -v $(pwd)/models:/app/models \
    -v $(pwd)/artifacts:/app/artifacts \
    hull-tactical-pipeline python pipeline.py
```

### Run Flask API
```bash
docker run --rm -p 5000:5000 \
    -v $(pwd)/models:/app/models \
    hull-tactical-pipeline python api/app.py
```

## Configuration

### Hyperparameters

Default hyperparameter search spaces:

**LightGBM**:
- `max_depth`: 3-10
- `num_leaves`: 15-300
- `learning_rate`: 0.01-0.3
- `num_boost_round`: 100-2000

**LSTM**:
- `hidden_size`: 32-256
- `num_layers`: 2-3
- `learning_rate`: 0.0001-0.01
- `batch_size`: 32-128
- `epochs`: 10-100

### Ensemble Weights

Default: LightGBM (0.6) + LSTM (0.4)

Can be adjusted in `scripts/predict.py` or via ensemble config file.

## Validation & Backtesting

The pipeline uses **walk-forward cross-validation** to ensure realistic performance estimation:

1. **Expanding Window**: Training set grows over time
2. **Rolling Window**: Fixed-size training window that moves forward
3. **Risk Metrics**: Sharpe ratio, volatility, max drawdown, Calmar ratio

Backtest visualizations include:
- Equity curve
- Drawdown chart
- Rolling Sharpe ratio
- Returns distribution
- Position sizes over time

## Kaggle Submission

The submission script:
- Validates submission format (sample_id, target columns)
- Tracks submission count (max 5 submissions)
- Saves submission metadata
- Integrates with Kaggle API

**Important**: The pipeline respects the max 5 submissions rule and will prevent additional submissions.

## Artifact Versioning

All artifacts (models, metrics, submissions, backtests) are versioned using:
- **Timestamp-based**: `YYYYMMDD_HHMMSS` format
- **Hash-based**: MD5 hash of file content (for models)
- **Manifest tracking**: JSON manifest tracks all versions

Access version history via `utils/versioning.py` or the dashboard.

## Error Handling

The pipeline includes comprehensive error handling:
- Try/except blocks in all scripts
- Graceful degradation (fallback to defaults)
- Detailed logging to `artifacts/logs/`
- Validation at each step

## Performance Optimization

- **Feature Caching**: Processed features saved to disk
- **Model Checkpointing**: Resume training from checkpoints
- **Batch Inference**: Efficient LSTM batch processing
- **Early Stopping**: Prevents overfitting
- **Parallel Training**: LightGBM and LSTM can train in parallel (with Prefect)

## Competition Constraints

- **Runtime**: CPU Notebook ≤ 9 hours / GPU Notebook ≤ 9 hours
- **Internet**: Disabled during execution (except allowed external data)
- **Submissions**: Max 5 submissions per day
- **Format**: submission.csv with columns (sample_id, target)

## Continuous Training and Tuning

For continuous model improvement, use the continuous training script:

```bash
# Run continuous training (retrains every 24 hours)
python scripts/continuous_training.py \
    --train_file data/raw/train.csv \
    --target_col forward_returns \
    --retrain_interval 24 \
    --min_improvement 0.01

# Run single iteration (for testing)
python scripts/continuous_training.py \
    --train_file data/raw/train.csv \
    --target_col forward_returns \
    --single_iteration

# With custom settings
python scripts/continuous_training.py \
    --train_file data/raw/train.csv \
    --target_col forward_returns \
    --retrain_interval 12 \
    --min_improvement 0.005 \
    --max_iterations 100 \
    --n_trials_lgb 30 \
    --n_trials_lstm 20
```

**Features:**
- Automatic retraining at configurable intervals
- Data update detection
- Performance monitoring (tracks Sharpe ratio improvements)
- Only accepts models that improve beyond threshold
- State persistence (resumes after restart)
- Training history tracking

**State Management:**
- State saved to `artifacts/continuous_training_state.json`
- Tracks best model, iteration count, and training history
- Automatically resumes from last state

## Troubleshooting

### Common Issues

1. **Missing dependencies**: Run `pip install -r requirements.txt`
2. **Kaggle API errors**: Check credentials in `~/.kaggle/kaggle.json`
3. **CUDA errors**: Set `--device cpu` for LSTM training
4. **Memory issues**: Reduce `n_trials` or `batch_size`

### Logs

Check logs in `artifacts/logs/` for detailed error messages.

## License

This project is for Kaggle competition use. Please respect competition rules and guidelines.

## Contributing

This is a competition pipeline. For improvements:
1. Test changes thoroughly
2. Ensure backward compatibility
3. Update documentation
4. Verify Kaggle submission format

## Acknowledgments

- LightGBM: https://lightgbm.readthedocs.io/
- PyTorch: https://pytorch.org/
- Optuna: https://optuna.org/
- Prefect: https://www.prefect.io/
- Streamlit: https://streamlit.io/

---

**Good luck with the competition!** 🚀


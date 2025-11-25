# Continuous Training and Tuning Guide

This guide explains how to use the continuous training and tuning system for automatic model improvement.

## Overview

The continuous training system automatically:
- Monitors your training data for updates
- Retrains models at configurable intervals
- Tracks performance improvements (Sharpe ratio)
- Only accepts models that improve beyond a threshold
- Maintains training history and state

## Quick Start

### Basic Usage

```bash
# Run continuous training with default settings (24-hour intervals)
python scripts/continuous_training.py \
    --train_file "data/raw/train (2).csv" \
    --target_col forward_returns
```

### With Custom Settings

```bash
python scripts/continuous_training.py \
    --train_file "data/raw/train (2).csv" \
    --test_file "data/raw/test (2).csv" \
    --target_col forward_returns \
    --retrain_interval 12 \
    --min_improvement 0.005 \
    --max_iterations 50 \
    --n_trials_lgb 30 \
    --n_trials_lstm 20
```

### Single Iteration (Testing)

```bash
# Run just one training iteration to test
python scripts/continuous_training.py \
    --train_file "data/raw/train (2).csv" \
    --target_col forward_returns \
    --single_iteration
```

## Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--train_file` | Required | Path to training CSV file |
| `--test_file` | None | Path to test CSV file (optional) |
| `--target_col` | `target` | Name of target column |
| `--retrain_interval` | 24 | Hours between retraining cycles |
| `--min_improvement` | 0.01 | Minimum Sharpe ratio improvement to accept new model |
| `--max_iterations` | Unlimited | Maximum number of training iterations |
| `--n_trials_lgb` | 50 | Number of Optuna trials for LightGBM |
| `--n_trials_lstm` | 30 | Number of Optuna trials for LSTM |
| `--check_data_interval` | 60 | Minutes between data update checks |
| `--single_iteration` | False | Run only one iteration (for testing) |

## How It Works

1. **Initialization**: Loads previous state if exists (best Sharpe, iteration count, history)
2. **Data Monitoring**: Checks for data file updates at regular intervals
3. **Scheduled Retraining**: Runs full pipeline at configured intervals
4. **Performance Tracking**: Compares new model Sharpe ratio with best known
5. **Model Acceptance**: Only accepts models that improve beyond threshold
6. **State Persistence**: Saves state after each iteration

## State Management

The system maintains state in `artifacts/continuous_training_state.json`:

```json
{
  "best_sharpe": 1.2345,
  "best_model_version": "20240101_120000",
  "iteration_count": 10,
  "training_history": [...],
  "last_update": "2024-01-01T12:00:00"
}
```

**Benefits:**
- Resume after restart (knows best model, iteration count)
- Track training history (last 50 iterations)
- Prevents duplicate work

## Monitoring

### Logs

Logs are saved to: `artifacts/logs/continuous_training_YYYYMMDD_HHMMSS.log`

### Console Output

The system prints:
- Current iteration number
- Sharpe ratio for each iteration
- Improvement detection (✓ or ✗)
- Time until next training
- Summary after each iteration

### Example Output

```
================================================================================
Training Iteration #5
================================================================================
Running pipeline: python pipeline.py --train_file data/raw/train.csv ...
Pipeline execution completed
✓ Improvement detected! Sharpe: 1.2456 (improvement: +0.0111)

================================================================================
TRAINING SUMMARY
================================================================================
Total Iterations: 5
Best Sharpe Ratio: 1.2456
Best Model Version: 20240101_120000

Recent Iterations:
  ✓ Iteration 1: Sharpe=1.2000, Improvement=+0.2000
  ✗ Iteration 2: Sharpe=1.1950, Improvement=-0.0050
  ✓ Iteration 3: Sharpe=1.2100, Improvement=+0.0100
  ✗ Iteration 4: Sharpe=1.2345, Improvement=+0.0245
  ✓ Iteration 5: Sharpe=1.2456, Improvement=+0.0111
```

## Best Practices

### 1. Start with Single Iteration

Test your setup first:
```bash
python scripts/continuous_training.py \
    --train_file "data/raw/train (2).csv" \
    --target_col forward_returns \
    --single_iteration
```

### 2. Set Appropriate Thresholds

- **Min Improvement**: Start with 0.01 (1% Sharpe improvement)
  - Too low: Accepts marginal improvements
  - Too high: Rejects valid improvements
  
### 3. Retrain Interval

- **24 hours**: Good for daily data updates
- **12 hours**: For more frequent updates
- **6 hours**: For high-frequency data

### 4. Resource Management

- Reduce `n_trials_lgb` and `n_trials_lstm` for faster iterations
- Use `--max_iterations` to limit total training cycles
- Monitor disk space (models and artifacts accumulate)

### 5. Monitoring

- Check logs regularly
- Review training history in state file
- Monitor disk usage in `artifacts/` directory

## Stopping and Restarting

### Graceful Stop

Press `Ctrl+C` to stop. The system will:
- Save current state
- Print summary
- Exit cleanly

### Restart

Simply run the same command again. The system will:
- Load previous state
- Resume from last iteration
- Continue with same best model tracking

## Troubleshooting

### Issue: "No improvement detected"

**Possible causes:**
- Threshold too high (`--min_improvement`)
- Models already well-optimized
- Data hasn't changed significantly

**Solutions:**
- Lower `--min_improvement` threshold
- Check if data has been updated
- Review training history for patterns

### Issue: "Training iteration failed"

**Check:**
- Training data file exists and is valid
- Target column name is correct
- Sufficient disk space
- Logs in `artifacts/logs/` for detailed errors

### Issue: "State file corrupted"

**Solution:**
- Delete `artifacts/continuous_training_state.json`
- Restart (will start fresh from iteration 1)

## Integration with Pipeline

The continuous training system uses the main pipeline (`pipeline.py`) for each iteration:

1. Feature extraction
2. LightGBM training (with hyperparameter tuning)
3. LSTM training (with hyperparameter tuning)
4. Backtesting
5. Performance evaluation

All pipeline features are available:
- Custom target columns
- Custom file paths
- Hyperparameter tuning
- Walk-forward CV
- Risk metrics

## Advanced Usage

### Custom Hyperparameter Tuning

Modify `scripts/train_lightgbm.py` and `scripts/train_lstm.py` to adjust:
- Optuna search spaces
- Number of trials
- Early stopping criteria

### Custom Performance Metrics

Modify `scripts/continuous_training.py` to track different metrics:
- Volatility
- Max drawdown
- Calmar ratio
- Custom metrics

### Scheduled Execution

Use cron (Linux/Mac) or Task Scheduler (Windows) to run at specific times:

```bash
# Run every day at 2 AM
0 2 * * * cd /path/to/project && python scripts/continuous_training.py --train_file data/raw/train.csv --target_col forward_returns --single_iteration
```

## Summary

The continuous training system provides:
- ✅ Automatic model improvement
- ✅ Performance tracking
- ✅ State persistence
- ✅ Data update detection
- ✅ Configurable intervals
- ✅ Resource management

Perfect for production environments where models need to adapt to new data continuously!


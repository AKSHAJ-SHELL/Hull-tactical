# Quick Start Guide

## Your Data Files

Based on your setup, you have:
- Training: `data/raw/train (2).csv` with target column `forward_returns`
- Test: `data/raw/test (2).csv`

## Commands to Run

### Option 1: Single Pipeline Run

```bash
python pipeline.py \
    --train_file "data/raw/train (2).csv" \
    --test_file "data/raw/test (2).csv" \
    --target_col forward_returns
```

### Option 2: Continuous Training (Recommended)

```bash
# Test first (single iteration)
python scripts/continuous_training.py \
    --train_file "data/raw/train (2).csv" \
    --target_col forward_returns \
    --single_iteration

# Then run continuous (retrains every 24 hours)
python scripts/continuous_training.py \
    --train_file "data/raw/train (2).csv" \
    --target_col forward_returns
```

### Option 3: Custom Continuous Training

```bash
python scripts/continuous_training.py \
    --train_file "data/raw/train (2).csv" \
    --test_file "data/raw/test (2).csv" \
    --target_col forward_returns \
    --retrain_interval 12 \
    --min_improvement 0.005 \
    --max_iterations 100
```

## What Happens

1. **Feature Extraction**: Processes your CSV files, creates technical indicators
2. **Model Training**: Trains LightGBM and LSTM with hyperparameter tuning
3. **Backtesting**: Evaluates models with walk-forward CV
4. **Performance Tracking**: Tracks Sharpe ratio and other metrics
5. **Model Selection**: Only keeps models that improve beyond threshold

## Output Locations

- **Models**: `models/lightgbm/` and `models/lstm/`
- **Backtests**: `artifacts/backtests/`
- **Logs**: `artifacts/logs/`
- **State**: `artifacts/continuous_training_state.json`
- **Predictions**: `artifacts/submissions/submission.csv`

## Monitoring

- **Logs**: Check `artifacts/logs/` for detailed execution logs
- **State**: Check `artifacts/continuous_training_state.json` for training history
- **Dashboard**: Run `streamlit run dashboard/dashboard.py` for visualizations

## Tips

1. **Start with single iteration** to test your setup
2. **Monitor disk space** - models and artifacts accumulate
3. **Check logs** if something goes wrong
4. **Adjust thresholds** based on your data characteristics

## Need Help?

- See `CONTINUOUS_TRAINING.md` for detailed guide
- See `README.md` for full documentation
- Check logs in `artifacts/logs/` for errors


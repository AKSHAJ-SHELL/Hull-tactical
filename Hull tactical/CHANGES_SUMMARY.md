# Changes Summary

## Code Updates

### 1. Pipeline Support for Custom Target Column

**Files Modified:**
- `pipeline.py`

**Changes:**
- Added `target_col` parameter to `run_pipeline()` method
- Added `--target_col` command-line argument (default: "target")
- Passes `target_col` to training scripts (LightGBM and LSTM)
- Passes `target_col` to backtest script

**Usage:**
```bash
python pipeline.py --target_col forward_returns
```

### 2. Continuous Training and Tuning System

**New Files Created:**
- `scripts/continuous_training.py` - Main continuous training orchestrator
- `scripts/run_continuous.sh` - Shell script wrapper
- `CONTINUOUS_TRAINING.md` - Comprehensive guide

**Features:**
- Automatic retraining at configurable intervals
- Data update detection
- Performance monitoring (Sharpe ratio tracking)
- Model improvement threshold
- State persistence (resumes after restart)
- Training history tracking
- Single iteration mode for testing

**Usage:**
```bash
# Basic continuous training
python scripts/continuous_training.py \
    --train_file "data/raw/train (2).csv" \
    --target_col forward_returns

# With custom settings
python scripts/continuous_training.py \
    --train_file "data/raw/train (2).csv" \
    --target_col forward_returns \
    --retrain_interval 12 \
    --min_improvement 0.005 \
    --max_iterations 50
```

### 3. Documentation Updates

**Files Modified:**
- `README.md` - Added continuous training section and custom target column examples

**New Documentation:**
- `CONTINUOUS_TRAINING.md` - Complete guide for continuous training system

## Quick Start Commands

### Standard Pipeline (with custom target)

```bash
python pipeline.py \
    --train_file "data/raw/train (2).csv" \
    --test_file "data/raw/test (2).csv" \
    --target_col forward_returns
```

### Continuous Training

```bash
# Single iteration (testing)
python scripts/continuous_training.py \
    --train_file "data/raw/train (2).csv" \
    --target_col forward_returns \
    --single_iteration

# Continuous mode (24-hour intervals)
python scripts/continuous_training.py \
    --train_file "data/raw/train (2).csv" \
    --target_col forward_returns
```

## Key Improvements

1. **Flexibility**: Support for any target column name
2. **Automation**: Continuous training system for hands-off operation
3. **Intelligence**: Only accepts models that improve performance
4. **Persistence**: State management for resumable training
5. **Monitoring**: Comprehensive logging and history tracking

## Next Steps

1. Run a test iteration:
   ```bash
   python scripts/continuous_training.py \
       --train_file "data/raw/train (2).csv" \
       --target_col forward_returns \
       --single_iteration
   ```

2. If successful, start continuous training:
   ```bash
   python scripts/continuous_training.py \
       --train_file "data/raw/train (2).csv" \
       --target_col forward_returns \
       --retrain_interval 24
   ```

3. Monitor progress:
   - Check logs: `artifacts/logs/continuous_training_*.log`
   - Check state: `artifacts/continuous_training_state.json`
   - View dashboard: `streamlit run dashboard/dashboard.py`


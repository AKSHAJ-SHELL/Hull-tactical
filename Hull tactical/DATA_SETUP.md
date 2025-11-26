e# Data Setup Guide

This guide explains how to set up your data files for the Hull Tactical Market Prediction pipeline.

## Quick Start

1. **Place your training data** in `data/raw/train.csv`
2. **Place your test data** in `data/raw/test.csv`
3. **Run the pipeline**: `python pipeline.py`

## Directory Structure

```
data/
├── raw/              # ← Put your CSV files here
│   ├── train.csv     # Training data (required)
│   └── test.csv      # Test data (required)
├── processed/        # Processed features (auto-generated)
└── external/         # External data sources (optional)
```

## File Requirements

### Training Data (`train.csv`)

**Required columns:**
- `target` - The target variable to predict
- Feature columns - Your input features

**Optional columns:**
- Date/time column (any name with "date" or "time" in it)
- `sample_id` - Unique identifier (will use index if not present)

**Example:**
```csv
date,feature1,feature2,feature3,target
2020-01-01,1.5,2.3,0.8,0.05
2020-01-02,1.6,2.4,0.9,0.06
...
```

### Test Data (`test.csv`)

**Required columns:**
- Feature columns (same as training, without target)

**Optional columns:**
- `sample_id` - Unique identifier for submission
- Date/time column

**Example:**
```csv
sample_id,feature1,feature2,feature3
0,1.7,2.5,1.0
1,1.8,2.6,1.1
...
```

## Alternative File Names

The pipeline will automatically detect these file names:
- Training: `train.csv`, `training_data.csv`, `train_data.csv`
- Test: `test.csv`, `test_data.csv`

## Custom File Paths

You can specify custom file paths using command-line arguments:

```bash
# Feature extraction with custom paths
python scripts/extract_features.py \
    --train_file /path/to/your/train.csv \
    --test_file /path/to/your/test.csv

# Full pipeline with custom paths
python pipeline.py \
    --train_file /path/to/your/train.csv \
    --test_file /path/to/your/test.csv
```

## Data Validation

The pipeline automatically validates:
- ✅ File existence
- ✅ Required columns
- ✅ Data types
- ✅ Missing values (warns if >50% missing)
- ✅ Duplicate sample IDs (for test data)

## Common Issues

### Issue: "Training data not found"
**Solution**: Make sure `train.csv` is in `data/raw/` or specify path with `--train_file`

### Issue: "Target column not found"
**Solution**: Make sure your training CSV has a column named `target`

### Issue: "No date column found"
**Solution**: This is just a warning. The pipeline will work without dates, assuming sequential order.

## Next Steps

After placing your data files:

1. **Extract features**:
   ```bash
   python scripts/extract_features.py
   ```

2. **Train models**:
   ```bash
   python scripts/train_lightgbm.py
   python scripts/train_lstm.py
   ```

3. **Run full pipeline**:
   ```bash
   python pipeline.py
   ```

## Need Help?

Check the main [README.md](../README.md) for more details on the pipeline workflow.


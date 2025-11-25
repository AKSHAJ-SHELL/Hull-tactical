# Raw Data Directory

Place your competition data CSV files here.

## Required Files

### Training Data
- **File name**: `train.csv` (or `training_data.csv`, `train_data.csv`)
- **Expected columns**: 
  - Date/time column (optional, will be auto-detected)
  - Feature columns
  - `target` column (for training)

### Test Data
- **File name**: `test.csv` (or `test_data.csv`)
- **Expected columns**:
  - Date/time column (optional)
  - Feature columns (same as training, without target)
  - `sample_id` column (optional, will use index if not present)

## Example Structure

```
data/raw/
├── train.csv          # Training data with target column
├── test.csv           # Test data for predictions
└── README.md          # This file
```

## Notes

- The pipeline will automatically detect and load files with common names
- You can also specify custom file paths using command-line arguments
- Make sure your CSV files have proper headers
- Missing values will be handled automatically during feature extraction

## Usage

Once you place your CSV files here, run:

```bash
python scripts/extract_features.py --train_file data/raw/train.csv --test_file data/raw/test.csv
```

Or simply:

```bash
python scripts/extract_features.py
```

The pipeline will automatically look for `train.csv` and `test.csv` in this directory.


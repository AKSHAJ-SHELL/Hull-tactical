"""
Feature extraction script for Hull Tactical Market Prediction.
Extracts technical indicators, momentum, volatility, and Hull-specific features.
Caches processed features for efficiency.
"""

import os
import sys
import argparse
import logging
from pathlib import Path
from typing import Optional
import pandas as pd
import numpy as np

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from utils.data_loader import DataLoader
from utils.feature_utils import (
    calculate_rsi, calculate_macd, calculate_bollinger_bands,
    calculate_atr, calculate_adx, calculate_hull_moving_average,
    calculate_momentum_features, calculate_volatility_features,
    calculate_lag_features, calculate_rolling_statistics, add_time_features
)
from utils.versioning import get_versioner

# Create logs directory before configuring logging
Path("artifacts/logs").mkdir(parents=True, exist_ok=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def extract_features(
    df: pd.DataFrame,
    price_col: str = "close",
    high_col: str = "high",
    low_col: str = "low",
    volume_col: Optional[str] = None,
    date_col: Optional[str] = None
) -> pd.DataFrame:
    """
    Extract comprehensive features from raw data.
    
    Args:
        df: Raw DataFrame
        price_col: Name of price/close column
        high_col: Name of high column
        low_col: Name of low column
        volume_col: Name of volume column (optional)
        date_col: Name of date column (optional)
        
    Returns:
        DataFrame with extracted features
    """
    logger.info("Starting feature extraction...")
    features_df = df.copy()
    
    # Check if price column exists - if not, skip price-based features
    has_price_col = price_col in df.columns
    
    if has_price_col:
        prices = df[price_col]
        
        # Technical Indicators
        logger.info("Calculating technical indicators...")
        
        # RSI
        features_df["rsi_14"] = calculate_rsi(prices, period=14)
        features_df["rsi_7"] = calculate_rsi(prices, period=7)
        features_df["rsi_21"] = calculate_rsi(prices, period=21)
        
        # MACD
        if high_col in df.columns and low_col in df.columns:
            macd_features = calculate_macd(prices)
            features_df = pd.concat([features_df, macd_features], axis=1)
        
        # Bollinger Bands
        bb_features = calculate_bollinger_bands(prices, period=20, num_std=2.0)
        features_df = pd.concat([features_df, bb_features], axis=1)
        
        # ATR and ADX (if high/low available)
        if high_col in df.columns and low_col in df.columns:
            features_df["atr_14"] = calculate_atr(df[high_col], df[low_col], prices, period=14)
            features_df["adx_14"] = calculate_adx(df[high_col], df[low_col], prices, period=14)
        
        # Hull Moving Average
        features_df["hma_14"] = calculate_hull_moving_average(prices, period=14)
        features_df["hma_21"] = calculate_hull_moving_average(prices, period=21)
        features_df["hma_50"] = calculate_hull_moving_average(prices, period=50)
        
        # Price relative to HMA
        features_df["price_hma_14_ratio"] = prices / features_df["hma_14"]
        features_df["price_hma_21_ratio"] = prices / features_df["hma_21"]
        
        # Momentum Features
        logger.info("Calculating momentum features...")
        momentum_features = calculate_momentum_features(prices, periods=[1, 5, 10, 20, 60])
        features_df = pd.concat([features_df, momentum_features], axis=1)
        
        # Volatility Features
        logger.info("Calculating volatility features...")
        vol_features = calculate_volatility_features(prices, periods=[5, 10, 20, 60])
        features_df = pd.concat([features_df, vol_features], axis=1)
        
        # Lag Features
        logger.info("Calculating lag features...")
        lag_features = calculate_lag_features(prices, lags=[1, 5, 10, 20])
        features_df = pd.concat([features_df, lag_features], axis=1)
        
        # Rolling Statistics
        logger.info("Calculating rolling statistics...")
        rolling_features = calculate_rolling_statistics(prices, window=20, stats=["mean", "std", "min", "max"])
        features_df = pd.concat([features_df, rolling_features], axis=1)
        
        rolling_features_60 = calculate_rolling_statistics(prices, window=60, stats=["mean", "std"])
        features_df = pd.concat([features_df, rolling_features_60], axis=1)
    else:
        logger.warning(f"Price column '{price_col}' not found. Skipping price-based technical indicators.")
        logger.info("Using existing features as-is and adding derived features from available columns.")
    
    # Volume features (if available)
    if volume_col and volume_col in df.columns:
        logger.info("Calculating volume features...")
        volume = df[volume_col]
        features_df["volume_sma_20"] = volume.rolling(window=20).mean()
        features_df["volume_ratio"] = volume / features_df["volume_sma_20"]
        if has_price_col:
            features_df["price_volume"] = prices * volume
        
        vol_lag_features = calculate_lag_features(volume, lags=[1, 5, 10])
        features_df = pd.concat([features_df, vol_lag_features], axis=1)
    
    # Time Features
    if date_col:
        logger.info("Calculating time features...")
        time_features = add_time_features(features_df, date_col=date_col)
        features_df = pd.concat([features_df, time_features], axis=1)
    else:
        # Try to find date column automatically
        time_features = add_time_features(features_df)
        if not time_features.empty:
            features_df = pd.concat([features_df, time_features], axis=1)
    
    # Additional derived features
    logger.info("Calculating derived features...")
    
    if has_price_col:
        # Price change
        features_df["price_change"] = prices.pct_change()
        features_df["price_change_abs"] = prices.diff().abs()
        
        # Moving averages
        features_df["sma_20"] = prices.rolling(window=20).mean()
        features_df["sma_50"] = prices.rolling(window=50).mean()
        features_df["ema_12"] = prices.ewm(span=12, adjust=False).mean()
        features_df["ema_26"] = prices.ewm(span=26, adjust=False).mean()
        
        # Price ratios
        features_df["price_sma20_ratio"] = prices / features_df["sma_20"]
        features_df["price_sma50_ratio"] = prices / features_df["sma_50"]
        features_df["sma20_sma50_ratio"] = features_df["sma_20"] / features_df["sma_50"]
    else:
        # For datasets without price columns, add derived features from numeric columns
        numeric_cols = features_df.select_dtypes(include=[np.number]).columns.tolist()
        # Exclude non-feature columns
        exclude_cols = ['date_id', 'sample_id', 'is_scored', 'forward_returns', 'risk_free_rate', 'market_forward_excess_returns']
        numeric_cols = [col for col in numeric_cols if col not in exclude_cols]
        
        if len(numeric_cols) > 0:
            # Use first numeric column as reference for some derived features
            ref_col = numeric_cols[0]
            logger.info(f"Using '{ref_col}' as reference for derived features")
            
            # Add rolling statistics for reference column
            rolling_ref = calculate_rolling_statistics(features_df[ref_col], window=20, stats=["mean", "std"])
            features_df = pd.concat([features_df, rolling_ref], axis=1)
    
    # Remove infinite and very large values
    features_df = features_df.replace([np.inf, -np.inf], np.nan)
    
    # Fill NaN values with forward fill then backward fill
    features_df = features_df.fillna(method='ffill').fillna(method='bfill')
    
    # Final fill with 0 for any remaining NaN
    features_df = features_df.fillna(0)
    
    logger.info(f"Feature extraction complete. Total features: {len(features_df.columns)}")
    return features_df


def main():
    """Main function for feature extraction."""
    parser = argparse.ArgumentParser(description="Extract features from raw data")
    parser.add_argument("--train_file", type=str, default=None, help="Path to training CSV")
    parser.add_argument("--test_file", type=str, default=None, help="Path to test CSV")
    parser.add_argument("--output_dir", type=str, default="data/processed", help="Output directory")
    parser.add_argument("--price_col", type=str, default="close", help="Price column name")
    parser.add_argument("--high_col", type=str, default="high", help="High column name")
    parser.add_argument("--low_col", type=str, default="low", help="Low column name")
    parser.add_argument("--volume_col", type=str, default=None, help="Volume column name")
    parser.add_argument("--date_col", type=str, default=None, help="Date column name")
    parser.add_argument("--cache", action="store_true", help="Use cached features if available")
    
    args = parser.parse_args()
    
    try:
        data_loader = DataLoader()
        versioner = get_versioner()
        
        output_dir = Path(args.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Process training data (always try to process, will use defaults if train_file not specified)
        train_cache_file = output_dir / "train_features.csv"
        if args.cache and train_cache_file.exists():
            logger.info(f"Loading cached training features from {train_cache_file}")
            train_features = data_loader.load_processed_features("train_features.csv", args.output_dir)
        else:
            logger.info("Loading training data...")
            train_df = data_loader.load_train_data(args.train_file)
            
            logger.info("Extracting features from training data...")
            train_features = extract_features(
                train_df,
                price_col=args.price_col,
                high_col=args.high_col,
                low_col=args.low_col,
                volume_col=args.volume_col,
                date_col=args.date_col
            )
            
            # Save processed features
            data_loader.save_processed_features(train_features, "train_features.csv", args.output_dir)
            logger.info(f"Saved training features to {train_cache_file}")
            
            # Register artifact
            version = versioner.generate_timestamp_version()
            versioner.register_artifact(
                "feature",
                str(train_cache_file),
                version,
                {"type": "train", "n_samples": len(train_features), "n_features": len(train_features.columns)}
            )
        
        # Process test data
        if args.test_file:
            test_cache_file = output_dir / "test_features.csv"
            
            if args.cache and test_cache_file.exists():
                logger.info(f"Loading cached test features from {test_cache_file}")
                test_features = data_loader.load_processed_features("test_features.csv", args.output_dir)
            else:
                logger.info("Loading test data...")
                test_df = data_loader.load_test_data(args.test_file)
                
                logger.info("Extracting features from test data...")
                test_features = extract_features(
                    test_df,
                    price_col=args.price_col,
                    high_col=args.high_col,
                    low_col=args.low_col,
                    volume_col=args.volume_col,
                    date_col=args.date_col
                )
                
                # Save processed features
                data_loader.save_processed_features(test_features, "test_features.csv", args.output_dir)
                logger.info(f"Saved test features to {test_cache_file}")
                
                # Register artifact
                version = versioner.generate_timestamp_version()
                versioner.register_artifact(
                    "feature",
                    str(test_cache_file),
                    version,
                    {"type": "test", "n_samples": len(test_features), "n_features": len(test_features.columns)}
                )
        
        logger.info("Feature extraction pipeline completed successfully!")
        
    except Exception as e:
        logger.error(f"Feature extraction failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()


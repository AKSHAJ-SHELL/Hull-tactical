"""
Dataset loading utilities for Hull Tactical Market Prediction.
Handles loading raw data, validation, and preprocessing.
"""

import os
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Optional, Tuple, Dict
import logging

logger = logging.getLogger(__name__)


class DataLoader:
    """
    Utility class for loading and validating competition datasets.
    """
    
    def __init__(self, data_dir: str = "data"):
        """
        Initialize data loader.
        
        Args:
            data_dir: Base directory for data files
        """
        self.data_dir = Path(data_dir)
        self.raw_dir = self.data_dir / "raw"
        self.processed_dir = self.data_dir / "processed"
    
    def load_train_data(self, file_path: Optional[str] = None) -> pd.DataFrame:
        """
        Load training data from CSV.
        
        Args:
            file_path: Optional path to training CSV. If None, looks in data/raw/
            
        Returns:
            DataFrame with training data
            
        Raises:
            FileNotFoundError: If training file not found
            ValueError: If data validation fails
        """
        if file_path is None:
            # Try common filenames
            possible_names = ["train.csv", "training_data.csv", "train_data.csv"]
            for name in possible_names:
                path = self.raw_dir / name
                if path.exists():
                    file_path = str(path)
                    break
            
            if file_path is None:
                raise FileNotFoundError(
                    f"Training data not found. Expected one of: {possible_names} in {self.raw_dir}"
                )
        
        logger.info(f"Loading training data from {file_path}")
        df = pd.read_csv(file_path)
        
        # Validate data
        self._validate_data(df, is_train=True)
        
        logger.info(f"Loaded {len(df)} training samples with {len(df.columns)} columns")
        return df
    
    def load_test_data(self, file_path: Optional[str] = None) -> pd.DataFrame:
        """
        Load test data from CSV.
        
        Args:
            file_path: Optional path to test CSV. If None, looks in data/raw/
            
        Returns:
            DataFrame with test data
            
        Raises:
            FileNotFoundError: If test file not found
            ValueError: If data validation fails
        """
        if file_path is None:
            # Try common filenames
            possible_names = ["test.csv", "test_data.csv"]
            for name in possible_names:
                path = self.raw_dir / name
                if path.exists():
                    file_path = str(path)
                    break
            
            if file_path is None:
                raise FileNotFoundError(
                    f"Test data not found. Expected one of: {possible_names} in {self.raw_dir}"
                )
        
        logger.info(f"Loading test data from {file_path}")
        df = pd.read_csv(file_path)
        
        # Validate data
        self._validate_data(df, is_train=False)
        
        logger.info(f"Loaded {len(df)} test samples with {len(df.columns)} columns")
        return df
    
    def _validate_data(self, df: pd.DataFrame, is_train: bool = True):
        """
        Validate dataset structure and data quality.
        
        Args:
            df: DataFrame to validate
            is_train: Whether this is training data (has target column)
            
        Raises:
            ValueError: If validation fails
        """
        if df.empty:
            raise ValueError("Dataset is empty")
        
        # Check for required columns
        if is_train:
            # Training data should have target column
            if "target" not in df.columns:
                logger.warning("Training data missing 'target' column. Assuming regression task.")
        
        # Check for date/time column
        date_cols = [col for col in df.columns if "date" in col.lower() or "time" in col.lower()]
        if not date_cols:
            logger.warning("No date/time column found. Assuming sequential order.")
        
        # Check for missing values
        missing_pct = df.isnull().sum() / len(df) * 100
        high_missing = missing_pct[missing_pct > 50]
        if len(high_missing) > 0:
            logger.warning(f"Columns with >50% missing values: {high_missing.to_dict()}")
        
        # Check data types
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) < 2:
            logger.warning("Very few numeric columns found. Check data types.")
    
    def load_processed_features(
        self,
        feature_file: str,
        cache_dir: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Load processed features from cache.
        
        Args:
            feature_file: Name of feature file
            cache_dir: Directory for cached features. Defaults to data/processed/
            
        Returns:
            DataFrame with processed features
        """
        if cache_dir is None:
            cache_dir = self.processed_dir
        else:
            cache_dir = Path(cache_dir)
        
        file_path = cache_dir / feature_file
        if not file_path.exists():
            raise FileNotFoundError(f"Processed features not found: {file_path}")
        
        logger.info(f"Loading processed features from {file_path}")
        df = pd.read_csv(file_path)
        logger.info(f"Loaded {len(df)} samples with {len(df.columns)} features")
        return df
    
    def save_processed_features(
        self,
        df: pd.DataFrame,
        feature_file: str,
        cache_dir: Optional[str] = None
    ):
        """
        Save processed features to cache.
        
        Args:
            df: DataFrame with processed features
            feature_file: Name of feature file
            cache_dir: Directory for cached features. Defaults to data/processed/
        """
        if cache_dir is None:
            cache_dir = self.processed_dir
        else:
            cache_dir = Path(cache_dir)
        
        cache_dir.mkdir(parents=True, exist_ok=True)
        file_path = cache_dir / feature_file
        
        df.to_csv(file_path, index=False)
        logger.info(f"Saved processed features to {file_path}")
    
    def get_data_info(self, df: pd.DataFrame) -> Dict:
        """
        Get summary information about dataset.
        
        Args:
            df: DataFrame to analyze
            
        Returns:
            Dictionary with data statistics
        """
        info = {
            "n_samples": len(df),
            "n_features": len(df.columns),
            "numeric_features": len(df.select_dtypes(include=[np.number]).columns),
            "missing_values": df.isnull().sum().sum(),
            "missing_pct": (df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100,
            "memory_usage_mb": df.memory_usage(deep=True).sum() / 1024**2
        }
        return info


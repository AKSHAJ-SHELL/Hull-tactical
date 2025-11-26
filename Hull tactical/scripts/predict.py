"""
Ensemble prediction script.
Combines LightGBM and LSTM predictions with risk-aware scaling.
"""

import os
import sys
import argparse
import logging
from pathlib import Path
from typing import Optional, Tuple
import numpy as np
import pandas as pd
import torch

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from utils.data_loader import DataLoader
from utils.model_utils import (
    load_lightgbm_model, load_pytorch_model, load_lightgbm_metadata,
    load_pytorch_metadata, load_ensemble_config, save_ensemble_config
)
from utils.versioning import get_versioner
from scripts.train_lstm import LSTMModel

# Create logs directory before configuring logging
Path("artifacts/logs").mkdir(parents=True, exist_ok=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class EnsemblePredictor:
    """Ensemble predictor combining LightGBM and LSTM."""
    
    def __init__(
        self,
        lightgbm_model: Optional[object] = None,
        lstm_model: Optional[object] = None,
        lightgbm_weight: float = 0.6,
        lstm_weight: float = 0.4,
        sequence_length: int = 60,
        device: str = "cpu",
        volatility_scaling: bool = True,
        max_leverage: float = 1.0
    ):
        """
        Initialize ensemble predictor.
        
        Args:
            lightgbm_model: LightGBM model
            lstm_model: LSTM model
            lightgbm_weight: Weight for LightGBM predictions
            lstm_weight: Weight for LSTM predictions
            sequence_length: LSTM sequence length
            device: Device for LSTM
            volatility_scaling: Whether to apply volatility scaling
            max_leverage: Maximum leverage for risk management
        """
        self.lightgbm_model = lightgbm_model
        self.lstm_model = lstm_model
        self.lightgbm_weight = lightgbm_weight
        self.lstm_weight = lstm_weight
        self.sequence_length = sequence_length
        self.device = device
        self.volatility_scaling = volatility_scaling
        self.max_leverage = max_leverage
        
        # Normalize weights
        total_weight = lightgbm_weight + lstm_weight
        if total_weight > 0:
            self.lightgbm_weight /= total_weight
            self.lstm_weight /= total_weight
    
    def predict_lightgbm(self, X: pd.DataFrame) -> pd.Series:
        """
        Generate LightGBM predictions.
        
        Args:
            X: Feature matrix
            
        Returns:
            Series of predictions
        """
        if self.lightgbm_model is None:
            raise ValueError("LightGBM model not loaded")
        
        predictions = self.lightgbm_model.predict(X.values)
        return pd.Series(predictions, index=X.index)
    
    def predict_lstm(self, X: pd.DataFrame) -> pd.Series:
        """
        Generate LSTM predictions.
        
        Args:
            X: Feature matrix
            
        Returns:
            Series of predictions
        """
        if self.lstm_model is None:
            raise ValueError("LSTM model not loaded")
        
        X_np = X.values.astype(np.float32)
        predictions = []
        
        self.lstm_model.eval()
        with torch.no_grad():
            for i in range(self.sequence_length - 1, len(X_np)):
                seq = X_np[i - self.sequence_length + 1:i + 1]
                seq_tensor = torch.FloatTensor(seq).unsqueeze(0).to(self.device)
                pred = self.lstm_model(seq_tensor).cpu().item()
                predictions.append(pred)
        
        # Pad with NaN for initial sequence_length - 1 samples
        predictions = [np.nan] * (self.sequence_length - 1) + predictions
        return pd.Series(predictions, index=X.index)
    
    def predict_ensemble(
        self,
        X: pd.DataFrame,
        returns: Optional[pd.Series] = None
    ) -> pd.Series:
        """
        Generate ensemble predictions.
        
        Args:
            X: Feature matrix
            returns: Optional returns series for volatility scaling
            
        Returns:
            Series of ensemble predictions
        """
        predictions = []
        weights = []
        
        # LightGBM predictions
        if self.lightgbm_model:
            lgb_pred = self.predict_lightgbm(X)
            predictions.append(lgb_pred)
            weights.append(self.lightgbm_weight)
        
        # LSTM predictions
        if self.lstm_model:
            lstm_pred = self.predict_lstm(X)
            predictions.append(lstm_pred)
            weights.append(self.lstm_weight)
        
        if len(predictions) == 0:
            raise ValueError("No models available for prediction")
        
        # Weighted ensemble
        if len(predictions) == 2:
            ensemble_pred = weights[0] * predictions[0] + weights[1] * predictions[1]
        else:
            ensemble_pred = predictions[0]
        
        # Volatility scaling (risk-aware)
        if self.volatility_scaling and returns is not None:
            volatility = returns.rolling(window=20).std().fillna(returns.std())
            vol_target = 0.15  # Target 15% annualized volatility
            vol_scaling = vol_target / (volatility * np.sqrt(252) + 1e-8)
            vol_scaling = vol_scaling.clip(0, 2.0)
            
            ensemble_pred = ensemble_pred * vol_scaling
        
        # Apply leverage limit
        ensemble_pred = ensemble_pred.clip(-self.max_leverage, self.max_leverage)
        
        return ensemble_pred


def load_models(
    lightgbm_path: Optional[str] = None,
    lstm_path: Optional[str] = None,
    ensemble_config_path: Optional[str] = None,
    device: str = "cpu"
) -> Tuple[Optional[object], Optional[object], dict]:
    """
    Load models and ensemble configuration.
    
    Args:
        lightgbm_path: Path to LightGBM model
        lstm_path: Path to LSTM model
        ensemble_config_path: Path to ensemble config
        device: Device for LSTM
        
    Returns:
        Tuple of (lightgbm_model, lstm_model, config)
    """
    lightgbm_model = None
    lstm_model = None
    config = {}
    
    # Load ensemble config if available
    if ensemble_config_path and os.path.exists(ensemble_config_path):
        config = load_ensemble_config(ensemble_config_path)
        logger.info(f"Loaded ensemble config: {config}")
    
    # Load LightGBM model
    if lightgbm_path and os.path.exists(lightgbm_path):
        logger.info(f"Loading LightGBM model from {lightgbm_path}")
        lightgbm_model = load_lightgbm_model(lightgbm_path)
        metadata = load_lightgbm_metadata(lightgbm_path)
        if metadata:
            logger.info(f"LightGBM version: {metadata.get('version', 'unknown')}")
    
    # Load LSTM model
    if lstm_path and os.path.exists(lstm_path):
        logger.info(f"Loading LSTM model from {lstm_path}")
        metadata = load_pytorch_metadata(lstm_path)
        if metadata:
            lstm_model = load_pytorch_model(
                LSTMModel,
                lstm_path,
                device=device,
                input_size=metadata['input_size'],
                hidden_size=metadata['hidden_size'],
                num_layers=metadata['num_layers'],
                dropout=0.2
            )
            logger.info(f"LSTM version: {metadata.get('version', 'unknown')}")
    
    return lightgbm_model, lstm_model, config


def main():
    """Main function for ensemble prediction."""
    parser = argparse.ArgumentParser(description="Generate ensemble predictions")
    parser.add_argument("--test_features_file", type=str, default="data/processed/test_features.csv",
                       help="Path to test features CSV")
    parser.add_argument("--lightgbm_model", type=str, default=None, help="Path to LightGBM model")
    parser.add_argument("--lstm_model", type=str, default=None, help="Path to LSTM model")
    parser.add_argument("--ensemble_config", type=str, default=None, help="Path to ensemble config")
    parser.add_argument("--output_file", type=str, default="artifacts/submissions/submission.csv",
                       help="Output submission file")
    parser.add_argument("--lightgbm_weight", type=float, default=0.6, help="LightGBM weight")
    parser.add_argument("--lstm_weight", type=float, default=0.4, help="LSTM weight")
    parser.add_argument("--sequence_length", type=int, default=60, help="LSTM sequence length")
    parser.add_argument("--device", type=str, default="cpu", help="Device for LSTM")
    parser.add_argument("--volatility_scaling", action="store_true", help="Apply volatility scaling")
    parser.add_argument("--max_leverage", type=float, default=1.0, help="Maximum leverage")
    
    args = parser.parse_args()
    
    try:
        # Load data
        logger.info(f"Loading test features from {args.test_features_file}")
        data_loader = DataLoader()
        test_df = data_loader.load_processed_features(
            os.path.basename(args.test_features_file),
            os.path.dirname(args.test_features_file)
        )
        
        logger.info(f"Loaded {len(test_df)} test samples with {len(test_df.columns)} features")
        
        # Auto-select best models if not provided
        lightgbm_path = args.lightgbm_model
        lstm_path = args.lstm_model
        
        if not lightgbm_path or not lstm_path:
            logger.info("Auto-selecting best models based on backtest performance...")
            versioner = get_versioner()
            best_models = versioner.get_best_models(metric_key="sharpe_ratio")
            
            if not lightgbm_path:
                lightgbm_path = best_models.get("lightgbm")
                if lightgbm_path:
                    logger.info(f"Selected best LightGBM model: {lightgbm_path}")
            
            if not lstm_path:
                lstm_path = best_models.get("lstm")
                if lstm_path:
                    logger.info(f"Selected best LSTM model: {lstm_path}")
        
        # Load models
        lightgbm_model, lstm_model, config = load_models(
            lightgbm_path,
            lstm_path,
            args.ensemble_config,
            args.device
        )
        
        if not lightgbm_model and not lstm_model:
            raise ValueError("No models provided for prediction")
        
        # Get weights from config or args
        lgb_weight = config.get('lightgbm_weight', args.lightgbm_weight)
        lstm_weight = config.get('lstm_weight', args.lstm_weight)
        
        # Create predictor
        predictor = EnsemblePredictor(
            lightgbm_model=lightgbm_model,
            lstm_model=lstm_model,
            lightgbm_weight=lgb_weight,
            lstm_weight=lstm_weight,
            sequence_length=args.sequence_length,
            device=args.device,
            volatility_scaling=args.volatility_scaling,
            max_leverage=args.max_leverage
        )
        
        # Generate predictions
        logger.info("Generating ensemble predictions...")
        
        # Exclude non-feature columns (sample_id, is_scored, date columns, etc.)
        non_feature_cols = ['sample_id', 'is_scored', 'date_id']
        # Also exclude any date/time columns
        date_cols = [col for col in test_df.columns if 'date' in col.lower() or 'time' in col.lower()]
        non_feature_cols.extend(date_cols)
        
        # Get feature columns (exclude non-feature columns)
        feature_cols = [col for col in test_df.columns if col not in non_feature_cols]
        X_test = test_df[feature_cols]
        
        logger.info(f"Using {len(feature_cols)} features for prediction (excluded {len(non_feature_cols)} non-feature columns)")
        
        predictions = predictor.predict_ensemble(X_test)
        
        # Handle NaN values (from LSTM padding)
        predictions = predictions.fillna(method='ffill').fillna(method='bfill').fillna(0)
        
        # Create submission DataFrame
        # Assuming test data has an index or sample_id column
        if 'sample_id' in test_df.columns:
            submission_df = pd.DataFrame({
                'sample_id': test_df['sample_id'],
                'target': predictions.values
            })
        else:
            # Use index as sample_id
            submission_df = pd.DataFrame({
                'sample_id': test_df.index,
                'target': predictions.values
            })
        
        # Save submission
        output_path = Path(args.output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        submission_df.to_csv(output_path, index=False)
        
        logger.info(f"Predictions saved to {output_path}")
        logger.info(f"Submission shape: {submission_df.shape}")
        logger.info(f"Target statistics: min={predictions.min():.4f}, max={predictions.max():.4f}, mean={predictions.mean():.4f}")
        
        # Register artifact
        versioner = get_versioner()
        version = versioner.generate_timestamp_version()
        versioner.register_artifact(
            "submission",
            str(output_path),
            version,
            {
                "n_samples": len(submission_df),
                "target_stats": {
                    "min": float(predictions.min()),
                    "max": float(predictions.max()),
                    "mean": float(predictions.mean()),
                    "std": float(predictions.std())
                }
            }
        )
        
    except Exception as e:
        logger.error(f"Prediction failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()


"""
Backtesting script with walk-forward CV.
Calculates risk-adjusted metrics (Sharpe, volatility, drawdown) and generates visualizations.
"""

import os
import sys
import argparse
import logging
import json
from pathlib import Path
from typing import Dict, Optional, List, Tuple
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from utils.data_loader import DataLoader
from utils.model_utils import load_lightgbm_model, load_pytorch_model, load_lightgbm_metadata, load_pytorch_metadata
from utils.metrics_utils import (
    calculate_risk_metrics, calculate_sharpe_ratio, calculate_volatility,
    calculate_max_drawdown, calculate_rolling_sharpe
)
from utils.versioning import get_versioner
from scripts.train_lstm import LSTMModel, TimeSeriesDataset
import torch
from torch.utils.data import DataLoader as TorchDataLoader

# Create logs directory before configuring logging
Path("artifacts/logs").mkdir(parents=True, exist_ok=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class Backtester:
    """Backtesting engine with walk-forward CV and risk metrics."""
    
    def __init__(
        self,
        initial_capital: float = 100000.0,
        transaction_cost: float = 0.001,
        max_leverage: float = 1.0,
        risk_free_rate: float = 0.0,
        periods_per_year: int = 252
    ):
        """
        Initialize backtester.
        
        Args:
            initial_capital: Starting capital
            transaction_cost: Transaction cost as fraction (e.g., 0.001 = 0.1%)
            max_leverage: Maximum leverage allowed
            risk_free_rate: Annual risk-free rate
            periods_per_year: Number of periods per year
        """
        self.initial_capital = initial_capital
        self.transaction_cost = transaction_cost
        self.max_leverage = max_leverage
        self.risk_free_rate = risk_free_rate
        self.periods_per_year = periods_per_year
    
    def walk_forward_backtest(
        self,
        predictions: pd.Series,
        actual_returns: pd.Series,
        train_test_splits: List[Tuple[int, int, int, int]]
    ) -> Dict:
        """
        Perform walk-forward backtesting.
        
        Args:
            predictions: Series of predictions
            actual_returns: Series of actual returns
            train_test_splits: List of (train_start, train_end, test_start, test_end) tuples
            
        Returns:
            Dictionary with backtest results
        """
        logger.info(f"Running walk-forward backtest with {len(train_test_splits)} folds...")
        
        all_returns = []
        all_equity = []
        all_positions = []
        fold_results = []
        
        for fold_idx, (train_start, train_end, test_start, test_end) in enumerate(train_test_splits):
            logger.info(f"Processing fold {fold_idx + 1}/{len(train_test_splits)}")
            
            # Get test period predictions and returns
            test_predictions = predictions.iloc[test_start:test_end]
            test_returns = actual_returns.iloc[test_start:test_end]
            
            # Calculate positions (scaled by volatility for risk management)
            positions = self._calculate_positions(test_predictions, test_returns)
            
            # Calculate strategy returns
            strategy_returns = positions * test_returns - abs(positions.diff()) * self.transaction_cost
            
            # Calculate equity curve
            equity = (1 + strategy_returns).cumprod() * self.initial_capital
            
            # Store results
            all_returns.extend(strategy_returns.tolist())
            all_equity.extend(equity.tolist())
            all_positions.extend(positions.tolist())
            
            # Calculate fold metrics
            fold_metrics = calculate_risk_metrics(
                strategy_returns,
                equity,
                self.risk_free_rate,
                self.periods_per_year
            )
            fold_metrics['fold'] = fold_idx + 1
            fold_metrics['n_samples'] = len(strategy_returns)
            fold_results.append(fold_metrics)
        
        # Calculate overall metrics
        all_returns = pd.Series(all_returns)
        all_equity = pd.Series(all_equity)
        
        overall_metrics = calculate_risk_metrics(
            all_returns,
            all_equity,
            self.risk_free_rate,
            self.periods_per_year
        )
        
        results = {
            'overall_metrics': overall_metrics,
            'fold_metrics': fold_results,
            'returns': all_returns,
            'equity': all_equity,
            'positions': pd.Series(all_positions)
        }
        
        return results
    
    def _calculate_positions(
        self,
        predictions: pd.Series,
        returns: pd.Series
    ) -> pd.Series:
        """
        Calculate position sizes based on predictions and risk management.
        
        Args:
            predictions: Model predictions
            returns: Actual returns (for volatility calculation)
            
        Returns:
            Position sizes (between -max_leverage and +max_leverage)
        """
        # Simple strategy: scale predictions by volatility
        volatility = returns.rolling(window=20).std().fillna(returns.std())
        
        # Normalize predictions to [-1, 1] range
        pred_normalized = predictions / (predictions.abs().max() + 1e-8)
        
        # Scale by inverse volatility (volatility targeting)
        vol_target = 0.15  # Target 15% annualized volatility
        vol_scaling = vol_target / (volatility * np.sqrt(self.periods_per_year) + 1e-8)
        vol_scaling = vol_scaling.clip(0, 2.0)  # Cap scaling
        
        # Calculate positions
        positions = pred_normalized * vol_scaling * self.max_leverage
        positions = positions.clip(-self.max_leverage, self.max_leverage)
        
        return positions
    
    def generate_visualizations(
        self,
        results: Dict,
        output_dir: str
    ):
        """
        Generate backtest visualizations.
        
        Args:
            results: Backtest results dictionary
            output_dir: Output directory for plots
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        returns = results['returns']
        equity = results['equity']
        positions = results['positions']
        
        # Set style
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (12, 8)
        
        # 1. Equity Curve
        plt.figure(figsize=(14, 6))
        plt.plot(equity.index, equity.values, linewidth=2, label='Strategy Equity')
        plt.axhline(y=self.initial_capital, color='r', linestyle='--', label='Initial Capital')
        plt.xlabel('Time')
        plt.ylabel('Equity ($)')
        plt.title('Equity Curve')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(output_path / 'equity_curve.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # 2. Drawdown Chart
        running_max = equity.expanding().max()
        drawdown = (running_max - equity) / running_max * 100
        
        plt.figure(figsize=(14, 6))
        plt.fill_between(drawdown.index, drawdown.values, 0, alpha=0.3, color='red')
        plt.plot(drawdown.index, drawdown.values, linewidth=2, color='red')
        plt.xlabel('Time')
        plt.ylabel('Drawdown (%)')
        plt.title('Drawdown Chart')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(output_path / 'drawdown_chart.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # 3. Rolling Sharpe Ratio
        rolling_sharpe = calculate_rolling_sharpe(returns, window=252, periods_per_year=self.periods_per_year)
        
        plt.figure(figsize=(14, 6))
        plt.plot(rolling_sharpe.index, rolling_sharpe.values, linewidth=2)
        plt.axhline(y=0, color='r', linestyle='--')
        plt.axhline(y=1, color='g', linestyle='--', label='Sharpe = 1')
        plt.xlabel('Time')
        plt.ylabel('Rolling Sharpe Ratio (252-day window)')
        plt.title('Rolling Sharpe Ratio')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(output_path / 'rolling_sharpe.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # 4. Returns Distribution
        plt.figure(figsize=(12, 6))
        plt.hist(returns.values, bins=50, alpha=0.7, edgecolor='black')
        plt.axvline(x=returns.mean(), color='r', linestyle='--', linewidth=2, label=f'Mean: {returns.mean():.4f}')
        plt.xlabel('Returns')
        plt.ylabel('Frequency')
        plt.title('Returns Distribution')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(output_path / 'returns_distribution.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # 5. Positions Over Time
        plt.figure(figsize=(14, 6))
        plt.plot(positions.index, positions.values, linewidth=1, alpha=0.7)
        plt.axhline(y=0, color='r', linestyle='--')
        plt.xlabel('Time')
        plt.ylabel('Position Size')
        plt.title('Position Sizes Over Time')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(output_path / 'positions.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Visualizations saved to {output_path}")


def load_models(
    lightgbm_path: Optional[str] = None,
    lstm_path: Optional[str] = None,
    device: str = "cpu"
) -> Tuple[Optional[object], Optional[object]]:
    """
    Load trained models.
    
    Args:
        lightgbm_path: Path to LightGBM model
        lstm_path: Path to LSTM model
        device: Device for LSTM model
        
    Returns:
        Tuple of (lightgbm_model, lstm_model)
    """
    lightgbm_model = None
    lstm_model = None
    
    if lightgbm_path and os.path.exists(lightgbm_path):
        logger.info(f"Loading LightGBM model from {lightgbm_path}")
        lightgbm_model = load_lightgbm_model(lightgbm_path)
        metadata = load_lightgbm_metadata(lightgbm_path)
        if metadata:
            logger.info(f"LightGBM metadata: {metadata}")
    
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
            logger.info(f"LSTM metadata: {metadata}")
    
    return lightgbm_model, lstm_model


def generate_predictions(
    X: pd.DataFrame,
    lightgbm_model: Optional[object],
    lstm_model: Optional[object],
    sequence_length: int = 60,
    device: str = "cpu"
) -> pd.Series:
    """
    Generate predictions from models.
    
    Args:
        X: Feature matrix
        lightgbm_model: LightGBM model
        lstm_model: LSTM model
        sequence_length: LSTM sequence length
        device: Device for LSTM
        
    Returns:
        Series of predictions
    """
    predictions = []
    
    # LightGBM predictions
    if lightgbm_model:
        lgb_pred = lightgbm_model.predict(X.values)
        predictions.append(pd.Series(lgb_pred, index=X.index))
    
    # LSTM predictions
    if lstm_model:
        X_np = X.values.astype(np.float32)
        lstm_pred = []
        
        lstm_model.eval()
        with torch.no_grad():
            for i in range(sequence_length - 1, len(X_np)):
                seq = X_np[i - sequence_length + 1:i + 1]
                seq_tensor = torch.FloatTensor(seq).unsqueeze(0).to(device)
                pred = lstm_model(seq_tensor).cpu().item()
                lstm_pred.append(pred)
        
        # Pad with NaN for initial sequence_length - 1 samples
        lstm_pred = [np.nan] * (sequence_length - 1) + lstm_pred
        predictions.append(pd.Series(lstm_pred, index=X.index))
    
    # Ensemble (weighted average)
    if len(predictions) == 2:
        # Weighted ensemble: LightGBM 0.6, LSTM 0.4
        ensemble_pred = 0.6 * predictions[0] + 0.4 * predictions[1]
    elif len(predictions) == 1:
        ensemble_pred = predictions[0]
    else:
        raise ValueError("No models available for prediction")
    
    return ensemble_pred


def main():
    """Main function for backtesting."""
    parser = argparse.ArgumentParser(description="Run backtesting with walk-forward CV")
    parser.add_argument("--features_file", type=str, default="data/processed/train_features.csv",
                       help="Path to processed features CSV")
    parser.add_argument("--target_col", type=str, default="target", help="Target column name (default: target)")
    parser.add_argument("--lightgbm_model", type=str, default=None, help="Path to LightGBM model")
    parser.add_argument("--lstm_model", type=str, default=None, help="Path to LSTM model")
    parser.add_argument("--output_dir", type=str, default="artifacts/backtests", help="Output directory")
    parser.add_argument("--n_folds", type=int, default=5, help="Number of CV folds")
    parser.add_argument("--train_size", type=float, default=0.8, help="Initial training set proportion")
    parser.add_argument("--initial_capital", type=float, default=100000.0, help="Initial capital")
    parser.add_argument("--transaction_cost", type=float, default=0.001, help="Transaction cost")
    parser.add_argument("--device", type=str, default="cpu", help="Device for LSTM (cpu/cuda)")
    
    args = parser.parse_args()
    
    try:
        # Load data
        logger.info(f"Loading features from {args.features_file}")
        data_loader = DataLoader()
        df = data_loader.load_processed_features(
            os.path.basename(args.features_file),
            os.path.dirname(args.features_file)
        )
        
        if args.target_col not in df.columns:
            raise ValueError(f"Target column '{args.target_col}' not found")
        
        # Prepare data
        feature_cols = [col for col in df.columns if col != args.target_col]
        X = df[feature_cols]
        y = df[args.target_col]
        
        # Remove NaN
        valid_idx = ~y.isna()
        X = X[valid_idx]
        y = y[valid_idx]
        
        logger.info(f"Backtesting on {len(X)} samples")
        
        # Load models
        lightgbm_model, lstm_model = load_models(args.lightgbm_model, args.lstm_model, device=args.device)
        
        if not lightgbm_model and not lstm_model:
            raise ValueError("No models provided for backtesting")
        
        # Generate predictions
        logger.info("Generating predictions...")
        predictions = generate_predictions(X, lightgbm_model, lstm_model, device=args.device)
        
        # Calculate actual returns (assuming target is returns)
        actual_returns = y
        
        # Generate walk-forward splits
        n_samples = len(X)
        train_end = int(n_samples * args.train_size)
        test_size = (n_samples - train_end) // args.n_folds
        
        splits = []
        for i in range(args.n_folds):
            test_start = train_end + i * test_size
            test_end = train_end + (i + 1) * test_size
            if test_end > n_samples:
                test_end = n_samples
            if test_end > test_start:
                splits.append((0, train_end, test_start, test_end))
        
        # Run backtest
        backtester = Backtester(
            initial_capital=args.initial_capital,
            transaction_cost=args.transaction_cost
        )
        
        results = backtester.walk_forward_backtest(predictions, actual_returns, splits)
        
        # Generate visualizations
        versioner = get_versioner()
        version = versioner.generate_timestamp_version()
        output_dir = Path(args.output_dir) / f"backtest_{version}"
        backtester.generate_visualizations(results, str(output_dir))
        
        # Save results
        results_file = output_dir / "backtest_results.json"
        results_to_save = {
            'overall_metrics': results['overall_metrics'],
            'fold_metrics': results['fold_metrics'],
            'version': version
        }
        
        with open(results_file, 'w') as f:
            json.dump(results_to_save, f, indent=2)
        
        # Extract model versions from paths for tracking
        lightgbm_version = None
        lstm_version = None
        
        if args.lightgbm_model:
            # Try to extract version from model path or metadata
            try:
                lgb_metadata = load_lightgbm_metadata(args.lightgbm_model)
                if lgb_metadata:
                    lightgbm_version = lgb_metadata.get("version")
            except:
                pass
        
        if args.lstm_model:
            # Try to extract version from model path or metadata
            try:
                lstm_metadata = load_pytorch_metadata(args.lstm_model)
                if lstm_metadata:
                    lstm_version = lstm_metadata.get("version")
            except:
                pass
        
        # Register artifact with model versions in metadata
        backtest_metadata = results['overall_metrics'].copy()
        if lightgbm_version:
            backtest_metadata['lightgbm_version'] = lightgbm_version
        if lstm_version:
            backtest_metadata['lstm_version'] = lstm_version
        
        versioner.register_artifact(
            "backtest",
            str(results_file),
            version,
            backtest_metadata
        )
        
        logger.info(f"Backtest completed. Results saved to {output_dir}")
        logger.info(f"Overall Sharpe Ratio: {results['overall_metrics']['sharpe_ratio']:.4f}")
        logger.info(f"Overall Max Drawdown: {results['overall_metrics']['max_drawdown']:.4f}")
        
    except Exception as e:
        logger.error(f"Backtesting failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()


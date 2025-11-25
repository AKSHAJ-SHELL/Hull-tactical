"""
LightGBM training script with Optuna hyperparameter tuning.
Implements walk-forward CV, early stopping, and model versioning.
"""

import os
import sys
import argparse
import logging
import json
from pathlib import Path
from typing import Dict, Optional, Tuple
import numpy as np
import pandas as pd
import lightgbm as lgb
import optuna
from optuna.samplers import TPESampler

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from utils.data_loader import DataLoader
from utils.model_utils import save_lightgbm_model, load_lightgbm_model
from utils.metrics_utils import calculate_sharpe_ratio, calculate_risk_metrics
from utils.versioning import get_versioner

# Create logs directory before configuring logging
Path("artifacts/logs").mkdir(parents=True, exist_ok=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class LightGBMTrainer:
    """LightGBM trainer with hyperparameter tuning and walk-forward CV."""
    
    def __init__(
        self,
        n_trials: int = 50,
        cv_folds: int = 5,
        train_size: float = 0.8,
        random_state: int = 42
    ):
        """
        Initialize trainer.
        
        Args:
            n_trials: Number of Optuna trials
            cv_folds: Number of CV folds for walk-forward validation
            train_size: Proportion of data for training
            random_state: Random seed
        """
        self.n_trials = n_trials
        self.cv_folds = cv_folds
        self.train_size = train_size
        self.random_state = random_state
        self.best_params = None
        self.best_model = None
        self.best_score = -np.inf
    
    def walk_forward_split(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        train_size: float = 0.8
    ) -> list:
        """
        Generate walk-forward CV splits.
        
        Args:
            X: Feature matrix
            y: Target vector
            train_size: Proportion for training
            
        Returns:
            List of (train_idx, val_idx) tuples
        """
        n_samples = len(X)
        train_end = int(n_samples * train_size)
        
        splits = []
        # Expanding window approach
        for i in range(self.cv_folds):
            val_start = train_end + i * (n_samples - train_end) // self.cv_folds
            val_end = train_end + (i + 1) * (n_samples - train_end) // self.cv_folds
            
            if val_end > n_samples:
                val_end = n_samples
            
            train_idx = list(range(0, train_end))
            val_idx = list(range(val_start, val_end))
            
            if len(val_idx) > 0:
                splits.append((train_idx, val_idx))
        
        return splits
    
    def objective(
        self,
        trial: optuna.Trial,
        X: pd.DataFrame,
        y: pd.Series,
        splits: list
    ) -> float:
        """
        Optuna objective function for hyperparameter tuning.
        
        Args:
            trial: Optuna trial
            X: Feature matrix
            y: Target vector
            splits: CV splits
            
        Returns:
            Average CV Sharpe ratio
        """
        # Suggest hyperparameters
        params = {
            'objective': 'regression',
            'metric': 'rmse',
            'boosting_type': 'gbdt',
            'num_leaves': trial.suggest_int('num_leaves', 15, 300),
            'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.3, log=True),
            'feature_fraction': trial.suggest_float('feature_fraction', 0.4, 1.0),
            'bagging_fraction': trial.suggest_float('bagging_fraction', 0.4, 1.0),
            'bagging_freq': trial.suggest_int('bagging_freq', 1, 7),
            'min_child_samples': trial.suggest_int('min_child_samples', 5, 100),
            'max_depth': trial.suggest_int('max_depth', 3, 10),
            'reg_alpha': trial.suggest_float('reg_alpha', 1e-8, 10.0, log=True),
            'reg_lambda': trial.suggest_float('reg_lambda', 1e-8, 10.0, log=True),
            'random_state': self.random_state,
            'verbosity': -1
        }
        
        cv_scores = []
        
        for train_idx, val_idx in splits:
            X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
            y_train, y_val = y.iloc[train_idx], y.iloc[val_idx]
            
            # Create datasets
            train_data = lgb.Dataset(X_train, label=y_train)
            val_data = lgb.Dataset(X_val, label=y_val, reference=train_data)
            
            # Train model
            num_boost_round = trial.suggest_int('num_boost_round', 100, 2000)
            model = lgb.train(
                params,
                train_data,
                num_boost_round=num_boost_round,
                valid_sets=[val_data],
                callbacks=[lgb.early_stopping(stopping_rounds=50), lgb.log_evaluation(0)]
            )
            
            # Predict and calculate Sharpe
            y_pred = model.predict(X_val, num_iteration=model.best_iteration)
            
            # Calculate returns from predictions (assuming predictions are returns)
            returns = pd.Series(y_pred, index=val_idx)
            sharpe = calculate_sharpe_ratio(returns)
            
            cv_scores.append(sharpe)
        
        # Return average Sharpe ratio
        avg_sharpe = np.mean(cv_scores)
        return avg_sharpe
    
    def train(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        X_val: Optional[pd.DataFrame] = None,
        y_val: Optional[pd.Series] = None
    ) -> Dict:
        """
        Train LightGBM model with hyperparameter tuning.
        
        Args:
            X: Training features
            y: Training targets
            X_val: Optional validation features
            y_val: Optional validation targets
            
        Returns:
            Dictionary with training results
        """
        logger.info("Starting LightGBM training with hyperparameter tuning...")
        
        # Generate CV splits
        splits = self.walk_forward_split(X, y, self.train_size)
        logger.info(f"Generated {len(splits)} walk-forward CV splits")
        
        # Create Optuna study
        study = optuna.create_study(
            direction='maximize',
            sampler=TPESampler(seed=self.random_state)
        )
        
        # Optimize
        logger.info(f"Running {self.n_trials} Optuna trials...")
        study.optimize(
            lambda trial: self.objective(trial, X, y, splits),
            n_trials=self.n_trials,
            show_progress_bar=True
        )
        
        # Get best parameters
        self.best_params = study.best_params.copy()
        self.best_score = study.best_value
        
        logger.info(f"Best CV Sharpe: {self.best_score:.4f}")
        logger.info(f"Best parameters: {self.best_params}")
        
        # Train final model on full training set
        logger.info("Training final model on full training set...")
        
        # Prepare final training data
        if X_val is not None and y_val is not None:
            X_full = pd.concat([X, X_val], axis=0)
            y_full = pd.concat([y, y_val], axis=0)
            val_data = lgb.Dataset(X_val, label=y_val)
        else:
            X_full = X
            y_full = y
            val_data = None
        
        train_data = lgb.Dataset(X_full, label=y_full)
        
        # Train with best parameters
        final_params = self.best_params.copy()
        num_boost_round = final_params.pop('num_boost_round', 1000)
        
        callbacks = [lgb.log_evaluation(100)]
        if val_data is not None:
            callbacks.append(lgb.early_stopping(stopping_rounds=50))
        
        self.best_model = lgb.train(
            final_params,
            train_data,
            num_boost_round=num_boost_round,
            valid_sets=[val_data] if val_data else None,
            callbacks=callbacks
        )
        
        # Calculate feature importance
        feature_importance = pd.DataFrame({
            'feature': X.columns,
            'importance': self.best_model.feature_importance(importance_type='gain')
        }).sort_values('importance', ascending=False)
        
        results = {
            'best_params': self.best_params,
            'best_score': self.best_score,
            'feature_importance': feature_importance.to_dict('records'),
            'n_features': len(X.columns),
            'n_samples': len(X_full)
        }
        
        logger.info("LightGBM training completed successfully!")
        return results


def main():
    """Main function for LightGBM training."""
    parser = argparse.ArgumentParser(description="Train LightGBM model with hyperparameter tuning")
    parser.add_argument("--features_file", type=str, default="data/processed/train_features.csv",
                       help="Path to processed features CSV")
    parser.add_argument("--target_col", type=str, default="target", help="Target column name")
    parser.add_argument("--model_dir", type=str, default="models/lightgbm", help="Model output directory")
    parser.add_argument("--n_trials", type=int, default=50, help="Number of Optuna trials")
    parser.add_argument("--cv_folds", type=int, default=5, help="Number of CV folds")
    parser.add_argument("--train_size", type=float, default=0.8, help="Training set proportion")
    parser.add_argument("--random_state", type=int, default=42, help="Random seed")
    
    args = parser.parse_args()
    
    try:
        # Load data
        logger.info(f"Loading features from {args.features_file}")
        data_loader = DataLoader()
        df = data_loader.load_processed_features(
            os.path.basename(args.features_file),
            os.path.dirname(args.features_file)
        )
        
        # Prepare features and target
        if args.target_col not in df.columns:
            raise ValueError(f"Target column '{args.target_col}' not found in data")
        
        feature_cols = [col for col in df.columns if col != args.target_col]
        X = df[feature_cols]
        y = df[args.target_col]
        
        # Remove rows with NaN in target
        valid_idx = ~y.isna()
        X = X[valid_idx]
        y = y[valid_idx]
        
        logger.info(f"Training on {len(X)} samples with {len(X.columns)} features")
        
        # Train model
        trainer = LightGBMTrainer(
            n_trials=args.n_trials,
            cv_folds=args.cv_folds,
            train_size=args.train_size,
            random_state=args.random_state
        )
        
        results = trainer.train(X, y)
        
        # Save model
        model_dir = Path(args.model_dir)
        model_dir.mkdir(parents=True, exist_ok=True)
        
        versioner = get_versioner()
        version = versioner.generate_timestamp_version()
        model_path = model_dir / f"lightgbm_{version}.txt"
        
        metadata = {
            'version': version,
            'best_params': results['best_params'],
            'best_score': results['best_score'],
            'n_features': results['n_features'],
            'n_samples': results['n_samples'],
            'feature_importance': results['feature_importance'][:20]  # Top 20
        }
        
        save_lightgbm_model(trainer.best_model, str(model_path), metadata)
        
        # Register artifact
        versioner.register_artifact(
            "model",
            str(model_path),
            version,
            {"type": "lightgbm", **metadata}
        )
        
        # Save training results
        results_path = model_dir / f"training_results_{version}.json"
        with open(results_path, 'w') as f:
            json.dump(results, f, indent=2)
        
        logger.info(f"Model saved to {model_path}")
        logger.info(f"Training results saved to {results_path}")
        
    except Exception as e:
        logger.error(f"LightGBM training failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()


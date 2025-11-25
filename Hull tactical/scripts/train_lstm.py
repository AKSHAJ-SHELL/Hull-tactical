"""
LSTM training script with PyTorch.
Implements efficient batching, hyperparameter tuning with Optuna, and GPU support.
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
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import optuna
from optuna.samplers import TPESampler

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from utils.data_loader import DataLoader as DataLoaderUtil
from utils.model_utils import save_pytorch_model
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


class TimeSeriesDataset(Dataset):
    """PyTorch Dataset for time series data."""
    
    def __init__(self, X: np.ndarray, y: np.ndarray, sequence_length: int = 60):
        """
        Initialize dataset.
        
        Args:
            X: Feature array (n_samples, n_features)
            y: Target array (n_samples,)
            sequence_length: Length of input sequences
        """
        self.X = X
        self.y = y
        self.sequence_length = sequence_length
    
    def __len__(self) -> int:
        return len(self.X) - self.sequence_length + 1
    
    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Get a sequence and target.
        
        Args:
            idx: Sample index
            
        Returns:
            Tuple of (sequence, target)
        """
        seq = self.X[idx:idx + self.sequence_length]
        target = self.y[idx + self.sequence_length - 1]
        
        return torch.FloatTensor(seq), torch.FloatTensor([target])


class LSTMModel(nn.Module):
    """LSTM model for time series prediction."""
    
    def __init__(
        self,
        input_size: int,
        hidden_size: int = 128,
        num_layers: int = 2,
        dropout: float = 0.2,
        output_size: int = 1
    ):
        """
        Initialize LSTM model.
        
        Args:
            input_size: Number of input features
            hidden_size: LSTM hidden size
            num_layers: Number of LSTM layers
            dropout: Dropout rate
            output_size: Output size (1 for regression)
        """
        super(LSTMModel, self).__init__()
        
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        # LSTM layers
        self.lstm = nn.LSTM(
            input_size,
            hidden_size,
            num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0
        )
        
        # Fully connected layers
        self.fc1 = nn.Linear(hidden_size, hidden_size // 2)
        self.dropout = nn.Dropout(dropout)
        self.fc2 = nn.Linear(hidden_size // 2, output_size)
        self.relu = nn.ReLU()
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Forward pass.
        
        Args:
            x: Input tensor (batch_size, sequence_length, input_size)
            
        Returns:
            Output tensor (batch_size, output_size)
        """
        # LSTM forward
        lstm_out, _ = self.lstm(x)
        
        # Take the last output
        lstm_out = lstm_out[:, -1, :]
        
        # Fully connected layers
        out = self.fc1(lstm_out)
        out = self.relu(out)
        out = self.dropout(out)
        out = self.fc2(out)
        
        return out


class LSTMTrainer:
    """LSTM trainer with hyperparameter tuning."""
    
    def __init__(
        self,
        n_trials: int = 30,
        sequence_length: int = 60,
        train_size: float = 0.8,
        random_state: int = 42,
        device: Optional[str] = None
    ):
        """
        Initialize trainer.
        
        Args:
            n_trials: Number of Optuna trials
            sequence_length: Input sequence length
            train_size: Proportion of data for training
            random_state: Random seed
            device: Device to use (cuda/cpu). Auto-detects if None.
        """
        self.n_trials = n_trials
        self.sequence_length = sequence_length
        self.train_size = train_size
        self.random_state = random_state
        
        # Set device
        if device is None:
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        else:
            self.device = torch.device(device)
        
        logger.info(f"Using device: {self.device}")
        
        # Set random seeds
        torch.manual_seed(random_state)
        np.random.seed(random_state)
        if torch.cuda.is_available():
            torch.cuda.manual_seed(random_state)
        
        self.best_params = None
        self.best_model = None
        self.best_score = -np.inf
    
    def train_epoch(
        self,
        model: nn.Module,
        train_loader: DataLoader,
        optimizer: optim.Optimizer,
        criterion: nn.Module
    ) -> float:
        """
        Train for one epoch.
        
        Args:
            model: PyTorch model
            train_loader: Training data loader
            optimizer: Optimizer
            criterion: Loss function
            
        Returns:
            Average training loss
        """
        model.train()
        total_loss = 0.0
        n_batches = 0
        
        for batch_X, batch_y in train_loader:
            batch_X = batch_X.to(self.device)
            batch_y = batch_y.to(self.device)
            
            # Forward pass
            optimizer.zero_grad()
            outputs = model(batch_X)
            loss = criterion(outputs, batch_y)
            
            # Backward pass
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
            n_batches += 1
        
        return total_loss / n_batches if n_batches > 0 else 0.0
    
    def validate(
        self,
        model: nn.Module,
        val_loader: DataLoader,
        criterion: nn.Module
    ) -> Tuple[float, np.ndarray, np.ndarray]:
        """
        Validate model.
        
        Args:
            model: PyTorch model
            val_loader: Validation data loader
            criterion: Loss function
            
        Returns:
            Tuple of (average loss, predictions, targets)
        """
        model.eval()
        total_loss = 0.0
        predictions = []
        targets = []
        
        with torch.no_grad():
            for batch_X, batch_y in val_loader:
                batch_X = batch_X.to(self.device)
                batch_y = batch_y.to(self.device)
                
                outputs = model(batch_X)
                loss = criterion(outputs, batch_y)
                
                total_loss += loss.item()
                predictions.extend(outputs.cpu().numpy())
                targets.extend(batch_y.cpu().numpy())
        
        avg_loss = total_loss / len(val_loader) if len(val_loader) > 0 else 0.0
        return avg_loss, np.array(predictions), np.array(targets)
    
    def objective(
        self,
        trial: optuna.Trial,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: np.ndarray,
        y_val: np.ndarray
    ) -> float:
        """
        Optuna objective function.
        
        Args:
            trial: Optuna trial
            X_train: Training features
            y_train: Training targets
            X_val: Validation features
            y_val: Validation targets
            
        Returns:
            Validation Sharpe ratio
        """
        # Suggest hyperparameters
        hidden_size = trial.suggest_int('hidden_size', 32, 256)
        num_layers = trial.suggest_int('num_layers', 2, 3)
        dropout = trial.suggest_float('dropout', 0.1, 0.5)
        learning_rate = trial.suggest_float('learning_rate', 0.0001, 0.01, log=True)
        batch_size = trial.suggest_categorical('batch_size', [32, 64, 128])
        epochs = trial.suggest_int('epochs', 10, 100)
        
        # Create datasets
        train_dataset = TimeSeriesDataset(X_train, y_train, self.sequence_length)
        val_dataset = TimeSeriesDataset(X_val, y_val, self.sequence_length)
        
        train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
        val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)
        
        # Create model
        input_size = X_train.shape[1]
        model = LSTMModel(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout
        ).to(self.device)
        
        # Optimizer and loss
        optimizer = optim.Adam(model.parameters(), lr=learning_rate)
        criterion = nn.MSELoss()
        
        # Training with early stopping
        best_val_loss = np.inf
        patience = 10
        patience_counter = 0
        
        for epoch in range(epochs):
            # Train
            train_loss = self.train_epoch(model, train_loader, optimizer, criterion)
            
            # Validate
            val_loss, val_pred, val_target = self.validate(model, val_loader, criterion)
            
            # Early stopping
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                patience_counter = 0
            else:
                patience_counter += 1
                if patience_counter >= patience:
                    break
        
        # Calculate Sharpe ratio on validation set
        returns = pd.Series(val_pred.flatten() - val_target.flatten())
        sharpe = calculate_sharpe_ratio(returns)
        
        return sharpe
    
    def train(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        X_val: Optional[pd.DataFrame] = None,
        y_val: Optional[pd.Series] = None
    ) -> Dict:
        """
        Train LSTM model with hyperparameter tuning.
        
        Args:
            X: Training features
            y: Training targets
            X_val: Optional validation features
            y_val: Optional validation targets
            
        Returns:
            Dictionary with training results
        """
        logger.info("Starting LSTM training with hyperparameter tuning...")
        
        # Convert to numpy
        X_np = X.values.astype(np.float32)
        y_np = y.values.astype(np.float32)
        
        # Split data if validation not provided
        if X_val is None or y_val is None:
            split_idx = int(len(X) * self.train_size)
            X_train, X_val = X_np[:split_idx], X_np[split_idx:]
            y_train, y_val = y_np[:split_idx], y_np[split_idx:]
        else:
            X_train = X_np
            y_train = y_np
            X_val = X_val.values.astype(np.float32)
            y_val = y_val.values.astype(np.float32)
        
        logger.info(f"Training samples: {len(X_train)}, Validation samples: {len(X_val)}")
        
        # Create Optuna study
        study = optuna.create_study(
            direction='maximize',
            sampler=TPESampler(seed=self.random_state)
        )
        
        # Optimize
        logger.info(f"Running {self.n_trials} Optuna trials...")
        study.optimize(
            lambda trial: self.objective(trial, X_train, y_train, X_val, y_val),
            n_trials=self.n_trials,
            show_progress_bar=True
        )
        
        # Get best parameters
        self.best_params = study.best_params.copy()
        self.best_score = study.best_value
        
        logger.info(f"Best validation Sharpe: {self.best_score:.4f}")
        logger.info(f"Best parameters: {self.best_params}")
        
        # Train final model on full training set
        logger.info("Training final model on full training set...")
        
        # Combine train and val for final training
        X_full = np.concatenate([X_train, X_val], axis=0)
        y_full = np.concatenate([y_train, y_val], axis=0)
        
        # Use best hyperparameters
        hidden_size = self.best_params['hidden_size']
        num_layers = self.best_params['num_layers']
        dropout = self.best_params['dropout']
        learning_rate = self.best_params['learning_rate']
        batch_size = self.best_params['batch_size']
        epochs = self.best_params['epochs']
        
        # Create final datasets
        train_dataset = TimeSeriesDataset(X_full, y_full, self.sequence_length)
        train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
        
        # Create and train final model
        input_size = X_full.shape[1]
        self.best_model = LSTMModel(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout
        ).to(self.device)
        
        optimizer = optim.Adam(self.best_model.parameters(), lr=learning_rate)
        criterion = nn.MSELoss()
        
        for epoch in range(epochs):
            train_loss = self.train_epoch(self.best_model, train_loader, optimizer, criterion)
            if (epoch + 1) % 10 == 0:
                logger.info(f"Epoch {epoch + 1}/{epochs}, Loss: {train_loss:.6f}")
        
        results = {
            'best_params': self.best_params,
            'best_score': self.best_score,
            'n_features': input_size,
            'n_samples': len(X_full),
            'sequence_length': self.sequence_length
        }
        
        logger.info("LSTM training completed successfully!")
        return results


def main():
    """Main function for LSTM training."""
    parser = argparse.ArgumentParser(description="Train LSTM model with hyperparameter tuning")
    parser.add_argument("--features_file", type=str, default="data/processed/train_features.csv",
                       help="Path to processed features CSV")
    parser.add_argument("--target_col", type=str, default="target", help="Target column name")
    parser.add_argument("--model_dir", type=str, default="models/lstm", help="Model output directory")
    parser.add_argument("--n_trials", type=int, default=30, help="Number of Optuna trials")
    parser.add_argument("--sequence_length", type=int, default=60, help="Input sequence length")
    parser.add_argument("--train_size", type=float, default=0.8, help="Training set proportion")
    parser.add_argument("--random_state", type=int, default=42, help="Random seed")
    parser.add_argument("--device", type=str, default=None, help="Device (cuda/cpu). Auto-detects if None.")
    
    args = parser.parse_args()
    
    try:
        # Load data
        logger.info(f"Loading features from {args.features_file}")
        data_loader = DataLoaderUtil()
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
        trainer = LSTMTrainer(
            n_trials=args.n_trials,
            sequence_length=args.sequence_length,
            train_size=args.train_size,
            random_state=args.random_state,
            device=args.device
        )
        
        results = trainer.train(X, y)
        
        # Save model
        model_dir = Path(args.model_dir)
        model_dir.mkdir(parents=True, exist_ok=True)
        
        versioner = get_versioner()
        version = versioner.generate_timestamp_version()
        model_path = model_dir / f"lstm_{version}.pth"
        
        metadata = {
            'version': version,
            'best_params': results['best_params'],
            'best_score': results['best_score'],
            'n_features': results['n_features'],
            'n_samples': results['n_samples'],
            'sequence_length': results['sequence_length'],
            'input_size': results['n_features'],
            'hidden_size': results['best_params']['hidden_size'],
            'num_layers': results['best_params']['num_layers']
        }
        
        save_pytorch_model(trainer.best_model, str(model_path), metadata)
        
        # Register artifact
        versioner.register_artifact(
            "model",
            str(model_path),
            version,
            {"type": "lstm", **metadata}
        )
        
        # Save training results
        results_path = model_dir / f"training_results_{version}.json"
        with open(results_path, 'w') as f:
            json.dump(results, f, indent=2)
        
        logger.info(f"Model saved to {model_path}")
        logger.info(f"Training results saved to {results_path}")
        
    except Exception as e:
        logger.error(f"LSTM training failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()


"""
Continuous Training and Tuning Program
Continuously monitors data, retrains models, and tunes hyperparameters.
Supports scheduled retraining, performance monitoring, and automatic model updates.
"""

import os
import sys
import argparse
import logging
import time
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Optional, List
import pandas as pd

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from utils.versioning import get_versioner
from utils.metrics_utils import calculate_sharpe_ratio, calculate_risk_metrics

# Create logs directory before configuring logging
Path("artifacts/logs").mkdir(parents=True, exist_ok=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f"artifacts/logs/continuous_training_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class ContinuousTrainer:
    """Continuous training and tuning orchestrator."""
    
    def __init__(
        self,
        train_file: str,
        test_file: Optional[str] = None,
        target_col: str = "target",
        retrain_interval_hours: int = 24,
        min_improvement_threshold: float = 0.01,
        max_iterations: Optional[int] = None,
        n_trials_lightgbm: int = 50,
        n_trials_lstm: int = 30,
        enable_auto_tuning: bool = True
    ):
        """
        Initialize continuous trainer.
        
        Args:
            train_file: Path to training CSV
            test_file: Path to test CSV (optional)
            target_col: Target column name
            retrain_interval_hours: Hours between retraining cycles
            min_improvement_threshold: Minimum improvement (Sharpe ratio) to accept new model
            max_iterations: Maximum number of training iterations (None for infinite)
            n_trials_lightgbm: Number of Optuna trials for LightGBM
            n_trials_lstm: Number of Optuna trials for LSTM
            enable_auto_tuning: Enable automatic hyperparameter tuning
        """
        self.train_file = train_file
        self.test_file = test_file
        self.target_col = target_col
        self.retrain_interval_hours = retrain_interval_hours
        self.min_improvement_threshold = min_improvement_threshold
        self.max_iterations = max_iterations
        self.n_trials_lightgbm = n_trials_lightgbm
        self.n_trials_lstm = n_trials_lstm
        self.enable_auto_tuning = enable_auto_tuning
        
        self.versioner = get_versioner()
        self.training_history = []
        self.best_sharpe = -float('inf')
        self.best_model_version = None
        self.iteration_count = 0
        
        # Create state file
        self.state_file = Path("artifacts/continuous_training_state.json")
        self._load_state()
    
    def _load_state(self):
        """Load training state from disk."""
        if self.state_file.exists():
            try:
                with open(self.state_file, 'r') as f:
                    state = json.load(f)
                    self.best_sharpe = state.get("best_sharpe", -float('inf'))
                    self.best_model_version = state.get("best_model_version", None)
                    self.iteration_count = state.get("iteration_count", 0)
                    self.training_history = state.get("training_history", [])
                    logger.info(f"Loaded state: {self.iteration_count} iterations, best Sharpe: {self.best_sharpe:.4f}")
            except Exception as e:
                logger.warning(f"Failed to load state: {e}. Starting fresh.")
    
    def _save_state(self):
        """Save training state to disk."""
        try:
            self.state_file.parent.mkdir(parents=True, exist_ok=True)
            state = {
                "best_sharpe": self.best_sharpe,
                "best_model_version": self.best_model_version,
                "iteration_count": self.iteration_count,
                "training_history": self.training_history[-50:],  # Keep last 50 iterations
                "last_update": datetime.now().isoformat()
            }
            with open(self.state_file, 'w') as f:
                json.dump(state, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save state: {e}")
    
    def _check_data_updated(self) -> bool:
        """
        Check if training data has been updated.
        
        Returns:
            True if data file has been modified since last check
        """
        if not os.path.exists(self.train_file):
            return False
        
        file_mtime = os.path.getmtime(self.train_file)
        last_check_file = Path("artifacts/last_data_check.txt")
        
        if last_check_file.exists():
            last_check = float(last_check_file.read_text().strip())
            if file_mtime <= last_check:
                return False
        
        # Update last check time
        last_check_file.parent.mkdir(parents=True, exist_ok=True)
        last_check_file.write_text(str(file_mtime))
        return True
    
    def _run_training_iteration(self) -> Dict:
        """
        Run a single training iteration.
        
        Returns:
            Dictionary with training results and metrics
        """
        logger.info(f"\n{'='*80}")
        logger.info(f"Training Iteration #{self.iteration_count + 1}")
        logger.info(f"{'='*80}")
        
        iteration_start = datetime.now()
        
        try:
            # Run pipeline using subprocess
            import subprocess
            
            pipeline_script = Path(__file__).parent.parent / "pipeline.py"
            cmd = [
                sys.executable,
                str(pipeline_script),
                "--train_file", self.train_file,
                "--target_col", self.target_col,
                "--skip_submission"
            ]
            if self.test_file:
                cmd.extend(["--test_file", self.test_file])
            
            logger.info(f"Running pipeline: {' '.join(cmd)}")
            try:
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    check=True,
                    cwd=str(Path(__file__).parent.parent)
                )
                
                logger.info("Pipeline execution completed")
                results = {"status": "success", "output": result.stdout}
            except subprocess.CalledProcessError as e:
                logger.error(f"Pipeline execution failed with exit code {e.returncode}")
                logger.error(f"Pipeline stdout: {e.stdout}")
                logger.error(f"Pipeline stderr: {e.stderr}")
                raise
            
            # Get latest backtest results
            backtest_versions = self.versioner.list_versions("backtest")
            if backtest_versions:
                latest_backtest = backtest_versions[0]
                backtest_metrics = latest_backtest.get("metadata", {})
                sharpe = backtest_metrics.get("sharpe_ratio", 0)
                
                # Check if this is an improvement
                improvement = sharpe - self.best_sharpe
                is_improvement = improvement >= self.min_improvement_threshold
                
                iteration_result = {
                    "iteration": self.iteration_count + 1,
                    "timestamp": iteration_start.isoformat(),
                    "sharpe_ratio": sharpe,
                    "volatility": backtest_metrics.get("volatility", 0),
                    "max_drawdown": backtest_metrics.get("max_drawdown", 0),
                    "improvement": improvement,
                    "is_improvement": is_improvement,
                    "backtest_path": latest_backtest.get("path"),
                    "duration_seconds": (datetime.now() - iteration_start).total_seconds()
                }
                
                if is_improvement:
                    logger.info(f"✓ Improvement detected! Sharpe: {sharpe:.4f} (improvement: {improvement:+.4f})")
                    self.best_sharpe = sharpe
                    self.best_model_version = latest_backtest.get("version")
                    
                    # Regenerate submission with best models
                    logger.info("Regenerating submission with best models...")
                    try:
                        import subprocess
                        from pathlib import Path
                        
                        # Get best models
                        best_models = self.versioner.get_best_models(metric_key="sharpe_ratio")
                        
                        # Determine test features file path
                        if self.test_file:
                            # Convert raw test file path to processed features path
                            # Use proper path manipulation to only change directory, not filename
                            test_path = Path(self.test_file)
                            
                            # Build new path by replacing only the directory component
                            # Split path into parts and replace "raw" with "processed" only in directory parts
                            path_parts = list(test_path.parts)
                            new_parts = []
                            for part in path_parts[:-1]:  # All parts except the filename
                                if part == "raw":
                                    new_parts.append("processed")
                                else:
                                    new_parts.append(part)
                            
                            # Construct new path with processed directory and modified filename
                            new_parent = Path(*new_parts) if new_parts else Path("data/processed")
                            test_features_file = str(new_parent / (test_path.stem + "_features.csv"))
                            
                            # If processed file doesn't exist, use default
                            if not os.path.exists(test_features_file):
                                test_features_file = "data/processed/test_features.csv"
                        else:
                            test_features_file = "data/processed/test_features.csv"
                        
                        # Generate predictions with best models
                        cmd = [
                            sys.executable,
                            str(Path(__file__).parent / "predict.py"),
                            "--test_features_file", test_features_file
                        ]
                        
                        if best_models.get("lightgbm"):
                            cmd.extend(["--lightgbm_model", best_models["lightgbm"]])
                        if best_models.get("lstm"):
                            cmd.extend(["--lstm_model", best_models["lstm"]])
                        
                        result = subprocess.run(
                            cmd,
                            capture_output=True,
                            text=True,
                            check=True,
                            cwd=str(Path(__file__).parent.parent)
                        )
                        logger.info("Submission CSV regenerated successfully with best models")
                        logger.info(f"Submission saved to: artifacts/submissions/submission.csv")
                    except Exception as e:
                        logger.warning(f"Failed to regenerate submission: {e}")
                else:
                    logger.info(f"✗ No significant improvement. Sharpe: {sharpe:.4f} (change: {improvement:+.4f})")
                
                self.training_history.append(iteration_result)
                self._save_state()
                
                return iteration_result
            else:
                logger.warning("No backtest results found")
                return {"status": "no_backtest"}
                
        except subprocess.CalledProcessError as e:
            # Already logged detailed error above, just return error status
            logger.error(f"Training iteration failed: Pipeline command returned exit code {e.returncode}")
            return {"status": "error", "error": f"Pipeline failed with exit code {e.returncode}", "stdout": e.stdout, "stderr": e.stderr}
        except Exception as e:
            logger.error(f"Training iteration failed: {e}", exc_info=True)
            return {"status": "error", "error": str(e)}
    
    def _print_summary(self):
        """Print training summary."""
        logger.info(f"\n{'='*80}")
        logger.info("TRAINING SUMMARY")
        logger.info(f"{'='*80}")
        logger.info(f"Total Iterations: {self.iteration_count}")
        logger.info(f"Best Sharpe Ratio: {self.best_sharpe:.4f}")
        logger.info(f"Best Model Version: {self.best_model_version}")
        
        if self.training_history:
            recent = self.training_history[-5:]
            logger.info(f"\nRecent Iterations:")
            for result in recent:
                status = "✓" if result.get("is_improvement") else "✗"
                logger.info(
                    f"  {status} Iteration {result['iteration']}: "
                    f"Sharpe={result['sharpe_ratio']:.4f}, "
                    f"Improvement={result['improvement']:+.4f}"
                )
    
    def run_continuous(self, check_data_interval_minutes: int = 60):
        """
        Run continuous training loop.
        
        Args:
            check_data_interval_minutes: Minutes between data update checks
        """
        logger.info("=" * 80)
        logger.info("Starting Continuous Training and Tuning")
        logger.info("=" * 80)
        logger.info(f"Train file: {self.train_file}")
        logger.info(f"Target column: {self.target_col}")
        logger.info(f"Retrain interval: {self.retrain_interval_hours} hours")
        logger.info(f"Min improvement threshold: {self.min_improvement_threshold}")
        logger.info(f"Max iterations: {self.max_iterations or 'Unlimited'}")
        logger.info("=" * 80)
        
        last_training_time = datetime.now() - timedelta(hours=self.retrain_interval_hours)
        last_data_check = datetime.now()
        
        try:
            while True:
                current_time = datetime.now()
                
                # Check if max iterations reached
                if self.max_iterations and self.iteration_count >= self.max_iterations:
                    logger.info(f"Maximum iterations ({self.max_iterations}) reached. Stopping.")
                    break
                
                # Check for data updates
                if (current_time - last_data_check).total_seconds() >= check_data_interval_minutes * 60:
                    if self._check_data_updated():
                        logger.info("Training data updated! Scheduling retraining...")
                        last_training_time = current_time - timedelta(hours=self.retrain_interval_hours)
                    last_data_check = current_time
                
                # Check if it's time to retrain
                time_since_last_training = (current_time - last_training_time).total_seconds() / 3600
                
                if time_since_last_training >= self.retrain_interval_hours:
                    logger.info(f"\nTime to retrain! ({time_since_last_training:.1f} hours since last training)")
                    
                    # Run training iteration
                    result = self._run_training_iteration()
                    
                    if result.get("status") != "error":
                        self.iteration_count += 1
                        last_training_time = current_time
                        
                        # Print summary
                        self._print_summary()
                    
                    # Wait a bit before next check
                    time.sleep(300)  # 5 minutes
                else:
                    # Wait before next check
                    wait_time = min(3600, (self.retrain_interval_hours * 3600 - time_since_last_training * 3600) / 2)
                    wait_minutes = int(wait_time / 60)
                    logger.info(
                        f"Waiting {wait_minutes} minutes until next training "
                        f"({time_since_last_training:.1f}/{self.retrain_interval_hours} hours elapsed)"
                    )
                    time.sleep(wait_time)
                    
        except KeyboardInterrupt:
            logger.info("\nContinuous training interrupted by user.")
            self._print_summary()
        except Exception as e:
            logger.error(f"Continuous training error: {e}", exc_info=True)
            raise
        finally:
            self._save_state()
            logger.info("State saved. Exiting.")
    
    def run_single_iteration(self):
        """Run a single training iteration (for testing)."""
        logger.info("Running single training iteration...")
        result = self._run_training_iteration()
        if result.get("status") != "error":
            self.iteration_count += 1
            # Save state to persist iteration count
            self._save_state()
        self._print_summary()
        return result


def main():
    """Main function."""
    parser = argparse.ArgumentParser(description="Continuous Training and Tuning")
    parser.add_argument("--train_file", type=str, required=True, help="Path to training CSV")
    parser.add_argument("--test_file", type=str, default=None, help="Path to test CSV")
    parser.add_argument("--target_col", type=str, default="target", help="Target column name")
    parser.add_argument("--retrain_interval", type=int, default=24,
                       help="Hours between retraining cycles (default: 24)")
    parser.add_argument("--min_improvement", type=float, default=0.01,
                       help="Minimum Sharpe ratio improvement to accept model (default: 0.01)")
    parser.add_argument("--max_iterations", type=int, default=None,
                       help="Maximum number of training iterations (default: unlimited)")
    parser.add_argument("--n_trials_lgb", type=int, default=50,
                       help="Number of Optuna trials for LightGBM (default: 50)")
    parser.add_argument("--n_trials_lstm", type=int, default=30,
                       help="Number of Optuna trials for LSTM (default: 30)")
    parser.add_argument("--single_iteration", action="store_true",
                       help="Run only a single iteration (for testing)")
    parser.add_argument("--check_data_interval", type=int, default=60,
                       help="Minutes between data update checks (default: 60)")
    
    args = parser.parse_args()
    
    # Create logs directory
    Path("artifacts/logs").mkdir(parents=True, exist_ok=True)
    
    # Create trainer
    trainer = ContinuousTrainer(
        train_file=args.train_file,
        test_file=args.test_file,
        target_col=args.target_col,
        retrain_interval_hours=args.retrain_interval,
        min_improvement_threshold=args.min_improvement,
        max_iterations=args.max_iterations,
        n_trials_lightgbm=args.n_trials_lgb,
        n_trials_lstm=args.n_trials_lstm
    )
    
    # Run
    if args.single_iteration:
        trainer.run_single_iteration()
    else:
        trainer.run_continuous(check_data_interval_minutes=args.check_data_interval)


if __name__ == "__main__":
    main()


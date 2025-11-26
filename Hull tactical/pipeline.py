"""
Local pipeline orchestrator for sequential execution.
Runs all pipeline steps with logging and artifact collection.
"""

import os
import sys
import argparse
import logging
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional
import json

# Create logs directory before configuring logging
Path("artifacts/logs").mkdir(parents=True, exist_ok=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f"artifacts/logs/pipeline_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class PipelineOrchestrator:
    """Orchestrates pipeline execution."""
    
    def __init__(self, scripts_dir: str = "scripts"):
        """
        Initialize orchestrator.
        
        Args:
            scripts_dir: Directory containing pipeline scripts
        """
        self.scripts_dir = Path(scripts_dir)
        self.results = {}
    
    def run_script(
        self,
        script_name: str,
        args: Optional[list] = None,
        description: str = ""
    ) -> Dict:
        """
        Run a pipeline script.
        
        Args:
            script_name: Name of script to run
            args: Optional command-line arguments
            description: Description of the step
            
        Returns:
            Dictionary with execution results
        """
        script_path = self.scripts_dir / script_name
        
        if not script_path.exists():
            raise FileNotFoundError(f"Script not found: {script_path}")
        
        logger.info(f"Running: {description or script_name}")
        
        cmd = [sys.executable, str(script_path)]
        if args:
            cmd.extend(args)
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            
            logger.info(f"[OK] {description or script_name} completed successfully")
            
            return {
                "status": "success",
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode
            }
            
        except subprocess.CalledProcessError as e:
            logger.error(f"[FAILED] {description or script_name} failed")
            logger.error(f"Error output: {e.stderr}")
            raise
        except Exception as e:
            logger.error(f"[ERROR] {description or script_name} error: {e}")
            raise
    
    def run_pipeline(
        self,
        train_file: Optional[str] = None,
        test_file: Optional[str] = None,
        target_col: str = "target",
        skip_training: bool = False,
        skip_backtest: bool = False,
        skip_submission: bool = False,
        competition_name: str = "hull-tactical-market-prediction"
    ):
        """
        Run the full pipeline.
        
        Args:
            train_file: Path to training CSV
            test_file: Path to test CSV
            target_col: Target column name
            skip_training: Skip model training steps
            skip_backtest: Skip backtesting step
            skip_submission: Skip Kaggle submission
            competition_name: Kaggle competition name
        """
        logger.info("=" * 80)
        logger.info("Starting Hull Tactical Market Prediction Pipeline")
        logger.info("=" * 80)
        
        try:
            # Step 1: Extract features
            logger.info("\n" + "=" * 80)
            logger.info("STEP 1: Feature Extraction")
            logger.info("=" * 80)
            
            extract_args = ["--cache"]
            if train_file:
                extract_args.extend(["--train_file", train_file])
            if test_file:
                extract_args.extend(["--test_file", test_file])
            
            self.results["feature_extraction"] = self.run_script(
                "extract_features.py",
                extract_args,
                "Feature Extraction"
            )
            
            # Step 2 & 3: Train models
            if not skip_training:
                logger.info("\n" + "=" * 80)
                logger.info("STEP 2: LightGBM Training")
                logger.info("=" * 80)
                
                self.results["lightgbm_training"] = self.run_script(
                    "train_lightgbm.py",
                    ["--features_file", "data/processed/train_features.csv", "--target_col", target_col],
                    "LightGBM Training"
                )
                
                logger.info("\n" + "=" * 80)
                logger.info("STEP 3: LSTM Training")
                logger.info("=" * 80)
                
                self.results["lstm_training"] = self.run_script(
                    "train_lstm.py",
                    ["--features_file", "data/processed/train_features.csv", "--target_col", target_col],
                    "LSTM Training"
                )
            else:
                logger.info("Skipping model training (--skip_training)")
            
            # Step 4: Backtest
            if not skip_backtest:
                logger.info("\n" + "=" * 80)
                logger.info("STEP 4: Backtesting")
                logger.info("=" * 80)
                
                backtest_args = ["--features_file", "data/processed/train_features.csv", "--target_col", target_col]
                
                # Try to find latest models
                from utils.versioning import get_versioner
                versioner = get_versioner()
                model_versions = versioner.list_versions("model")
                
                lgb_model = None
                lstm_model = None
                for model in model_versions:
                    if model.get("metadata", {}).get("type") == "lightgbm" and not lgb_model:
                        lgb_model = model["path"]
                    elif model.get("metadata", {}).get("type") == "lstm" and not lstm_model:
                        lstm_model = model["path"]
                
                if lgb_model:
                    backtest_args.extend(["--lightgbm_model", lgb_model])
                if lstm_model:
                    backtest_args.extend(["--lstm_model", lstm_model])
                
                self.results["backtesting"] = self.run_script(
                    "backtest.py",
                    backtest_args,
                    "Backtesting"
                )
            else:
                logger.info("Skipping backtesting (--skip_backtest)")
            
            # Step 5: Generate predictions
            logger.info("\n" + "=" * 80)
            logger.info("STEP 5: Generate Predictions")
            logger.info("=" * 80)
            
            predict_args = ["--test_features_file", "data/processed/test_features.csv"]
            
            # Try to find best models based on backtest performance
            if not skip_training:
                from utils.versioning import get_versioner
                versioner = get_versioner()
                
                # Get best models based on backtest Sharpe ratio
                best_models = versioner.get_best_models(metric_key="sharpe_ratio")
                
                lgb_model = best_models.get("lightgbm")
                lstm_model = best_models.get("lstm")
                
                if lgb_model:
                    logger.info(f"Using best LightGBM model: {lgb_model}")
                    predict_args.extend(["--lightgbm_model", lgb_model])
                else:
                    logger.warning("No LightGBM model found")
                
                if lstm_model:
                    logger.info(f"Using best LSTM model: {lstm_model}")
                    predict_args.extend(["--lstm_model", lstm_model])
                else:
                    logger.warning("No LSTM model found")
            
            self.results["prediction"] = self.run_script(
                "predict.py",
                predict_args,
                "Ensemble Prediction"
            )
            
            # Step 6: Submit to Kaggle (optional)
            if not skip_submission:
                logger.info("\n" + "=" * 80)
                logger.info("STEP 6: Kaggle Submission")
                logger.info("=" * 80)
                
                submission_file = "artifacts/submissions/submission.csv"
                if os.path.exists(submission_file):
                    self.results["submission"] = self.run_script(
                        "submit_kaggle.py",
                        [
                            "--submission_file", submission_file,
                            "--competition", competition_name
                        ],
                        "Kaggle Submission"
                    )
                else:
                    logger.warning(f"Submission file not found: {submission_file}")
            else:
                logger.info("Skipping Kaggle submission (--skip_submission flag set)")
            
            # Summary
            logger.info("\n" + "=" * 80)
            logger.info("PIPELINE COMPLETED SUCCESSFULLY")
            logger.info("=" * 80)
            
            logger.info("\nPipeline Summary:")
            for step, result in self.results.items():
                status = "[OK]" if result.get("status") == "success" else "[FAILED]"
                logger.info(f"  {status} {step}")
            
            return self.results
            
        except Exception as e:
            logger.error(f"\nPipeline failed: {e}", exc_info=True)
            raise


def main():
    """Main function."""
    parser = argparse.ArgumentParser(description="Run Hull Tactical Pipeline")
    parser.add_argument("--train_file", type=str, default=None, help="Path to training CSV")
    parser.add_argument("--test_file", type=str, default=None, help="Path to test CSV")
    parser.add_argument("--target_col", type=str, default="target", help="Target column name (default: target)")
    parser.add_argument("--skip_training", action="store_true", help="Skip model training")
    parser.add_argument("--skip_backtest", action="store_true", help="Skip backtesting")
    parser.add_argument("--skip_submission", action="store_true", help="Skip Kaggle submission (default: False, submissions enabled)")
    parser.add_argument("--competition", type=str, default="hull-tactical-market-prediction",
                       help="Kaggle competition name")
    
    args = parser.parse_args()
    
    # Create logs directory
    Path("artifacts/logs").mkdir(parents=True, exist_ok=True)
    
    # Run pipeline
    orchestrator = PipelineOrchestrator()
    try:
        orchestrator.run_pipeline(
            train_file=args.train_file,
            test_file=args.test_file,
            target_col=args.target_col,
            skip_training=args.skip_training,
            skip_backtest=args.skip_backtest,
            skip_submission=args.skip_submission,
            competition_name=args.competition
        )
    except Exception as e:
        logger.error(f"Pipeline execution failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()


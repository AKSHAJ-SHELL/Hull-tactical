"""
Prefect DAG for Hull Tactical Market Prediction Pipeline.
Orchestrates feature extraction, training, backtesting, prediction, and submission.
"""

import os
import sys
from pathlib import Path
from typing import Dict, Optional
import logging

from prefect import flow, task
from prefect.logging import get_run_logger

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from utils.versioning import get_versioner

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


@task(name="extract_features", retries=2, retry_delay_seconds=60)
def extract_features_task(
    train_file: Optional[str] = None,
    test_file: Optional[str] = None,
    target_col: str = "target",
    cache: bool = True
) -> Dict:
    """
    Task to extract features from raw data.
    
    Args:
        train_file: Path to training CSV
        test_file: Path to test CSV
        target_col: Target column name
        cache: Use cached features if available
        
    Returns:
        Dictionary with task results
    """
    logger = get_run_logger()
    logger.info("Starting feature extraction task...")
    
    try:
        import subprocess
        cmd = [
            sys.executable,
            str(Path(__file__).parent.parent / "scripts" / "extract_features.py")
        ]
        if cache:
            cmd.append("--cache")
        if train_file:
            cmd.extend(["--train_file", train_file])
        if test_file:
            cmd.extend(["--test_file", test_file])
        cmd.extend(["--target_col", target_col])
        
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        logger.info("Feature extraction completed successfully")
        
        return {
            "status": "success",
            "output": result.stdout
        }
    except subprocess.CalledProcessError as e:
        logger.error(f"Feature extraction failed: {e.stderr}")
        raise
    except Exception as e:
        logger.error(f"Feature extraction error: {e}")
        raise


@task(name="train_lightgbm", retries=1, retry_delay_seconds=120)
def train_lightgbm_task(
    features_file: str = "data/processed/train_features.csv",
    target_col: str = "target",
    n_trials: int = 50
) -> Dict:
    """
    Task to train LightGBM model.
    
    Args:
        features_file: Path to processed features
        target_col: Target column name
        n_trials: Number of Optuna trials
        
    Returns:
        Dictionary with model path and metrics
    """
    logger = get_run_logger()
    logger.info("Starting LightGBM training task...")
    
    try:
        import subprocess
        cmd = [
            sys.executable,
            str(Path(__file__).parent.parent / "scripts" / "train_lightgbm.py"),
            "--features_file", features_file,
            "--target_col", target_col,
            "--n_trials", str(n_trials)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        logger.info("LightGBM training completed successfully")
        
        # Get latest LightGBM model version (filter by type)
        versioner = get_versioner()
        all_models = versioner.list_versions("model")
        model_path = None
        for model in all_models:
            if model.get("metadata", {}).get("type") == "lightgbm":
                model_path = model["path"]
                break
        
        return {
            "status": "success",
            "model_path": model_path,
            "output": result.stdout
        }
    except subprocess.CalledProcessError as e:
        logger.error(f"LightGBM training failed: {e.stderr}")
        raise
    except Exception as e:
        logger.error(f"LightGBM training error: {e}")
        raise


@task(name="train_lstm", retries=1, retry_delay_seconds=120)
def train_lstm_task(
    features_file: str = "data/processed/train_features.csv",
    target_col: str = "target",
    n_trials: int = 30
) -> Dict:
    """
    Task to train LSTM model.
    
    Args:
        features_file: Path to processed features
        target_col: Target column name
        n_trials: Number of Optuna trials
        
    Returns:
        Dictionary with model path and metrics
    """
    logger = get_run_logger()
    logger.info("Starting LSTM training task...")
    
    try:
        import subprocess
        cmd = [
            sys.executable,
            str(Path(__file__).parent.parent / "scripts" / "train_lstm.py"),
            "--features_file", features_file,
            "--target_col", target_col,
            "--n_trials", str(n_trials)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        logger.info("LSTM training completed successfully")
        
        # Get latest LSTM model version (filter by type)
        versioner = get_versioner()
        all_models = versioner.list_versions("model")
        model_path = None
        for model in all_models:
            if model.get("metadata", {}).get("type") == "lstm":
                model_path = model["path"]
                break
        
        return {
            "status": "success",
            "model_path": model_path,
            "output": result.stdout
        }
    except subprocess.CalledProcessError as e:
        logger.error(f"LSTM training failed: {e.stderr}")
        raise
    except Exception as e:
        logger.error(f"LSTM training error: {e}")
        raise


@task(name="backtest", retries=1)
def backtest_task(
    features_file: str = "data/processed/train_features.csv",
    target_col: str = "target",
    lightgbm_model: Optional[str] = None,
    lstm_model: Optional[str] = None
) -> Dict:
    """
    Task to run backtesting.
    
    Args:
        features_file: Path to processed features
        target_col: Target column name
        lightgbm_model: Path to LightGBM model
        lstm_model: Path to LSTM model
        
    Returns:
        Dictionary with backtest results
    """
    logger = get_run_logger()
    logger.info("Starting backtesting task...")
    
    try:
        import subprocess
        cmd = [
            sys.executable,
            str(Path(__file__).parent.parent / "scripts" / "backtest.py"),
            "--features_file", features_file,
            "--target_col", target_col
        ]
        if lightgbm_model:
            cmd.extend(["--lightgbm_model", lightgbm_model])
        if lstm_model:
            cmd.extend(["--lstm_model", lstm_model])
        
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        logger.info("Backtesting completed successfully")
        
        # Get latest backtest version
        versioner = get_versioner()
        latest = versioner.get_latest_version("backtest")
        
        return {
            "status": "success",
            "backtest_path": latest["path"] if latest else None,
            "output": result.stdout
        }
    except subprocess.CalledProcessError as e:
        logger.error(f"Backtesting failed: {e.stderr}")
        raise
    except Exception as e:
        logger.error(f"Backtesting error: {e}")
        raise


@task(name="predict", retries=1)
def predict_task(
    test_features_file: str = "data/processed/test_features.csv",
    lightgbm_model: Optional[str] = None,
    lstm_model: Optional[str] = None
) -> Dict:
    """
    Task to generate ensemble predictions.
    
    Args:
        test_features_file: Path to test features
        lightgbm_model: Path to LightGBM model
        lstm_model: Path to LSTM model
        
    Returns:
        Dictionary with submission file path
    """
    logger = get_run_logger()
    logger.info("Starting prediction task...")
    
    try:
        import subprocess
        cmd = [
            sys.executable,
            str(Path(__file__).parent.parent / "scripts" / "predict.py"),
            "--test_features_file", test_features_file
        ]
        if lightgbm_model:
            cmd.extend(["--lightgbm_model", lightgbm_model])
        if lstm_model:
            cmd.extend(["--lstm_model", lstm_model])
        
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        logger.info("Prediction completed successfully")
        
        # Get latest submission version
        versioner = get_versioner()
        latest = versioner.get_latest_version("submission")
        
        return {
            "status": "success",
            "submission_file": latest["path"] if latest else "artifacts/submissions/submission.csv",
            "output": result.stdout
        }
    except subprocess.CalledProcessError as e:
        logger.error(f"Prediction failed: {e.stderr}")
        raise
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise


@task(name="submit_kaggle", retries=0)
def submit_kaggle_task(
    submission_file: str,
    competition: str,
    message: Optional[str] = None,
    validate_only: bool = False
) -> Dict:
    """
    Task to submit to Kaggle.
    
    Args:
        submission_file: Path to submission CSV
        competition: Kaggle competition name
        message: Submission message
        validate_only: Only validate, don't submit
        
    Returns:
        Dictionary with submission results
    """
    logger = get_run_logger()
    logger.info("Starting Kaggle submission task...")
    
    try:
        import subprocess
        cmd = [
            sys.executable,
            str(Path(__file__).parent.parent / "scripts" / "submit_kaggle.py"),
            "--submission_file", submission_file,
            "--competition", competition
        ]
        if message:
            cmd.extend(["--message", message])
        if validate_only:
            cmd.append("--validate_only")
        
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        logger.info("Kaggle submission completed successfully")
        
        return {
            "status": "success",
            "output": result.stdout
        }
    except subprocess.CalledProcessError as e:
        logger.error(f"Kaggle submission failed: {e.stderr}")
        raise
    except Exception as e:
        logger.error(f"Kaggle submission error: {e}")
        raise


@flow(name="hull_tactical_pipeline", log_prints=True)
def hull_pipeline_flow(
    train_file: Optional[str] = None,
    test_file: Optional[str] = None,
    target_col: str = "target",
    competition_name: str = "hull-tactical-market-prediction",
    n_trials_lightgbm: int = 50,
    n_trials_lstm: int = 30,
    validate_only: bool = False,
    skip_submission: bool = False
):
    """
    Main Prefect flow for Hull Tactical Market Prediction pipeline.
    
    Args:
        train_file: Path to training CSV
        test_file: Path to test CSV
        target_col: Target column name (default: "target")
        competition_name: Kaggle competition name
        n_trials_lightgbm: Number of Optuna trials for LightGBM
        n_trials_lstm: Number of Optuna trials for LSTM
        validate_only: Only validate submission, don't submit
        skip_submission: Skip Kaggle submission
    """
    logger = get_run_logger()
    logger.info("Starting Hull Tactical Market Prediction Pipeline")
    logger.info(f"Using target column: {target_col}")
    
    # Step 1: Extract features
    logger.info("Step 1: Extracting features...")
    feature_result = extract_features_task(
        train_file=train_file, 
        test_file=test_file, 
        target_col=target_col,
        cache=True
    )
    
    # Step 2 & 3: Train models (can run in parallel)
    logger.info("Step 2-3: Training models...")
    lightgbm_result = train_lightgbm_task(
        features_file="data/processed/train_features.csv",
        target_col=target_col,
        n_trials=n_trials_lightgbm
    )
    lstm_result = train_lstm_task(
        features_file="data/processed/train_features.csv",
        target_col=target_col,
        n_trials=n_trials_lstm
    )
    
    # Step 4: Backtest
    logger.info("Step 4: Running backtesting...")
    backtest_result = backtest_task(
        features_file="data/processed/train_features.csv",
        target_col=target_col,
        lightgbm_model=lightgbm_result.get("model_path"),
        lstm_model=lstm_result.get("model_path")
    )
    
    # Step 5: Generate predictions
    logger.info("Step 5: Generating predictions...")
    predict_result = predict_task(
        test_features_file="data/processed/test_features.csv",
        lightgbm_model=lightgbm_result.get("model_path"),
        lstm_model=lstm_result.get("model_path")
    )
    
    # Step 6: Submit to Kaggle (optional)
    if not skip_submission:
        logger.info("Step 6: Submitting to Kaggle...")
        submission_result = submit_kaggle_task(
            submission_file=predict_result.get("submission_file", "artifacts/submissions/submission.csv"),
            competition=competition_name,
            validate_only=validate_only
        )
        logger.info(f"Submission result: {submission_result}")
    else:
        logger.info("Skipping Kaggle submission")
    
    logger.info("Pipeline completed successfully!")
    
    return {
        "feature_extraction": feature_result,
        "lightgbm_training": lightgbm_result,
        "lstm_training": lstm_result,
        "backtesting": backtest_result,
        "prediction": predict_result
    }


if __name__ == "__main__":
    # Run the flow
    hull_pipeline_flow()


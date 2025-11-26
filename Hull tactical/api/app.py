"""
Flask API for serving ensemble predictions.
Provides endpoints for single predictions, batch predictions, health checks, and metrics.
"""

import os
import sys
import logging
from pathlib import Path
from typing import Dict, List, Optional
import json

from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from scripts.predict import EnsemblePredictor, load_models
from utils.versioning import get_versioner

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for dashboard integration

# Global predictor instance
predictor: Optional[EnsemblePredictor] = None
model_metadata: Dict = {}


def load_predictor():
    """Load ensemble predictor on startup."""
    global predictor, model_metadata
    
    try:
        # Try to load latest models from versioner
        versioner = get_versioner()
        
        # Get latest LightGBM model
        lgb_versions = versioner.list_versions("model")
        lgb_model_path = None
        for v in lgb_versions:
            if v.get("metadata", {}).get("type") == "lightgbm":
                lgb_model_path = v["path"]
                break
        
        # Get latest LSTM model
        lstm_model_path = None
        for v in versioner.list_versions("model"):
            if v.get("metadata", {}).get("type") == "lstm":
                lstm_model_path = v["path"]
                break
        
        # Load models
        lightgbm_model, lstm_model, config = load_models(
            lgb_model_path,
            lstm_model_path,
            device="cpu"
        )
        
        if lightgbm_model or lstm_model:
            predictor = EnsemblePredictor(
                lightgbm_model=lightgbm_model,
                lstm_model=lstm_model,
                device="cpu"
            )
            
            model_metadata = {
                "lightgbm_loaded": lightgbm_model is not None,
                "lstm_loaded": lstm_model is not None,
                "lightgbm_path": lgb_model_path,
                "lstm_path": lstm_model_path
            }
            
            logger.info("Ensemble predictor loaded successfully")
            logger.info(f"Model metadata: {model_metadata}")
        else:
            logger.warning("No models found. API will return errors until models are trained.")
            
    except Exception as e:
        logger.error(f"Failed to load predictor: {e}")
        logger.warning("API will return errors until models are loaded.")


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "predictor_loaded": predictor is not None,
        "model_metadata": model_metadata
    }), 200


@app.route('/predict', methods=['POST'])
def predict_single():
    """
    Single prediction endpoint.
    
    Expected JSON:
    {
        "features": {
            "feature1": value1,
            "feature2": value2,
            ...
        }
    }
    
    Returns:
    {
        "prediction": float,
        "status": "success"
    }
    """
    if predictor is None:
        return jsonify({
            "error": "Predictor not loaded. Please train models first."
        }), 503
    
    try:
        data = request.get_json()
        
        if not data or "features" not in data:
            return jsonify({
                "error": "Invalid request. Expected 'features' key."
            }), 400
        
        features = data["features"]
        
        # Convert to DataFrame
        df = pd.DataFrame([features])
        
        # Generate prediction
        prediction = predictor.predict_ensemble(df)
        
        return jsonify({
            "prediction": float(prediction.iloc[0]),
            "status": "success"
        }), 200
        
    except Exception as e:
        logger.error(f"Prediction error: {e}", exc_info=True)
        return jsonify({
            "error": str(e),
            "status": "error"
        }), 500


@app.route('/predict_batch', methods=['POST'])
def predict_batch():
    """
    Batch prediction endpoint.
    
    Expected JSON:
    {
        "features": [
            {"feature1": value1, "feature2": value2, ...},
            {"feature1": value1, "feature2": value2, ...},
            ...
        ]
    }
    
    Returns:
    {
        "predictions": [float, float, ...],
        "status": "success"
    }
    """
    if predictor is None:
        return jsonify({
            "error": "Predictor not loaded. Please train models first."
        }), 503
    
    try:
        data = request.get_json()
        
        if not data or "features" not in data:
            return jsonify({
                "error": "Invalid request. Expected 'features' key with list of feature dictionaries."
            }), 400
        
        features_list = data["features"]
        
        if not isinstance(features_list, list):
            return jsonify({
                "error": "Features must be a list of dictionaries."
            }), 400
        
        # Convert to DataFrame
        df = pd.DataFrame(features_list)
        
        # Generate predictions
        predictions = predictor.predict_ensemble(df)
        
        return jsonify({
            "predictions": predictions.tolist(),
            "status": "success",
            "n_samples": len(predictions)
        }), 200
        
    except Exception as e:
        logger.error(f"Batch prediction error: {e}", exc_info=True)
        return jsonify({
            "error": str(e),
            "status": "error"
        }), 500


@app.route('/metrics', methods=['GET'])
def get_metrics():
    """
    Get latest model metrics.
    
    Returns:
    {
        "metrics": {...},
        "model_versions": {...}
    }
    """
    try:
        versioner = get_versioner()
        
        # Get latest backtest results
        latest_backtest = versioner.get_latest_version("backtest")
        backtest_metrics = latest_backtest.get("metadata", {}) if latest_backtest else {}
        
        # Get model versions (filter by type to get correct models)
        all_models = versioner.list_versions("model")
        model_versions = {
            "lightgbm": None,
            "lstm": None
        }
        
        # Find latest LightGBM and LSTM models
        for model in all_models:
            model_type = model.get("metadata", {}).get("type")
            if model_type == "lightgbm" and model_versions["lightgbm"] is None:
                model_versions["lightgbm"] = model
            elif model_type == "lstm" and model_versions["lstm"] is None:
                model_versions["lstm"] = model
        
        return jsonify({
            "backtest_metrics": backtest_metrics,
            "model_versions": {
                "lightgbm": model_versions["lightgbm"]["version"] if model_versions["lightgbm"] else None,
                "lstm": model_versions["lstm"]["version"] if model_versions["lstm"] else None
            },
            "status": "success"
        }), 200
        
    except Exception as e:
        logger.error(f"Metrics error: {e}", exc_info=True)
        return jsonify({
            "error": str(e),
            "status": "error"
        }), 500


@app.route('/reload', methods=['POST'])
def reload_models():
    """
    Reload models from disk.
    
    Returns:
    {
        "status": "success",
        "message": "Models reloaded"
    }
    """
    try:
        load_predictor()
        return jsonify({
            "status": "success",
            "message": "Models reloaded successfully",
            "model_metadata": model_metadata
        }), 200
    except Exception as e:
        logger.error(f"Reload error: {e}", exc_info=True)
        return jsonify({
            "error": str(e),
            "status": "error"
        }), 500


if __name__ == "__main__":
    # Load predictor on startup
    load_predictor()
    
    # Run Flask app
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)


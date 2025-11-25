"""
Model save/load utilities for LightGBM and LSTM models.
Handles versioning, serialization, and model metadata.
"""

import os
import json
import pickle
import joblib
from pathlib import Path
from typing import Optional, Dict, Any
import logging

import lightgbm as lgb
import torch
import torch.nn as nn

logger = logging.getLogger(__name__)


def save_lightgbm_model(
    model: lgb.Booster,
    model_path: str,
    metadata: Optional[Dict[str, Any]] = None
):
    """
    Save LightGBM model with metadata.
    
    Args:
        model: Trained LightGBM Booster
        model_path: Path to save model
        metadata: Optional metadata dictionary
    """
    model_dir = Path(model_path).parent
    model_dir.mkdir(parents=True, exist_ok=True)
    
    # Save model
    model.save_model(model_path)
    logger.info(f"Saved LightGBM model to {model_path}")
    
    # Save metadata if provided
    if metadata:
        metadata_path = str(model_path).replace(".txt", "_metadata.json")
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        logger.info(f"Saved model metadata to {metadata_path}")


def load_lightgbm_model(model_path: str) -> lgb.Booster:
    """
    Load LightGBM model.
    
    Args:
        model_path: Path to saved model
        
    Returns:
        Loaded LightGBM Booster
    """
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model not found: {model_path}")
    
    model = lgb.Booster(model_file=model_path)
    logger.info(f"Loaded LightGBM model from {model_path}")
    return model


def load_lightgbm_metadata(model_path: str) -> Optional[Dict[str, Any]]:
    """
    Load LightGBM model metadata.
    
    Args:
        model_path: Path to model file
        
    Returns:
        Metadata dictionary or None
    """
    metadata_path = str(model_path).replace(".txt", "_metadata.json")
    if os.path.exists(metadata_path):
        with open(metadata_path, 'r') as f:
            return json.load(f)
    return None


def save_pytorch_model(
    model: nn.Module,
    model_path: str,
    metadata: Optional[Dict[str, Any]] = None,
    save_state_dict: bool = True
):
    """
    Save PyTorch model with metadata.
    
    Args:
        model: Trained PyTorch model
        model_path: Path to save model
        metadata: Optional metadata dictionary
        save_state_dict: If True, save only state dict; if False, save full model
    """
    model_dir = Path(model_path).parent
    model_dir.mkdir(parents=True, exist_ok=True)
    
    # Save model
    if save_state_dict:
        torch.save(model.state_dict(), model_path)
    else:
        torch.save(model, model_path)
    logger.info(f"Saved PyTorch model to {model_path}")
    
    # Save metadata if provided
    if metadata:
        metadata_path = str(model_path).replace(".pth", "_metadata.json")
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        logger.info(f"Saved model metadata to {metadata_path}")


def load_pytorch_model(
    model_class: type,
    model_path: str,
    device: str = "cpu",
    **model_kwargs
) -> nn.Module:
    """
    Load PyTorch model.
    
    Args:
        model_class: Model class to instantiate
        model_path: Path to saved model
        device: Device to load model on
        **model_kwargs: Keyword arguments for model initialization
        
    Returns:
        Loaded PyTorch model
    """
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model not found: {model_path}")
    
    # Load state dict
    state_dict = torch.load(model_path, map_location=device)
    
    # Instantiate model
    model = model_class(**model_kwargs)
    model.load_state_dict(state_dict)
    model.to(device)
    model.eval()
    
    logger.info(f"Loaded PyTorch model from {model_path}")
    return model


def load_pytorch_metadata(model_path: str) -> Optional[Dict[str, Any]]:
    """
    Load PyTorch model metadata.
    
    Args:
        model_path: Path to model file
        
    Returns:
        Metadata dictionary or None
    """
    metadata_path = str(model_path).replace(".pth", "_metadata.json")
    if os.path.exists(metadata_path):
        with open(metadata_path, 'r') as f:
            return json.load(f)
    return None


def save_ensemble_config(
    config: Dict[str, Any],
    config_path: str
):
    """
    Save ensemble configuration (weights, model paths, etc.).
    
    Args:
        config: Ensemble configuration dictionary
        config_path: Path to save config
    """
    config_dir = Path(config_path).parent
    config_dir.mkdir(parents=True, exist_ok=True)
    
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    logger.info(f"Saved ensemble config to {config_path}")


def load_ensemble_config(config_path: str) -> Dict[str, Any]:
    """
    Load ensemble configuration.
    
    Args:
        config_path: Path to config file
        
    Returns:
        Ensemble configuration dictionary
    """
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Ensemble config not found: {config_path}")
    
    with open(config_path, 'r') as f:
        config = json.load(f)
    logger.info(f"Loaded ensemble config from {config_path}")
    return config


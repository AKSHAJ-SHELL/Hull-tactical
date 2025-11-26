"""
Artifact versioning system for models, metrics, and submissions.
Provides timestamp-based and hash-based versioning with manifest tracking.
"""

import os
import json
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, List
import logging

logger = logging.getLogger(__name__)


class ArtifactVersioner:
    """
    Manages versioning for pipeline artifacts (models, metrics, submissions).
    
    Supports:
    - Timestamp-based versioning (YYYYMMDD_HHMMSS)
    - Hash-based versioning (MD5 of file content)
    - Version manifest tracking
    - Automatic cleanup of old versions
    """
    
    def __init__(self, artifacts_dir: str = "artifacts"):
        """
        Initialize versioner.
        
        Args:
            artifacts_dir: Base directory for artifacts
        """
        self.artifacts_dir = Path(artifacts_dir)
        self.manifest_file = self.artifacts_dir / "version_manifest.json"
        self.manifest = self._load_manifest()
    
    def _load_manifest(self) -> Dict:
        """Load version manifest from disk."""
        if self.manifest_file.exists():
            try:
                with open(self.manifest_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Failed to load manifest: {e}. Creating new manifest.")
        return {}
    
    def _save_manifest(self):
        """Save version manifest to disk."""
        try:
            self.artifacts_dir.mkdir(parents=True, exist_ok=True)
            with open(self.manifest_file, 'w') as f:
                json.dump(self.manifest, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save manifest: {e}")
    
    def generate_timestamp_version(self) -> str:
        """
        Generate timestamp-based version string.
        
        Returns:
            Version string in format YYYYMMDD_HHMMSS
        """
        return datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def generate_hash_version(self, file_path: str) -> str:
        """
        Generate hash-based version from file content.
        
        Args:
            file_path: Path to file to hash
            
        Returns:
            MD5 hash string (first 12 characters)
        """
        try:
            with open(file_path, 'rb') as f:
                file_hash = hashlib.md5(f.read()).hexdigest()
            return file_hash[:12]
        except Exception as e:
            logger.error(f"Failed to generate hash for {file_path}: {e}")
            return self.generate_timestamp_version()
    
    def register_artifact(
        self,
        artifact_type: str,
        artifact_path: str,
        version: str,
        metadata: Optional[Dict] = None
    ):
        """
        Register an artifact in the version manifest.
        
        Args:
            artifact_type: Type of artifact (model, metric, submission, backtest)
            artifact_path: Path to the artifact file
            version: Version identifier
            metadata: Optional metadata dictionary
        """
        if artifact_type not in self.manifest:
            self.manifest[artifact_type] = []
        
        entry = {
            "version": version,
            "path": str(artifact_path),
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        
        self.manifest[artifact_type].append(entry)
        self._save_manifest()
        logger.info(f"Registered {artifact_type} artifact: {version} at {artifact_path}")
    
    def get_latest_version(self, artifact_type: str) -> Optional[Dict]:
        """
        Get the latest version of an artifact type.
        
        Args:
            artifact_type: Type of artifact
            
        Returns:
            Latest artifact entry or None
        """
        if artifact_type not in self.manifest or not self.manifest[artifact_type]:
            return None
        
        entries = self.manifest[artifact_type]
        # Sort by timestamp (most recent first)
        entries.sort(key=lambda x: x["timestamp"], reverse=True)
        return entries[0]
    
    def list_versions(self, artifact_type: str) -> List[Dict]:
        """
        List all versions of an artifact type.
        
        Args:
            artifact_type: Type of artifact
            
        Returns:
            List of artifact entries, sorted by timestamp (newest first)
        """
        if artifact_type not in self.manifest:
            return []
        
        entries = self.manifest[artifact_type]
        entries.sort(key=lambda x: x["timestamp"], reverse=True)
        return entries
    
    def get_best_models(self, metric_key: str = "sharpe_ratio") -> Dict[str, Optional[str]]:
        """
        Get the best models based on backtest performance metrics.
        
        This function finds models that were used in the best-performing backtest
        (highest Sharpe ratio by default) and returns their paths.
        
        Args:
            metric_key: Key in backtest metadata to use for ranking (default: "sharpe_ratio")
            
        Returns:
            Dictionary with "lightgbm" and "lstm" keys containing model paths or None
        """
        best_models = {"lightgbm": None, "lstm": None}
        
        # Get all backtest results
        backtests = self.list_versions("backtest")
        if not backtests:
            logger.warning("No backtest results found. Using latest models instead.")
            # Fallback to latest models
            all_models = self.list_versions("model")
            for model in all_models:
                model_type = model.get("metadata", {}).get("type")
                if model_type == "lightgbm" and not best_models["lightgbm"]:
                    best_models["lightgbm"] = model["path"]
                elif model_type == "lstm" and not best_models["lstm"]:
                    best_models["lstm"] = model["path"]
            return best_models
        
        # Find backtest with best metric
        best_backtest = None
        best_metric_value = float('-inf')
        
        for backtest in backtests:
            metadata = backtest.get("metadata", {})
            metric_value = metadata.get(metric_key, float('-inf'))
            if metric_value > best_metric_value:
                best_metric_value = metric_value
                best_backtest = backtest
        
        if not best_backtest:
            logger.warning("No valid backtest found. Using latest models instead.")
            # Fallback to latest models
            all_models = self.list_versions("model")
            for model in all_models:
                model_type = model.get("metadata", {}).get("type")
                if model_type == "lightgbm" and not best_models["lightgbm"]:
                    best_models["lightgbm"] = model["path"]
                elif model_type == "lstm" and not best_models["lstm"]:
                    best_models["lstm"] = model["path"]
            return best_models
        
        logger.info(f"Best backtest found with {metric_key}: {best_metric_value:.4f}")
        
        # Extract model paths from best backtest metadata
        # Backtest metadata should contain model versions or paths
        backtest_metadata = best_backtest.get("metadata", {})
        
        # Try to find models used in this backtest
        # First, try to get model versions from backtest metadata
        lgb_version = backtest_metadata.get("lightgbm_version")
        lstm_version = backtest_metadata.get("lstm_version")
        
        # If versions are stored, find corresponding model paths
        all_models = self.list_versions("model")
        
        if lgb_version:
            for model in all_models:
                if (model.get("version") == lgb_version and 
                    model.get("metadata", {}).get("type") == "lightgbm"):
                    best_models["lightgbm"] = model["path"]
                    break
        
        if lstm_version:
            for model in all_models:
                if (model.get("version") == lstm_version and 
                    model.get("metadata", {}).get("type") == "lstm"):
                    best_models["lstm"] = model["path"]
                    break
        
        # If model versions not found in backtest metadata, use latest models of each type
        if not best_models["lightgbm"]:
            for model in all_models:
                if model.get("metadata", {}).get("type") == "lightgbm":
                    best_models["lightgbm"] = model["path"]
                    break
        
        if not best_models["lstm"]:
            for model in all_models:
                if model.get("metadata", {}).get("type") == "lstm":
                    best_models["lstm"] = model["path"]
                    break
        
        return best_models
    
    def cleanup_old_versions(self, artifact_type: str, keep_n: int = 5):
        """
        Remove old versions, keeping only the N most recent.
        
        Args:
            artifact_type: Type of artifact
            keep_n: Number of recent versions to keep
        """
        if artifact_type not in self.manifest:
            return
        
        entries = self.list_versions(artifact_type)
        if len(entries) <= keep_n:
            return
        
        # Remove old entries
        to_remove = entries[keep_n:]
        for entry in to_remove:
            # Remove file if it exists
            file_path = Path(entry["path"])
            if file_path.exists():
                try:
                    file_path.unlink()
                    logger.info(f"Removed old artifact: {file_path}")
                except Exception as e:
                    logger.warning(f"Failed to remove {file_path}: {e}")
        
        # Update manifest
        self.manifest[artifact_type] = entries[:keep_n]
        self._save_manifest()
        logger.info(f"Cleaned up {artifact_type}: kept {keep_n} most recent versions")


# Global versioner instance
_versioner = None

def get_versioner(artifacts_dir: str = "artifacts") -> ArtifactVersioner:
    """Get or create global versioner instance."""
    global _versioner
    if _versioner is None:
        _versioner = ArtifactVersioner(artifacts_dir)
    return _versioner


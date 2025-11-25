"""
Kaggle submission script with automatic submission handling.
Respects max 5 submissions rule and validates submission format.
"""

import os
import sys
import argparse
import logging
import json
import subprocess
from pathlib import Path
from typing import Dict, Optional, Tuple
import pandas as pd

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from utils.versioning import get_versioner

# Create logs directory before configuring logging
Path("artifacts/logs").mkdir(parents=True, exist_ok=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class KaggleSubmitter:
    """Kaggle submission handler with submission counter and validation."""
    
    def __init__(
        self,
        competition_name: str,
        submission_counter_file: str = "artifacts/submissions/submission_counter.json",
        max_submissions: int = 5
    ):
        """
        Initialize submitter.
        
        Args:
            competition_name: Kaggle competition name
            submission_counter_file: Path to submission counter file
            max_submissions: Maximum number of submissions allowed
        """
        self.competition_name = competition_name
        self.submission_counter_file = Path(submission_counter_file)
        self.max_submissions = max_submissions
        self.counter = self._load_counter()
    
    def _load_counter(self) -> Dict:
        """Load submission counter from file."""
        if self.submission_counter_file.exists():
            try:
                with open(self.submission_counter_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Failed to load counter: {e}. Starting fresh.")
        
        return {
            "submission_count": 0,
            "submissions": []
        }
    
    def _save_counter(self):
        """Save submission counter to file."""
        self.submission_counter_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.submission_counter_file, 'w') as f:
            json.dump(self.counter, f, indent=2)
    
    def validate_submission(self, submission_file: str) -> Tuple[bool, Optional[str]]:
        """
        Validate submission file format.
        
        Args:
            submission_file: Path to submission CSV
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            df = pd.read_csv(submission_file)
            
            # Check required columns
            required_cols = ['sample_id', 'target']
            missing_cols = [col for col in required_cols if col not in df.columns]
            if missing_cols:
                return False, f"Missing required columns: {missing_cols}"
            
            # Check for NaN values
            if df['target'].isna().any():
                return False, "Submission contains NaN values in target column"
            
            # Check data types
            if not pd.api.types.is_numeric_dtype(df['target']):
                return False, "Target column must be numeric"
            
            # Check for duplicates
            if df['sample_id'].duplicated().any():
                return False, "Submission contains duplicate sample_id values"
            
            logger.info(f"Submission validation passed: {len(df)} samples")
            return True, None
            
        except Exception as e:
            return False, f"Validation error: {str(e)}"
    
    def check_submission_limit(self) -> Tuple[bool, str]:
        """
        Check if submission limit has been reached.
        
        Returns:
            Tuple of (can_submit, message)
        """
        current_count = self.counter["submission_count"]
        
        if current_count >= self.max_submissions:
            return False, f"Maximum submissions ({self.max_submissions}) reached. Cannot submit."
        
        remaining = self.max_submissions - current_count
        return True, f"Submissions remaining: {remaining}/{self.max_submissions}"
    
    def submit(
        self,
        submission_file: str,
        message: Optional[str] = None,
        validate_only: bool = False
    ) -> Dict:
        """
        Submit to Kaggle competition.
        
        Args:
            submission_file: Path to submission CSV
            message: Optional submission message
            validate_only: If True, only validate without submitting
            
        Returns:
            Dictionary with submission results
        """
        # Validate submission file
        is_valid, error_msg = self.validate_submission(submission_file)
        if not is_valid:
            raise ValueError(f"Submission validation failed: {error_msg}")
        
        # Check submission limit
        can_submit, limit_msg = self.check_submission_limit()
        if not can_submit:
            raise ValueError(limit_msg)
        
        logger.info(limit_msg)
        
        if validate_only:
            logger.info("Validation-only mode: not submitting to Kaggle")
            return {
                "status": "validated",
                "submission_file": submission_file,
                "message": "Submission validated successfully (not submitted)"
            }
        
        # Prepare submission command
        cmd = [
            "kaggle", "competitions", "submit",
            self.competition_name,
            "-f", submission_file,
            "-m", message or f"Submission {self.counter['submission_count'] + 1}"
        ]
        
        logger.info(f"Submitting to Kaggle competition: {self.competition_name}")
        logger.info(f"Command: {' '.join(cmd)}")
        
        try:
            # Execute Kaggle CLI command
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            
            logger.info("Submission successful!")
            logger.info(f"Kaggle output: {result.stdout}")
            
            # Update counter
            self.counter["submission_count"] += 1
            submission_entry = {
                "submission_number": self.counter["submission_count"],
                "file": submission_file,
                "message": message,
                "timestamp": pd.Timestamp.now().isoformat()
            }
            self.counter["submissions"].append(submission_entry)
            self._save_counter()
            
            return {
                "status": "success",
                "submission_number": self.counter["submission_count"],
                "submission_file": submission_file,
                "kaggle_output": result.stdout,
                "remaining_submissions": self.max_submissions - self.counter["submission_count"]
            }
            
        except subprocess.CalledProcessError as e:
            error_msg = f"Kaggle submission failed: {e.stderr}"
            logger.error(error_msg)
            raise RuntimeError(error_msg)
        except FileNotFoundError:
            error_msg = "Kaggle CLI not found. Please install: pip install kaggle"
            logger.error(error_msg)
            raise RuntimeError(error_msg)
    
    def get_submission_history(self) -> list:
        """Get submission history."""
        return self.counter.get("submissions", [])


def main():
    """Main function for Kaggle submission."""
    parser = argparse.ArgumentParser(description="Submit predictions to Kaggle")
    parser.add_argument("--submission_file", type=str, required=True,
                       help="Path to submission CSV file")
    parser.add_argument("--competition", type=str, required=True,
                       help="Kaggle competition name")
    parser.add_argument("--message", type=str, default=None,
                       help="Submission message")
    parser.add_argument("--validate_only", action="store_true",
                       help="Only validate submission, don't submit")
    parser.add_argument("--max_submissions", type=int, default=5,
                       help="Maximum number of submissions allowed")
    
    args = parser.parse_args()
    
    try:
        # Check if submission file exists
        if not os.path.exists(args.submission_file):
            raise FileNotFoundError(f"Submission file not found: {args.submission_file}")
        
        # Create submitter
        submitter = KaggleSubmitter(
            competition_name=args.competition,
            max_submissions=args.max_submissions
        )
        
        # Submit
        result = submitter.submit(
            args.submission_file,
            message=args.message,
            validate_only=args.validate_only
        )
        
        logger.info(f"Submission result: {result}")
        
        # Register artifact
        if not args.validate_only:
            versioner = get_versioner()
            version = versioner.generate_timestamp_version()
            versioner.register_artifact(
                "submission",
                args.submission_file,
                version,
                {
                    "competition": args.competition,
                    "submission_number": result.get("submission_number"),
                    "status": result.get("status")
                }
            )
        
        # Print submission history
        history = submitter.get_submission_history()
        if history:
            logger.info(f"\nSubmission History ({len(history)} submissions):")
            for sub in history[-5:]:  # Show last 5
                logger.info(f"  #{sub['submission_number']}: {sub['timestamp']} - {sub.get('message', 'N/A')}")
        
    except Exception as e:
        logger.error(f"Submission failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()


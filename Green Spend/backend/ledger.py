"""
Blockchain Simulation - JSON-based Ledger
Stores badge verifications in a local JSON file
"""
import json
import hashlib
from datetime import datetime
from typing import Dict, Optional
import os

# Get the project root directory (parent of backend)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER_FILE = os.path.join(PROJECT_ROOT, "data", "ledger.json")


def ensure_ledger_exists():
    """Create ledger file if it doesn't exist"""
    os.makedirs(os.path.dirname(LEDGER_FILE), exist_ok=True)
    if not os.path.exists(LEDGER_FILE):
        with open(LEDGER_FILE, "w") as f:
            json.dump([], f)


def generate_hash(badge_data: Dict) -> str:
    """
    Generate SHA256 hash from badge data
    
    Args:
        badge_data: Dictionary containing badge information
        
    Returns:
        SHA256 hash as hexadecimal string
    """
    # Create a string representation of badge data
    badge_string = f"{badge_data['badge']}{badge_data['timestamp']}{badge_data['footprint']}"
    
    # Generate hash
    hash_object = hashlib.sha256(badge_string.encode())
    return hash_object.hexdigest()


def store_badge(hash: str, badge_data: Dict) -> bool:
    """
    Store badge entry in ledger.json
    
    Args:
        hash: SHA256 hash of the badge
        badge_data: Dictionary containing badge, timestamp, footprint, and data
        
    Returns:
        True if successful
    """
    ensure_ledger_exists()
    
    # Load existing ledger
    with open(LEDGER_FILE, "r") as f:
        ledger = json.load(f)
    
    # Create entry
    entry = {
        "hash": hash,
        "badge": badge_data["badge"],
        "timestamp": badge_data["timestamp"],
        "footprint": badge_data["footprint"],
        "data": badge_data.get("data", {})
    }
    
    # Append to ledger
    ledger.append(entry)
    
    # Save ledger
    with open(LEDGER_FILE, "w") as f:
        json.dump(ledger, f, indent=2)
    
    return True


def get_badge(hash: str) -> Optional[Dict]:
    """
    Retrieve badge entry from ledger by hash
    
    Args:
        hash: SHA256 hash to look up
        
    Returns:
        Badge entry dictionary or None if not found
    """
    ensure_ledger_exists()
    
    if not os.path.exists(LEDGER_FILE):
        return None
    
    # Load ledger
    with open(LEDGER_FILE, "r") as f:
        ledger = json.load(f)
    
    # Find entry by hash
    for entry in ledger:
        if entry["hash"] == hash:
            return entry
    
    return None


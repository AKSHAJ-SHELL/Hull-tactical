"""
Smart Categorizer Agent
Automatically cleans and categorizes transactions using rule-based heuristics
"""
import json
import os
from typing import List, Dict, Tuple
from models import Transaction, CategorizationIssue

# Get the project root directory
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES_FILE = os.path.join(PROJECT_ROOT, "data", "categorizer_rules.json")


def load_rules() -> Dict:
    """Load categorization rules from JSON file"""
    if not os.path.exists(RULES_FILE):
        # Return default rules if file doesn't exist
        return {
            "keyword_to_category": {},
            "typo_corrections": {},
            "known_categories": ["Food", "Transport", "Energy", "Shopping", "Entertainment", "Other"]
        }
    
    with open(RULES_FILE, "r") as f:
        return json.load(f)


def normalize_category(category: str) -> str:
    """Normalize category string (trim, capitalize first letter)"""
    if not category:
        return ""
    return category.strip().capitalize()


def check_typo(category: str, typo_map: Dict[str, str]) -> Tuple[str, float]:
    """
    Check if category is a known typo
    
    Returns:
        Tuple of (corrected_category, confidence)
    """
    normalized = normalize_category(category)
    
    # Exact match
    if normalized in typo_map:
        return typo_map[normalized], 0.95
    
    # Case-insensitive match
    for typo, correct in typo_map.items():
        if normalized.lower() == typo.lower():
            return correct, 0.90
    
    return category, 0.0


def suggest_from_description(description: str, keyword_map: Dict[str, str], known_categories: List[str]) -> Tuple[str, float]:
    """
    Suggest category based on description keywords
    
    Returns:
        Tuple of (suggested_category, confidence)
    """
    if not description:
        return "Other", 0.3
    
    desc_lower = description.lower()
    matches = []
    
    # Find matching keywords
    for keyword, category in keyword_map.items():
        if keyword.lower() in desc_lower:
            matches.append((category, len(keyword)))  # Weight by keyword length
    
    if matches:
        # Get most specific match (longest keyword)
        matches.sort(key=lambda x: x[1], reverse=True)
        suggested = matches[0][0]
        
        # Calculate confidence based on keyword specificity
        confidence = min(0.85, 0.5 + (matches[0][1] / 20.0))
        
        return suggested, confidence
    
    return "Other", 0.3


def clean_transactions(transactions: List[Transaction]) -> Tuple[List[Transaction], List[CategorizationIssue]]:
    """
    Clean and categorize transactions
    
    Args:
        transactions: List of transaction objects
        
    Returns:
        Tuple of (cleaned_transactions, issues_list)
    """
    rules = load_rules()
    keyword_map = rules.get("keyword_to_category", {})
    typo_map = rules.get("typo_corrections", {})
    known_categories = rules.get("known_categories", [])
    
    cleaned = []
    issues = []
    
    for idx, transaction in enumerate(transactions):
        original_category = transaction.category.strip()
        cleaned_category = original_category
        reason = ""
        confidence = 1.0
        needs_fix = False
        
        # Normalize category
        normalized = normalize_category(original_category)
        
        # Check if category is empty or unknown
        if not normalized or normalized not in known_categories:
            needs_fix = True
            
            # First, try typo correction
            corrected, typo_confidence = check_typo(normalized, typo_map)
            if typo_confidence > 0.5:
                cleaned_category = corrected
                reason = f"Typo correction: '{original_category}' → '{corrected}'"
                confidence = typo_confidence
            else:
                # Try keyword matching from description
                suggested, keyword_confidence = suggest_from_description(
                    transaction.description, keyword_map, known_categories
                )
                cleaned_category = suggested
                reason = f"Keyword match from description: '{transaction.description[:50]}...'"
                confidence = keyword_confidence
                
                if not original_category:
                    reason = f"Missing category - suggested from description"
        
        # Create cleaned transaction
        cleaned_transaction = Transaction(
            date=transaction.date,
            amount=transaction.amount,
            category=cleaned_category,
            description=transaction.description
        )
        cleaned.append(cleaned_transaction)
        
        # Record issue if category was changed
        if needs_fix and cleaned_category != original_category:
            issues.append(
                CategorizationIssue(
                    transaction_index=idx,
                    original_category=original_category or "(empty)",
                    suggested_category=cleaned_category,
                    reason=reason,
                    confidence=round(confidence, 2)
                )
            )
    
    return cleaned, issues


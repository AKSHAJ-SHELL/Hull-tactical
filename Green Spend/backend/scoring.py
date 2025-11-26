"""
Carbon Footprint Scoring Engine
Maps transaction categories to CO₂ emissions and calculates footprint
"""
from typing import List, Dict
from models import Transaction, CategoryBreakdown, Recommendation


# Carbon footprint mapping: kg CO₂ per $100 spent
CARBON_MAPPING = {
    "Food": 2.5,
    "Transport": 5.0,
    "Energy": 8.0,
    "Shopping": 3.0,
    "Entertainment": 1.5,
    "Other": 2.0,
}

# Reference percentile thresholds (based on typical spending patterns)
# These represent typical annual footprints in kg CO₂
PERCENTILE_THRESHOLDS = {
    "A": 500,   # 0-30th percentile: < 500 kg CO₂
    "B": 1500,  # 30-70th percentile: 500-1500 kg CO₂
    "C": float('inf'),  # 70-100th percentile: > 1500 kg CO₂
}


def calculate_footprint(transactions: List[Transaction]) -> Dict:
    """
    Calculate total carbon footprint and category breakdown
    
    Args:
        transactions: List of transaction objects
        
    Returns:
        Dictionary with total_footprint, total_amount, and category_breakdown
    """
    category_totals = {}
    
    # Initialize all categories
    for category in CARBON_MAPPING.keys():
        category_totals[category] = {"amount": 0.0, "footprint": 0.0}
    
    # Process each transaction
    for transaction in transactions:
        category = transaction.category.strip()
        
        # Default to "Other" if category not found
        if category not in CARBON_MAPPING:
            category = "Other"
        
        amount = transaction.amount
        emission_factor = CARBON_MAPPING[category]
        
        # Calculate footprint: (amount / 100) * emission_factor
        footprint = (amount / 100.0) * emission_factor
        
        category_totals[category]["amount"] += amount
        category_totals[category]["footprint"] += footprint
    
    # Calculate totals
    total_amount = sum(cat["amount"] for cat in category_totals.values())
    total_footprint = sum(cat["footprint"] for cat in category_totals.values())
    
    # Build category breakdown
    category_breakdown = []
    for category, data in category_totals.items():
        if data["amount"] > 0:  # Only include categories with transactions
            percentage = (data["footprint"] / total_footprint * 100) if total_footprint > 0 else 0
            category_breakdown.append(
                CategoryBreakdown(
                    category=category,
                    amount=round(data["amount"], 2),
                    footprint=round(data["footprint"], 2),
                    percentage=round(percentage, 1)
                )
            )
    
    return {
        "total_footprint": round(total_footprint, 2),
        "total_amount": round(total_amount, 2),
        "category_breakdown": category_breakdown
    }


def generate_recommendations(footprint_data: Dict) -> List[Recommendation]:
    """
    Generate personalized recommendations based on carbon footprint
    
    Args:
        footprint_data: Dictionary with total_footprint and category_breakdown
        
    Returns:
        List of Recommendation objects
    """
    recommendations = []
    total_footprint = footprint_data["total_footprint"]
    category_breakdown = footprint_data["category_breakdown"]
    
    # Sort categories by footprint (highest first)
    sorted_categories = sorted(category_breakdown, key=lambda x: x.footprint, reverse=True)
    
    # Generate recommendations for top 3 categories
    for i, cat_data in enumerate(sorted_categories[:3]):
        category = cat_data.category
        footprint = cat_data.footprint
        
        if category == "Energy":
            recommendations.append(
                Recommendation(
                    category=category,
                    suggestion="Switch to renewable energy sources. Consider solar panels or green energy providers.",
                    potential_savings=round(footprint * 0.3, 2)
                )
            )
        elif category == "Transport":
            recommendations.append(
                Recommendation(
                    category=category,
                    suggestion="Use public transportation, carpool, or consider electric vehicles. Reduce air travel when possible.",
                    potential_savings=round(footprint * 0.4, 2)
                )
            )
        elif category == "Shopping":
            recommendations.append(
                Recommendation(
                    category=category,
                    suggestion="Buy second-hand items, support sustainable brands, and reduce unnecessary purchases.",
                    potential_savings=round(footprint * 0.25, 2)
                )
            )
        elif category == "Food":
            recommendations.append(
                Recommendation(
                    category=category,
                    suggestion="Reduce meat consumption, buy local and seasonal produce, and minimize food waste.",
                    potential_savings=round(footprint * 0.2, 2)
                )
            )
        elif category == "Entertainment":
            recommendations.append(
                Recommendation(
                    category=category,
                    suggestion="Choose low-carbon entertainment options like local events, streaming, or outdoor activities.",
                    potential_savings=round(footprint * 0.15, 2)
                )
            )
        else:
            recommendations.append(
                Recommendation(
                    category=category,
                    suggestion="Review spending in this category and look for sustainable alternatives.",
                    potential_savings=round(footprint * 0.2, 2)
                )
            )
    
    # Add general recommendation if footprint is high
    if total_footprint > 1000:
        recommendations.append(
            Recommendation(
                category="General",
                suggestion="Your carbon footprint is above average. Consider a comprehensive sustainability audit.",
                potential_savings=round(total_footprint * 0.15, 2)
            )
        )
    
    return recommendations


def calculate_percentile(total_footprint: float) -> str:
    """
    Calculate badge grade based on percentile thresholds
    
    Args:
        total_footprint: Total carbon footprint in kg CO₂
        
    Returns:
        Badge grade: "A", "B", or "C"
    """
    if total_footprint < PERCENTILE_THRESHOLDS["A"]:
        return "A"
    elif total_footprint < PERCENTILE_THRESHOLDS["B"]:
        return "B"
    else:
        return "C"


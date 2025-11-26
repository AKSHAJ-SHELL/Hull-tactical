"""
What-If Simulator Agent
Simulates alternative spending patterns and optimizes for target badge grades
"""
from typing import List, Dict, Optional
from models import CategoryBreakdown
from scoring import CARBON_MAPPING, PERCENTILE_THRESHOLDS, calculate_percentile


def simulate_footprint(
    category_breakdown: List[CategoryBreakdown],
    adjustments: List[Dict[str, float]]
) -> Dict:
    """
    Simulate carbon footprint with category adjustments
    
    Args:
        category_breakdown: Current category breakdown
        adjustments: List of adjustments, each with 'category' and 'reduction_percent'
        
    Returns:
        Dictionary with projected_footprint, projected_breakdown, and projected_badge
    """
    # Create adjustment map
    adjustment_map = {adj['category']: adj['reduction_percent'] for adj in adjustments}
    
    # Calculate new breakdown
    new_breakdown = []
    total_amount = 0.0
    total_footprint = 0.0
    
    for cat in category_breakdown:
        reduction = adjustment_map.get(cat.category, 0.0) / 100.0
        new_amount = cat.amount * (1 - reduction)
        emission_factor = CARBON_MAPPING.get(cat.category, 2.0)
        new_footprint = (new_amount / 100.0) * emission_factor
        
        total_amount += new_amount
        total_footprint += new_footprint
        
        new_breakdown.append(
            CategoryBreakdown(
                category=cat.category,
                amount=round(new_amount, 2),
                footprint=round(new_footprint, 2),
                percentage=0.0  # Will be calculated after
            )
        )
    
    # Calculate percentages
    for cat in new_breakdown:
        if total_footprint > 0:
            cat.percentage = round((cat.footprint / total_footprint * 100), 1)
    
    # Calculate projected badge
    projected_badge = calculate_percentile(total_footprint)
    
    return {
        "projected_footprint": round(total_footprint, 2),
        "projected_amount": round(total_amount, 2),
        "projected_breakdown": new_breakdown,
        "projected_badge": projected_badge
    }


def optimize_for_badge(
    category_breakdown: List[CategoryBreakdown],
    target_badge: str = "A",
    max_reduction_per_category: float = 30.0
) -> Dict:
    """
    Optimize category reductions to achieve target badge
    
    Uses greedy algorithm:
    1. Sort categories by footprint (descending)
    2. Try reducing top category incrementally until threshold met
    3. If not enough, move to next category
    
    Args:
        category_breakdown: Current category breakdown
        target_badge: Target badge grade (A, B, or C)
        max_reduction_per_category: Maximum reduction percentage per category
        
    Returns:
        Dictionary with suggested_adjustments and projected results
    """
    # Get target threshold
    target_threshold = PERCENTILE_THRESHOLDS.get(target_badge, PERCENTILE_THRESHOLDS["A"])
    
    # Calculate current total
    current_total = sum(cat.footprint for cat in category_breakdown)
    
    # If already at target, return no adjustments
    if current_total < target_threshold:
        return {
            "suggested_adjustments": [],
            "projected_footprint": current_total,
            "projected_badge": calculate_percentile(current_total),
            "message": f"Already at badge {calculate_percentile(current_total)}"
        }
    
    # Sort categories by footprint (descending)
    sorted_categories = sorted(category_breakdown, key=lambda x: x.footprint, reverse=True)
    
    adjustments = []
    remaining_reduction_needed = current_total - target_threshold
    
    for cat in sorted_categories:
        if remaining_reduction_needed <= 0:
            break
        
        # Calculate how much reduction this category needs
        emission_factor = CARBON_MAPPING.get(cat.category, 2.0)
        current_footprint = cat.footprint
        
        # Try different reduction percentages
        for reduction_percent in [5, 10, 15, 20, 25, max_reduction_per_category]:
            if reduction_percent > max_reduction_per_category:
                break
            
            new_amount = cat.amount * (1 - reduction_percent / 100.0)
            new_footprint = (new_amount / 100.0) * emission_factor
            footprint_saved = current_footprint - new_footprint
            
            if footprint_saved >= remaining_reduction_needed:
                # This reduction is enough
                adjustments.append({
                    "category": cat.category,
                    "reduction_percent": reduction_percent
                })
                remaining_reduction_needed = 0
                break
            elif footprint_saved > 0:
                # Use maximum allowed reduction
                if reduction_percent == max_reduction_per_category:
                    adjustments.append({
                        "category": cat.category,
                        "reduction_percent": max_reduction_per_category
                    })
                    remaining_reduction_needed -= footprint_saved
                    break
    
    # Simulate with adjustments
    if adjustments:
        result = simulate_footprint(category_breakdown, adjustments)
        result["suggested_adjustments"] = adjustments
        return result
    else:
        # Could not reach target with constraints
        return {
            "suggested_adjustments": [],
            "projected_footprint": current_total,
            "projected_badge": calculate_percentile(current_total),
            "message": f"Cannot reach badge {target_badge} with max {max_reduction_per_category}% reduction per category"
        }


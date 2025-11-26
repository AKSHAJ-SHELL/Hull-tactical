"""
Green Coach Agent
Generates personalized weekly action plans and learns from user completion patterns
"""
import json
import os
from datetime import datetime
from typing import List, Dict, Optional
from models import CategoryBreakdown, Recommendation

# Get the project root directory
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLANS_FILE = os.path.join(PROJECT_ROOT, "data", "coach_plans.json")


def load_plans() -> List[Dict]:
    """Load plans from JSON file"""
    if not os.path.exists(PLANS_FILE):
        return []
    
    with open(PLANS_FILE, "r") as f:
        return json.load(f)


def save_plans(plans: List[Dict]):
    """Save plans to JSON file"""
    os.makedirs(os.path.dirname(PLANS_FILE), exist_ok=True)
    with open(PLANS_FILE, "w") as f:
        json.dump(plans, f, indent=2)


def generate_task_templates() -> Dict[str, List[Dict]]:
    """
    Generate task templates by category
    
    Returns:
        Dictionary mapping category to list of task templates
    """
    return {
        "Transport": [
            {
                "text": "Replace {count} solo car commute{plural} with bus/bike this week",
                "base_savings": 3.0,
                "count": 2
            },
            {
                "text": "Use public transportation for {count} trip{plural} instead of driving",
                "base_savings": 2.5,
                "count": 3
            },
            {
                "text": "Carpool or share a ride for {count} commute{plural}",
                "base_savings": 2.0,
                "count": 2
            }
        ],
        "Food": [
            {
                "text": "Have {count} meat-free meal{plural} this week",
                "base_savings": 1.5,
                "count": 3
            },
            {
                "text": "Buy local produce for {count} meal{plural}",
                "base_savings": 1.0,
                "count": 2
            },
            {
                "text": "Reduce food waste by planning {count} meal{plural} ahead",
                "base_savings": 0.8,
                "count": 3
            }
        ],
        "Energy": [
            {
                "text": "Turn off lights and electronics when not in use for {count} day{plural}",
                "base_savings": 2.0,
                "count": 5
            },
            {
                "text": "Lower thermostat by 2°F for {count} day{plural}",
                "base_savings": 1.5,
                "count": 3
            },
            {
                "text": "Use energy-efficient settings for {count} day{plural}",
                "base_savings": 1.2,
                "count": 4
            }
        ],
        "Shopping": [
            {
                "text": "Skip {count} online purchase{plural} this week",
                "base_savings": 1.5,
                "count": 2
            },
            {
                "text": "Buy second-hand for {count} item{plural} instead of new",
                "base_savings": 1.0,
                "count": 1
            },
            {
                "text": "Wait {count} day{plural} before making non-essential purchases",
                "base_savings": 0.8,
                "count": 3
            }
        ],
        "Entertainment": [
            {
                "text": "Choose low-carbon entertainment for {count} activity{plural}",
                "base_savings": 0.5,
                "count": 2
            },
            {
                "text": "Stream instead of going out for {count} event{plural}",
                "base_savings": 0.4,
                "count": 1
            }
        ]
    }


def generate_plan(
    total_footprint: float,
    category_breakdown: List[CategoryBreakdown],
    plan_id: Optional[str] = None
) -> Dict:
    """
    Generate a 7-day action plan based on footprint data
    
    Args:
        total_footprint: Total carbon footprint
        category_breakdown: Category breakdown list
        plan_id: Optional plan ID (for updates)
        
    Returns:
        Dictionary with plan_id, tasks, and summary
    """
    import hashlib
    
    # Generate plan ID if not provided
    if not plan_id:
        timestamp = datetime.now().isoformat()
        plan_string = f"{total_footprint}{timestamp}"
        plan_id = hashlib.sha256(plan_string.encode()).hexdigest()[:16]
    
    # Sort categories by footprint (highest first)
    sorted_categories = sorted(category_breakdown, key=lambda x: x.footprint, reverse=True)
    
    # Get task templates
    templates = generate_task_templates()
    
    # Generate 3-5 tasks
    tasks = []
    task_count = 0
    max_tasks = 5
    
    for cat_data in sorted_categories:
        if task_count >= max_tasks:
            break
        
        category = cat_data.category
        if category not in templates:
            continue
        
        # Select a template for this category
        import random
        template = random.choice(templates[category])
        
        # Format task text
        count = template["count"]
        plural = "s" if count > 1 else ""
        task_text = template["text"].format(count=count, plural=plural)
        
        # Calculate estimated savings based on category footprint
        base_savings = template["base_savings"]
        # Scale savings based on category's contribution
        footprint_ratio = cat_data.footprint / total_footprint if total_footprint > 0 else 0
        estimated_savings = round(base_savings * (1 + footprint_ratio), 2)
        
        tasks.append({
            "task_id": f"task-{task_count + 1}",
            "category": category,
            "text": task_text,
            "status": "pending",
            "estimated_savings": estimated_savings
        })
        
        task_count += 1
    
    # Add general task if footprint is high
    if total_footprint > 1000 and task_count < max_tasks:
        tasks.append({
            "task_id": f"task-{task_count + 1}",
            "category": "General",
            "text": "Review your spending patterns and identify 3 areas for improvement",
            "status": "pending",
            "estimated_savings": round(total_footprint * 0.05, 2)
        })
    
    # Create plan
    plan = {
        "plan_id": plan_id,
        "created_at": datetime.now().isoformat(),
        "total_footprint": total_footprint,
        "tasks": tasks,
        "completed_tasks": 0,
        "total_tasks": len(tasks)
    }
    
    # Save plan
    plans = load_plans()
    # Remove old plan with same ID if exists
    plans = [p for p in plans if p.get("plan_id") != plan_id]
    plans.append(plan)
    save_plans(plans)
    
    return plan


def update_task_status(plan_id: str, task_id: str, status: str) -> Optional[Dict]:
    """
    Update task status in a plan
    
    Args:
        plan_id: Plan ID
        task_id: Task ID
        status: New status (pending, done, snoozed, skipped)
        
    Returns:
        Updated plan or None if not found
    """
    plans = load_plans()
    
    for plan in plans:
        if plan.get("plan_id") == plan_id:
            for task in plan.get("tasks", []):
                if task.get("task_id") == task_id:
                    task["status"] = status
                    
                    # Update completed count
                    completed = sum(1 for t in plan["tasks"] if t.get("status") == "done")
                    plan["completed_tasks"] = completed
                    
                    save_plans(plans)
                    return plan
    
    return None


def get_plan(plan_id: str) -> Optional[Dict]:
    """Get plan by ID"""
    plans = load_plans()
    for plan in plans:
        if plan.get("plan_id") == plan_id:
            return plan
    return None


def learn_from_history(plan_id: str) -> Dict:
    """
    Analyze completion history and return learning insights
    
    Args:
        plan_id: Plan ID to analyze
        
    Returns:
        Dictionary with learning insights
    """
    plan = get_plan(plan_id)
    if not plan:
        return {"message": "Plan not found"}
    
    tasks = plan.get("tasks", [])
    completed = [t for t in tasks if t.get("status") == "done"]
    skipped = [t for t in tasks if t.get("status") == "skipped"]
    
    # Calculate completion rate
    completion_rate = len(completed) / len(tasks) if tasks else 0
    
    # Find most/least completed categories
    category_completion = {}
    for task in tasks:
        cat = task.get("category")
        if cat not in category_completion:
            category_completion[cat] = {"completed": 0, "total": 0}
        category_completion[cat]["total"] += 1
        if task.get("status") == "done":
            category_completion[cat]["completed"] += 1
    
    # Calculate total estimated savings
    total_savings = sum(t.get("estimated_savings", 0) for t in completed)
    
    return {
        "completion_rate": round(completion_rate * 100, 1),
        "completed_tasks": len(completed),
        "total_tasks": len(tasks),
        "total_savings": round(total_savings, 2),
        "category_insights": category_completion
    }


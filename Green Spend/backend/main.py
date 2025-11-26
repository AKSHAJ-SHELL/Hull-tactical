"""
FastAPI Backend for GreenSpend AI
Carbon Footprint Scoring and Badge Verification API
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from typing import List

from models import (
    ScoreRequest,
    ScoreResponse,
    BadgeRequest,
    BadgeResponse,
    VerificationResponse,
    Transaction,
    CleanRequest,
    CleanResponse,
    SimulateRequest,
    SimulateResponse,
    OptimizeRequest,
    OptimizeResponse,
    PlanRequest,
    PlanResponse,
    TaskStatusUpdate
)
from scoring import calculate_footprint, generate_recommendations, calculate_percentile
from ledger import generate_hash, store_badge, get_badge
from cleaning import clean_transactions
from simulator import simulate_footprint, optimize_for_badge
from coach import generate_plan, update_task_status, get_plan, learn_from_history

app = FastAPI(title="GreenSpend AI API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "GreenSpend AI API", "status": "running"}


@app.post("/api/score", response_model=ScoreResponse)
async def score_transactions(request: ScoreRequest):
    """
    Calculate carbon footprint for a list of transactions
    
    Request body:
    - transactions: List of transaction objects (date, amount, category, description)
    
    Returns:
    - total_footprint: Total carbon footprint in kg CO₂
    - total_amount: Total transaction amount
    - category_breakdown: Breakdown by category
    - recommendations: Personalized suggestions
    """
    try:
        # Calculate footprint
        footprint_data = calculate_footprint(request.transactions)
        
        # Generate recommendations
        recommendations = generate_recommendations(footprint_data)
        
        return ScoreResponse(
            total_footprint=footprint_data["total_footprint"],
            total_amount=footprint_data["total_amount"],
            category_breakdown=footprint_data["category_breakdown"],
            recommendations=recommendations
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error calculating footprint: {str(e)}")


@app.post("/api/badge", response_model=BadgeResponse)
async def generate_badge(request: BadgeRequest):
    """
    Generate a Green Score Badge and store it in the ledger
    
    Request body:
    - total_footprint: Total carbon footprint
    - category_breakdown: List of category breakdowns
    - timestamp: Optional timestamp (defaults to current time)
    
    Returns:
    - hash: SHA256 hash of the badge
    - badge: Badge grade (A, B, or C)
    - timestamp: Timestamp of badge creation
    - verification_url: URL to verify the badge
    """
    try:
        # Calculate badge grade
        badge = calculate_percentile(request.total_footprint)
        
        # Generate timestamp
        timestamp = request.timestamp or datetime.now().isoformat()
        
        # Prepare badge data
        badge_data = {
            "badge": badge,
            "timestamp": timestamp,
            "footprint": request.total_footprint,
            "data": {
                "category_breakdown": [cat.dict() for cat in request.category_breakdown]
            }
        }
        
        # Generate hash
        hash_value = generate_hash(badge_data)
        
        # Store in ledger
        store_badge(hash_value, badge_data)
        
        # Generate verification URL
        verification_url = f"/verify/{hash_value}"
        
        return BadgeResponse(
            hash=hash_value,
            badge=badge,
            timestamp=timestamp,
            verification_url=verification_url
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error generating badge: {str(e)}")


@app.get("/api/verify/{hash}", response_model=VerificationResponse)
async def verify_badge(hash: str):
    """
    Verify a badge by its hash
    
    Path parameter:
    - hash: SHA256 hash of the badge
    
    Returns:
    - hash: The hash value
    - badge: Badge grade
    - timestamp: Timestamp of creation
    - footprint: Carbon footprint value
    - data: Additional badge data
    - verified: Whether the badge was found
    """
    badge_entry = get_badge(hash)
    
    if not badge_entry:
        raise HTTPException(status_code=404, detail="Badge not found")
    
    return VerificationResponse(
        hash=badge_entry["hash"],
        badge=badge_entry["badge"],
        timestamp=badge_entry["timestamp"],
        footprint=badge_entry["footprint"],
        data=badge_entry["data"],
        verified=True
    )


@app.post("/api/clean", response_model=CleanResponse)
async def clean_transactions_endpoint(request: CleanRequest):
    """
    Clean and categorize transactions using Smart Categorizer Agent
    
    Request body:
    - transactions: List of transaction objects
    
    Returns:
    - cleaned_transactions: List of cleaned transaction objects
    - issues: List of categorization issues found
    - fixes_applied: Number of fixes applied
    """
    try:
        cleaned_transactions, issues = clean_transactions(request.transactions)
        
        return CleanResponse(
            cleaned_transactions=cleaned_transactions,
            issues=issues,
            fixes_applied=len(issues)
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error cleaning transactions: {str(e)}")


@app.post("/api/simulate", response_model=SimulateResponse)
async def simulate_footprint_endpoint(request: SimulateRequest):
    """
    Simulate carbon footprint with category adjustments
    
    Request body:
    - category_breakdown: Current category breakdown
    - adjustments: List of adjustments (category, reduction_percent)
    
    Returns:
    - projected_footprint: Projected total footprint
    - projected_amount: Projected total amount
    - projected_breakdown: Projected category breakdown
    - projected_badge: Projected badge grade
    """
    try:
        result = simulate_footprint(
            request.category_breakdown,
            [adj.dict() for adj in request.adjustments]
        )
        
        return SimulateResponse(
            projected_footprint=result["projected_footprint"],
            projected_amount=result["projected_amount"],
            projected_breakdown=result["projected_breakdown"],
            projected_badge=result["projected_badge"]
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error simulating footprint: {str(e)}")


@app.post("/api/simulate/optimize", response_model=OptimizeResponse)
async def optimize_badge_endpoint(request: OptimizeRequest):
    """
    Auto-optimize category reductions to achieve target badge
    
    Request body:
    - category_breakdown: Current category breakdown
    - target_badge: Target badge grade (A, B, or C)
    - max_reduction_per_category: Maximum reduction percentage per category
    
    Returns:
    - suggested_adjustments: List of suggested adjustments
    - projected_footprint: Projected total footprint
    - projected_badge: Projected badge grade
    - projected_breakdown: Projected category breakdown
    - message: Optional message
    """
    try:
        result = optimize_for_badge(
            request.category_breakdown,
            request.target_badge,
            request.max_reduction_per_category
        )
        
        return OptimizeResponse(
            suggested_adjustments=[
                Adjustment(**adj) for adj in result.get("suggested_adjustments", [])
            ],
            projected_footprint=result["projected_footprint"],
            projected_badge=result["projected_badge"],
            projected_breakdown=result.get("projected_breakdown", []),
            message=result.get("message")
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error optimizing badge: {str(e)}")


@app.post("/api/coach/plan", response_model=PlanResponse)
async def generate_plan_endpoint(request: PlanRequest):
    """
    Generate a 7-day action plan using Green Coach Agent
    
    Request body:
    - total_footprint: Total carbon footprint
    - category_breakdown: List of category breakdowns
    - plan_id: Optional plan ID (for updates)
    
    Returns:
    - plan_id: Unique plan identifier
    - created_at: Timestamp
    - total_footprint: Total footprint
    - tasks: List of tasks
    - completed_tasks: Number of completed tasks
    - total_tasks: Total number of tasks
    """
    try:
        from models import Task
        
        plan = generate_plan(
            request.total_footprint,
            request.category_breakdown,
            request.plan_id
        )
        
        return PlanResponse(
            plan_id=plan["plan_id"],
            created_at=plan["created_at"],
            total_footprint=plan["total_footprint"],
            tasks=[Task(**task) for task in plan["tasks"]],
            completed_tasks=plan["completed_tasks"],
            total_tasks=plan["total_tasks"]
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error generating plan: {str(e)}")


@app.post("/api/coach/plan/{plan_id}/status")
async def update_task_status_endpoint(plan_id: str, update: TaskStatusUpdate):
    """
    Update task status in a plan
    
    Path parameter:
    - plan_id: Plan ID
    
    Request body:
    - task_id: Task ID
    - status: New status (done, snoozed, skipped)
    
    Returns:
    - Updated plan
    """
    try:
        from models import Task
        
        updated_plan = update_task_status(plan_id, update.task_id, update.status)
        
        if not updated_plan:
            raise HTTPException(status_code=404, detail="Plan or task not found")
        
        return PlanResponse(
            plan_id=updated_plan["plan_id"],
            created_at=updated_plan["created_at"],
            total_footprint=updated_plan["total_footprint"],
            tasks=[Task(**task) for task in updated_plan["tasks"]],
            completed_tasks=updated_plan["completed_tasks"],
            total_tasks=updated_plan["total_tasks"]
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error updating task status: {str(e)}")


@app.get("/api/coach/plan/{plan_id}/insights")
async def get_plan_insights(plan_id: str):
    """
    Get learning insights from plan completion history
    
    Path parameter:
    - plan_id: Plan ID
    
    Returns:
    - Completion statistics and insights
    """
    try:
        insights = learn_from_history(plan_id)
        return insights
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error getting insights: {str(e)}")


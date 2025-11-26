from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime


class Transaction(BaseModel):
    date: str
    amount: float
    category: str
    description: str


class ScoreRequest(BaseModel):
    transactions: List[Transaction]


class CategoryBreakdown(BaseModel):
    category: str
    amount: float
    footprint: float
    percentage: float


class Recommendation(BaseModel):
    category: str
    suggestion: str
    potential_savings: float


class ScoreResponse(BaseModel):
    total_footprint: float
    total_amount: float
    category_breakdown: List[CategoryBreakdown]
    recommendations: List[Recommendation]


class BadgeRequest(BaseModel):
    total_footprint: float
    category_breakdown: List[CategoryBreakdown]
    timestamp: Optional[str] = None


class BadgeResponse(BaseModel):
    hash: str
    badge: str
    timestamp: str
    verification_url: str


class VerificationResponse(BaseModel):
    hash: str
    badge: str
    timestamp: str
    footprint: float
    data: Dict
    verified: bool


class CategorizationIssue(BaseModel):
    transaction_index: int
    original_category: str
    suggested_category: str
    reason: str
    confidence: float  # 0.0 to 1.0


class CleanRequest(BaseModel):
    transactions: List[Transaction]


class CleanResponse(BaseModel):
    cleaned_transactions: List[Transaction]
    issues: List[CategorizationIssue]
    fixes_applied: int


class Adjustment(BaseModel):
    category: str
    reduction_percent: float


class SimulateRequest(BaseModel):
    category_breakdown: List[CategoryBreakdown]
    adjustments: List[Adjustment]


class SimulateResponse(BaseModel):
    projected_footprint: float
    projected_amount: float
    projected_breakdown: List[CategoryBreakdown]
    projected_badge: str


class OptimizeRequest(BaseModel):
    category_breakdown: List[CategoryBreakdown]
    target_badge: str = "A"
    max_reduction_per_category: float = 30.0


class OptimizeResponse(BaseModel):
    suggested_adjustments: List[Adjustment]
    projected_footprint: float
    projected_badge: str
    projected_breakdown: List[CategoryBreakdown]
    message: Optional[str] = None


class Task(BaseModel):
    task_id: str
    category: str
    text: str
    status: str  # pending, done, snoozed, skipped
    estimated_savings: float


class PlanRequest(BaseModel):
    total_footprint: float
    category_breakdown: List[CategoryBreakdown]
    plan_id: Optional[str] = None


class PlanResponse(BaseModel):
    plan_id: str
    created_at: str
    total_footprint: float
    tasks: List[Task]
    completed_tasks: int
    total_tasks: int


class TaskStatusUpdate(BaseModel):
    task_id: str
    status: str  # pending, done, snoozed, skipped


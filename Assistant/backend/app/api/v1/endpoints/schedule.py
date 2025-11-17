from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def get_schedule():
    """Get schedule"""
    return {"schedule": []}

@router.post("/")
async def create_schedule():
    """Create schedule item"""
    return {"schedule": "created"}

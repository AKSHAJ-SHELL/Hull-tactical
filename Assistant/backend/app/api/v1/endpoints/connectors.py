from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def get_connectors():
    """Get connectors"""
    return {"connectors": []}

@router.post("/")
async def create_connector():
    """Create connector"""
    return {"connector": "created"}

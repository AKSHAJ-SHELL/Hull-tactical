from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def get_messages():
    """Get all messages"""
    return {"messages": []}

@router.post("/")
async def create_message():
    """Create a new message"""
    return {"message": "created"}

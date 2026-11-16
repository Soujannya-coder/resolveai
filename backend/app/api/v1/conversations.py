from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def list_conversations():
    return []


@router.post("/")
async def create_conversation():
    return {"message": "Create conversation endpoint"}


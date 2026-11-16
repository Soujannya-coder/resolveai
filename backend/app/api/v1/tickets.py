from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def list_tickets():
    return []


@router.post("/")
async def create_ticket():
    return {"message": "Create ticket endpoint"}


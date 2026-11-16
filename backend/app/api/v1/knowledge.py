from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def list_knowledge_docs():
    return []


@router.post("/")
async def add_knowledge_doc():
    return {"message": "Add knowledge document endpoint"}


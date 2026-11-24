
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from app.db.session import engine
from app.api.v1.tickets import router as tickets_router
from app.api.v1.messages import router as messages_router
from app.api.v1.auth import router as auth_router

app = FastAPI(
    title="ResolveAI API",
    description="AI-powered Customer Support Platform",
    version="0.1.0",
)

# Allow the local React development server.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(
    tickets_router,
    prefix="/api/v1/tickets",
    tags=["Tickets"],
)
app.include_router(
    messages_router,
    prefix="/api/v1",
    tags=["Messages"],
)
app.include_router(
    auth_router,
    prefix="/api/v1",
    tags=["Authentication"],
)
@app.get("/")
async def root():
    return {
        "message": "Welcome to ResolveAI API",
        "status": "running",
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "resolveai-backend",
    }

@app.get("/health/database")
async def database_health():
    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }

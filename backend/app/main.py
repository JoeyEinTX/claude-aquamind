"""AquaMindAI - Main FastAPI Application"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.database import db
from app.api import system, zones, control


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager for startup and shutdown events"""
    # Startup
    print(f"[*] Starting {settings.APP_NAME}")
    print(f"[*] GPIO Mock Mode: {settings.GPIO_MOCK_MODE}")
    
    # Initialize database
    await db.initialize()
    
    yield
    
    # Shutdown
    print(f"[*] Shutting down {settings.APP_NAME}")
    await db.close()


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered irrigation controller for Raspberry Pi",
    version="0.1.0",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this to frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(system.router, prefix="/api", tags=["System"])
app.include_router(zones.router, prefix="/api", tags=["Zones"])
app.include_router(control.router, prefix="/api", tags=["Control"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": "0.1.0",
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )

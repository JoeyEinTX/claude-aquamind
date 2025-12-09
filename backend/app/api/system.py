"""System status and health check endpoints"""
from fastapi import APIRouter, Depends
from aiosqlite import Connection
from datetime import datetime

from app.core.config import settings
from app.core.database import get_db


router = APIRouter()


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "app_name": settings.APP_NAME,
        "version": "0.1.0"
    }


@router.get("/system/status")
async def system_status(db: Connection = Depends(get_db)):
    """Get overall system status"""
    # Count zones
    cursor = await db.execute("SELECT COUNT(*) as count FROM zones")
    row = await cursor.fetchone()
    zone_count = row[0] if row else 0
    
    # Count schedules
    cursor = await db.execute("SELECT COUNT(*) as count FROM schedules WHERE enabled = 1")
    row = await cursor.fetchone()
    schedule_count = row[0] if row else 0
    
    # Count today's events
    cursor = await db.execute(
        "SELECT COUNT(*) as count FROM watering_events WHERE DATE(started_at) = DATE('now')"
    )
    row = await cursor.fetchone()
    todays_events = row[0] if row else 0
    
    return {
        "status": "active",
        "gpio_mode": "mock" if settings.GPIO_MOCK_MODE else "real",
        "zones": {
            "total": zone_count,
            "active": 0  # Will be updated when we track running zones
        },
        "schedules": {
            "enabled": schedule_count
        },
        "watering": {
            "events_today": todays_events,
            "currently_running": False  # Will be updated when we implement control
        },
        "timestamp": datetime.now().isoformat()
    }

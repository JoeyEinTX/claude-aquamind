"""Manual zone control endpoints"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from aiosqlite import Connection
from pydantic import BaseModel, Field
from datetime import datetime
import asyncio
import json

from app.core.database import get_db
from app.services.gpio_controller import gpio_controller


router = APIRouter()


class StartZoneRequest(BaseModel):
    """Request to start watering a zone"""
    zone_id: int = Field(..., description="ID of the zone to water")
    duration: int = Field(..., ge=1, le=120, description="Duration in minutes")
    reason: str = Field(default="Manual start", description="Reason for starting")


class StopZoneRequest(BaseModel):
    """Request to stop watering a zone"""
    zone_id: int = Field(..., description="ID of the zone to stop")
    reason: str = Field(default="Manual stop", description="Reason for stopping")


async def get_zone_info(zone_id: int, db: Connection):
    """Helper to get zone information"""
    cursor = await db.execute(
        "SELECT id, name, gpio_pin, enabled FROM zones WHERE id = ?",
        (zone_id,)
    )
    row = await cursor.fetchone()
    if not row:
        return None
    return {
        "id": row[0],
        "name": row[1],
        "gpio_pin": row[2],
        "enabled": bool(row[3])
    }


async def log_watering_event(
    zone_id: int,
    trigger: str,
    planned_duration: int,
    started_at: datetime,
    reason: str,
    db: Connection
):
    """Log a watering event to the database"""
    await db.execute("""
        INSERT INTO watering_events (
            zone_id, schedule_id, trigger, started_at, planned_duration,
            was_skipped, skip_reason, duration_adjusted, adjustment_reason,
            weather_at_start
        ) VALUES (?, NULL, ?, ?, ?, 0, NULL, 0, ?, NULL)
    """, (zone_id, trigger, started_at.isoformat(), planned_duration, reason))
    await db.commit()
    return db.cursor.lastrowid


async def update_watering_event_end(event_id: int, ended_at: datetime, db: Connection):
    """Update watering event with end time and actual duration"""
    # Get the start time
    cursor = await db.execute(
        "SELECT started_at FROM watering_events WHERE id = ?",
        (event_id,)
    )
    row = await cursor.fetchone()
    if row:
        started_at = datetime.fromisoformat(row[0])
        actual_duration = int((ended_at - started_at).total_seconds() / 60)
        
        await db.execute("""
            UPDATE watering_events
            SET ended_at = ?, actual_duration = ?
            WHERE id = ?
        """, (ended_at.isoformat(), actual_duration, event_id))
        await db.commit()


async def auto_stop_zone(zone_id: int, gpio_pin: int, zone_name: str, duration_seconds: int, event_id: int):
    """Background task to automatically stop zone after duration"""
    await asyncio.sleep(duration_seconds)
    
    # Stop the GPIO
    gpio_controller.turn_off(gpio_pin, zone_id, zone_name)
    
    # Update event in database
    from app.core.database import db
    conn = await db.get_connection()
    try:
        await update_watering_event_end(event_id, datetime.now(), conn)
    finally:
        await conn.close()


@router.post("/control/start")
async def start_zone(
    request: StartZoneRequest,
    background_tasks: BackgroundTasks,
    db: Connection = Depends(get_db)
):
    """Start watering a zone manually"""
    # Get zone info
    zone = await get_zone_info(request.zone_id, db)
    if not zone:
        raise HTTPException(status_code=404, detail=f"Zone {request.zone_id} not found")
    
    if not zone["enabled"]:
        raise HTTPException(
            status_code=400,
            detail=f"Zone '{zone['name']}' is disabled"
        )
    
    # Check if zone is already running
    if gpio_controller.is_active(zone["gpio_pin"]):
        raise HTTPException(
            status_code=409,
            detail=f"Zone '{zone['name']}' is already running"
        )
    
    # Check if any other zone is running (safety: only one at a time)
    active_zones = gpio_controller.get_active_zones()
    if active_zones:
        raise HTTPException(
            status_code=409,
            detail="Another zone is currently running. Only one zone can run at a time."
        )
    
    # Start the GPIO
    success = gpio_controller.turn_on(zone["gpio_pin"], zone["id"], zone["name"])
    if not success:
        raise HTTPException(
            status_code=500,
            detail="Failed to start zone - GPIO controller error"
        )
    
    # Log the event
    started_at = datetime.now()
    cursor = await db.execute("""
        INSERT INTO watering_events (
            zone_id, schedule_id, trigger, started_at, planned_duration,
            was_skipped, skip_reason, duration_adjusted, adjustment_reason,
            weather_at_start
        ) VALUES (?, NULL, ?, ?, ?, 0, NULL, 0, ?, NULL)
    """, (zone["id"], "manual", started_at.isoformat(), request.duration, request.reason))
    await db.commit()
    event_id = cursor.lastrowid
    
    # Schedule auto-stop
    duration_seconds = request.duration * 60
    background_tasks.add_task(
        auto_stop_zone,
        zone["id"],
        zone["gpio_pin"],
        zone["name"],
        duration_seconds,
        event_id
    )
    
    return {
        "success": True,
        "message": f"Started watering zone '{zone['name']}' for {request.duration} minutes",
        "zone_id": zone["id"],
        "zone_name": zone["name"],
        "duration_minutes": request.duration,
        "started_at": started_at.isoformat(),
        "will_stop_at": datetime.fromtimestamp(
            started_at.timestamp() + duration_seconds
        ).isoformat(),
        "event_id": event_id
    }


@router.post("/control/stop")
async def stop_zone(request: StopZoneRequest, db: Connection = Depends(get_db)):
    """Stop watering a zone manually"""
    # Get zone info
    zone = await get_zone_info(request.zone_id, db)
    if not zone:
        raise HTTPException(status_code=404, detail=f"Zone {request.zone_id} not found")
    
    # Check if zone is running
    if not gpio_controller.is_active(zone["gpio_pin"]):
        raise HTTPException(
            status_code=400,
            detail=f"Zone '{zone['name']}' is not currently running"
        )
    
    # Stop the GPIO
    success = gpio_controller.turn_off(zone["gpio_pin"], zone["id"], zone["name"])
    if not success:
        raise HTTPException(
            status_code=500,
            detail="Failed to stop zone - GPIO controller error"
        )
    
    # Update the most recent event for this zone
    ended_at = datetime.now()
    await update_watering_event_end_by_zone(zone["id"], ended_at, request.reason, db)
    
    return {
        "success": True,
        "message": f"Stopped watering zone '{zone['name']}'",
        "zone_id": zone["id"],
        "zone_name": zone["name"],
        "stopped_at": ended_at.isoformat(),
        "reason": request.reason
    }


async def update_watering_event_end_by_zone(zone_id: int, ended_at: datetime, reason: str, db: Connection):
    """Update the most recent watering event for a zone with end time"""
    # Get the most recent event for this zone that hasn't ended
    cursor = await db.execute("""
        SELECT id, started_at FROM watering_events
        WHERE zone_id = ? AND ended_at IS NULL
        ORDER BY started_at DESC
        LIMIT 1
    """, (zone_id,))
    row = await cursor.fetchone()
    
    if row:
        event_id = row[0]
        started_at = datetime.fromisoformat(row[1])
        actual_duration = int((ended_at - started_at).total_seconds() / 60)
        
        await db.execute("""
            UPDATE watering_events
            SET ended_at = ?, actual_duration = ?, adjustment_reason = ?
            WHERE id = ?
        """, (ended_at.isoformat(), actual_duration, reason, event_id))
        await db.commit()


@router.get("/control/status")
async def get_control_status(db: Connection = Depends(get_db)):
    """Get current control status - which zones are running"""
    active_zones_pins = gpio_controller.get_active_zones()
    
    if not active_zones_pins:
        return {
            "active": False,
            "running_zones": []
        }
    
    # Get zone info for active pins
    running_zones = []
    for gpio_pin, start_time in active_zones_pins.items():
        cursor = await db.execute(
            "SELECT id, name FROM zones WHERE gpio_pin = ?",
            (gpio_pin,)
        )
        row = await cursor.fetchone()
        if row:
            running_zones.append({
                "zone_id": row[0],
                "zone_name": row[1],
                "gpio_pin": gpio_pin,
                "started_at": start_time.isoformat(),
                "running_seconds": int((datetime.now() - start_time).total_seconds())
            })
    
    return {
        "active": True,
        "running_zones": running_zones
    }


@router.post("/control/emergency-stop")
async def emergency_stop(db: Connection = Depends(get_db)):
    """Emergency stop - turn off all zones immediately"""
    active_zones_pins = gpio_controller.get_active_zones()
    
    if not active_zones_pins:
        return {
            "success": True,
            "message": "No zones were running",
            "stopped_zones": []
        }
    
    # Stop all zones
    gpio_controller.emergency_stop()
    
    # Update events in database
    stopped_zones = []
    ended_at = datetime.now()
    
    for gpio_pin in active_zones_pins.keys():
        cursor = await db.execute(
            "SELECT id, name FROM zones WHERE gpio_pin = ?",
            (gpio_pin,)
        )
        row = await cursor.fetchone()
        if row:
            zone_id, zone_name = row[0], row[1]
            await update_watering_event_end_by_zone(
                zone_id,
                ended_at,
                "Emergency stop",
                db
            )
            stopped_zones.append({
                "zone_id": zone_id,
                "zone_name": zone_name
            })
    
    return {
        "success": True,
        "message": f"Emergency stop executed - stopped {len(stopped_zones)} zone(s)",
        "stopped_zones": stopped_zones,
        "stopped_at": ended_at.isoformat()
    }

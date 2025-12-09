"""Zone management endpoints"""
from fastapi import APIRouter, Depends, HTTPException
from aiosqlite import Connection
from typing import List
import json
from datetime import datetime

from app.core.database import get_db
from app.models.zone import Zone, ZoneCreate, ZoneUpdate


router = APIRouter()


@router.get("/zones", response_model=List[Zone])
async def get_zones(db: Connection = Depends(get_db)):
    """Get all zones"""
    cursor = await db.execute("""
        SELECT id, name, plant_type, soil_type, sun_exposure, sprinkler_type,
               water_requirement, flow_rate, area, gpio_pin, enabled,
               created_at, updated_at
        FROM zones
        ORDER BY created_at DESC
    """)
    rows = await cursor.fetchall()
    
    zones = []
    for row in rows:
        zones.append({
            "id": row[0],
            "name": row[1],
            "plant_type": row[2],
            "soil_type": row[3],
            "sun_exposure": row[4],
            "sprinkler_type": row[5],
            "water_requirement": row[6],
            "flow_rate": row[7],
            "area": row[8],
            "gpio_pin": row[9],
            "enabled": bool(row[10]),
            "created_at": row[11],
            "updated_at": row[12]
        })
    
    return zones


@router.get("/zones/{zone_id}", response_model=Zone)
async def get_zone(zone_id: int, db: Connection = Depends(get_db)):
    """Get a specific zone by ID"""
    cursor = await db.execute("""
        SELECT id, name, plant_type, soil_type, sun_exposure, sprinkler_type,
               water_requirement, flow_rate, area, gpio_pin, enabled,
               created_at, updated_at
        FROM zones
        WHERE id = ?
    """, (zone_id,))
    row = await cursor.fetchone()
    
    if not row:
        raise HTTPException(status_code=404, detail=f"Zone {zone_id} not found")
    
    return {
        "id": row[0],
        "name": row[1],
        "plant_type": row[2],
        "soil_type": row[3],
        "sun_exposure": row[4],
        "sprinkler_type": row[5],
        "water_requirement": row[6],
        "flow_rate": row[7],
        "area": row[8],
        "gpio_pin": row[9],
        "enabled": bool(row[10]),
        "created_at": row[11],
        "updated_at": row[12]
    }


@router.post("/zones", response_model=Zone, status_code=201)
async def create_zone(zone: ZoneCreate, db: Connection = Depends(get_db)):
    """Create a new zone"""
    # Check if GPIO pin is already in use
    cursor = await db.execute(
        "SELECT id, name FROM zones WHERE gpio_pin = ?",
        (zone.gpio_pin,)
    )
    existing = await cursor.fetchone()
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"GPIO pin {zone.gpio_pin} is already used by zone '{existing[1]}'"
        )
    
    # Insert the new zone
    cursor = await db.execute("""
        INSERT INTO zones (
            name, plant_type, soil_type, sun_exposure, sprinkler_type,
            water_requirement, flow_rate, area, gpio_pin, enabled
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        zone.name,
        zone.plant_type,
        zone.soil_type,
        zone.sun_exposure,
        zone.sprinkler_type,
        zone.water_requirement,
        zone.flow_rate,
        zone.area,
        zone.gpio_pin,
        zone.enabled
    ))
    await db.commit()
    
    zone_id = cursor.lastrowid
    
    # Fetch the created zone
    return await get_zone(zone_id, db)


@router.put("/zones/{zone_id}", response_model=Zone)
async def update_zone(
    zone_id: int,
    zone_update: ZoneUpdate,
    db: Connection = Depends(get_db)
):
    """Update a zone"""
    # Check if zone exists
    cursor = await db.execute("SELECT id FROM zones WHERE id = ?", (zone_id,))
    if not await cursor.fetchone():
        raise HTTPException(status_code=404, detail=f"Zone {zone_id} not found")
    
    # Check if updating GPIO pin to one that's already in use
    if zone_update.gpio_pin is not None:
        cursor = await db.execute(
            "SELECT id, name FROM zones WHERE gpio_pin = ? AND id != ?",
            (zone_update.gpio_pin, zone_id)
        )
        existing = await cursor.fetchone()
        if existing:
            raise HTTPException(
                status_code=400,
                detail=f"GPIO pin {zone_update.gpio_pin} is already used by zone '{existing[1]}'"
            )
    
    # Build update query dynamically based on provided fields
    update_fields = []
    values = []
    
    for field, value in zone_update.model_dump(exclude_unset=True).items():
        update_fields.append(f"{field} = ?")
        values.append(value)
    
    if not update_fields:
        # No fields to update
        return await get_zone(zone_id, db)
    
    # Add updated_at
    update_fields.append("updated_at = ?")
    values.append(datetime.now().isoformat())
    
    values.append(zone_id)
    
    query = f"UPDATE zones SET {', '.join(update_fields)} WHERE id = ?"
    await db.execute(query, values)
    await db.commit()
    
    return await get_zone(zone_id, db)


@router.delete("/zones/{zone_id}", status_code=204)
async def delete_zone(zone_id: int, db: Connection = Depends(get_db)):
    """Delete a zone"""
    cursor = await db.execute("SELECT id FROM zones WHERE id = ?", (zone_id,))
    if not await cursor.fetchone():
        raise HTTPException(status_code=404, detail=f"Zone {zone_id} not found")
    
    await db.execute("DELETE FROM zones WHERE id = ?", (zone_id,))
    await db.commit()
    
    return None

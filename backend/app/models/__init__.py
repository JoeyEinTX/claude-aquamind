"""Pydantic models for AquaMindAI"""
from .zone import Zone, ZoneCreate, ZoneUpdate
from .schedule import Schedule, ScheduleCreate, ScheduleUpdate
from .watering_event import WateringEvent, WateringEventCreate

__all__ = [
    "Zone",
    "ZoneCreate", 
    "ZoneUpdate",
    "Schedule",
    "ScheduleCreate",
    "ScheduleUpdate",
    "WateringEvent",
    "WateringEventCreate",
]

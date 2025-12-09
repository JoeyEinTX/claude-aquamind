"""Watering event data models"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class WateringEventBase(BaseModel):
    """Base watering event model"""
    zone_id: int = Field(..., description="ID of the zone that was watered")
    schedule_id: Optional[int] = Field(None, description="ID of the schedule (null if manual)")
    trigger: str = Field(..., description="Trigger type: 'scheduled', 'manual', 'ai_recommendation'")
    planned_duration: int = Field(..., ge=1, description="Planned duration in minutes")
    was_skipped: bool = Field(False, description="Whether the watering was skipped")
    skip_reason: Optional[str] = Field(None, description="Reason for skipping")
    duration_adjusted: bool = Field(False, description="Whether duration was adjusted")
    adjustment_reason: Optional[str] = Field(None, description="Reason for adjustment")
    weather_at_start: Optional[str] = Field(None, description="JSON snapshot of weather conditions")


class WateringEventCreate(WateringEventBase):
    """Model for creating a new watering event"""
    started_at: datetime = Field(default_factory=datetime.now)


class WateringEvent(WateringEventBase):
    """Full watering event model with database fields"""
    id: int
    started_at: datetime
    ended_at: Optional[datetime] = None
    actual_duration: Optional[int] = Field(None, description="Actual duration in minutes")
    
    class Config:
        from_attributes = True

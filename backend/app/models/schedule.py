"""Schedule data models"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ScheduleBase(BaseModel):
    """Base schedule model with common fields"""
    zone_id: int = Field(..., description="ID of the zone to water")
    name: Optional[str] = Field(None, max_length=100, description="Optional name for this schedule")
    time: str = Field(..., pattern=r"^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$", description="Time in HH:MM format (24-hour)")
    days_of_week: List[int] = Field(..., description="List of days: 0=Sunday, 1=Monday, etc.")
    duration: int = Field(..., ge=1, le=120, description="Duration in minutes")
    enabled: bool = Field(True, description="Whether this schedule is enabled")
    created_by: Optional[str] = Field("user", description="Creator: 'user' or 'ai'")
    ai_reasoning: Optional[str] = Field(None, description="AI's reasoning for creating this schedule")


class ScheduleCreate(ScheduleBase):
    """Model for creating a new schedule"""
    pass


class ScheduleUpdate(BaseModel):
    """Model for updating a schedule (all fields optional)"""
    zone_id: Optional[int] = None
    name: Optional[str] = Field(None, max_length=100)
    time: Optional[str] = Field(None, pattern=r"^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$")
    days_of_week: Optional[List[int]] = None
    duration: Optional[int] = Field(None, ge=1, le=120)
    enabled: Optional[bool] = None
    created_by: Optional[str] = None
    ai_reasoning: Optional[str] = None


class Schedule(ScheduleBase):
    """Full schedule model with database fields"""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

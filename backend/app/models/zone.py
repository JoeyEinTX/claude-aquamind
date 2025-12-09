"""Zone data models"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ZoneBase(BaseModel):
    """Base zone model with common fields"""
    name: str = Field(..., min_length=1, max_length=100)
    plant_type: str = Field(..., description="Type of plants: grass, flowers, vegetables, shrubs, trees, etc.")
    soil_type: str = Field(..., description="Soil type: clay, loam, sandy")
    sun_exposure: str = Field(..., description="Sun exposure: full_sun, partial_shade, full_shade")
    sprinkler_type: str = Field(..., description="Sprinkler type: spray, drip, rotor, bubbler")
    water_requirement: str = Field(..., description="Water requirement: low, standard, high")
    flow_rate: Optional[float] = Field(None, description="Flow rate in GPM (gallons per minute)")
    area: Optional[float] = Field(None, description="Area in square feet")
    gpio_pin: int = Field(..., ge=1, le=40, description="GPIO pin number for relay control")
    enabled: bool = Field(True, description="Whether this zone is enabled")


class ZoneCreate(ZoneBase):
    """Model for creating a new zone"""
    pass


class ZoneUpdate(BaseModel):
    """Model for updating a zone (all fields optional)"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    plant_type: Optional[str] = None
    soil_type: Optional[str] = None
    sun_exposure: Optional[str] = None
    sprinkler_type: Optional[str] = None
    water_requirement: Optional[str] = None
    flow_rate: Optional[float] = None
    area: Optional[float] = None
    gpio_pin: Optional[int] = Field(None, ge=1, le=40)
    enabled: Optional[bool] = None


class Zone(ZoneBase):
    """Full zone model with database fields"""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

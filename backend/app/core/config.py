"""Configuration management for AquaMindAI"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings with environment variable support"""
    
    # App
    APP_NAME: str = "AquaMindAI"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Database
    DATABASE_URL: str = "aquamindai.db"
    
    # GPIO
    GPIO_MOCK_MODE: bool = True  # Set to False when running on Pi
    
    # Weather
    WEATHER_API_KEY: Optional[str] = None
    WEATHER_LOCATION: str = "Dallas,TX,US"
    WEATHER_CACHE_MINUTES: int = 30
    
    # AI
    AI_BACKEND: str = "anthropic"  # or "jetson"
    ANTHROPIC_API_KEY: Optional[str] = None
    JETSON_API_URL: str = "http://jetson-local:8000"
    
    # Safety
    FREEZE_TEMP_F: int = 33
    MAX_HEAT_TEMP_F: int = 105
    RAIN_SKIP_THRESHOLD_INCHES: float = 0.25
    MAX_ZONE_RUNTIME_MINUTES: int = 120  # Safety limit
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()

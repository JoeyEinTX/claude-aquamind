# AquaMindAI - Build Instructions for Cline

## Project Overview

We're building AquaMindAI from scratch - an AI-powered irrigation controller that runs on a Raspberry Pi. This is a personal project for home use that will eventually control real sprinkler systems via GPIO relays.

**Read the vision document first:** `AQUAMINDAI_VISION.md` - This defines what we're building and why.

## Tech Stack

### Backend
- **FastAPI** - Modern async Python web framework
- **Python 3.11+** - Latest stable
- **SQLite** - Simple, reliable, perfect for single-user
- **Pydantic** - Data validation and models
- **gpiozero** - GPIO control (cleaner API than RPi.GPIO)
- **httpx** - Async HTTP client for weather APIs
- **Anthropic SDK** - For AI features (with abstraction for future Jetson swap)

### Frontend
- **React 18** - Component-based UI
- **Vite** - Fast dev server and build tool
- **Tailwind CSS** - Utility-first styling
- **React Router** - Client-side routing
- **Axios** - HTTP client
- **Date-fns** - Date manipulation

### Development
- **Developing on:** ShopPC (Windows/Linux dev machine)
- **Deploying to:** Raspberry Pi 5 (later)
- **Testing GPIO:** Mock mode for dev, real mode for Pi

## Project Structure

```
aquamindai/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI app entry
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── zones.py            # Zone CRUD endpoints
│   │   │   ├── schedules.py        # Schedule management
│   │   │   ├── control.py          # Manual control (start/stop)
│   │   │   ├── weather.py          # Weather data endpoints
│   │   │   ├── ai.py               # AI chat and recommendations
│   │   │   └── system.py           # System status
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py           # Configuration management
│   │   │   ├── database.py         # Database connection
│   │   │   └── security.py         # Future auth (optional)
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── zone.py             # Zone data models
│   │   │   ├── schedule.py         # Schedule models
│   │   │   ├── watering_event.py   # Event logging models
│   │   │   └── weather.py          # Weather data models
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── gpio_controller.py  # GPIO relay control
│   │   │   ├── scheduler.py        # Smart scheduling logic
│   │   │   ├── weather_service.py  # Weather data fetching
│   │   │   ├── ai_service.py       # AI abstraction layer
│   │   │   └── decision_engine.py  # Skip/adjust logic
│   │   └── db/
│   │       ├── __init__.py
│   │       ├── schema.sql          # Database schema
│   │       └── repository.py       # Data access layer
│   ├── tests/
│   │   └── (pytest tests)
│   ├── requirements.txt
│   └── README.md
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   ├── components/
│   │   │   ├── Dashboard.jsx       # Main dashboard view
│   │   │   ├── ZoneCard.jsx        # Individual zone display
│   │   │   ├── WeatherCard.jsx     # Weather display
│   │   │   ├── ScheduleList.jsx    # Schedule management
│   │   │   ├── ChatInterface.jsx   # AI chat panel
│   │   │   └── ZoneEditor.jsx      # Zone configuration
│   │   ├── pages/
│   │   │   ├── Home.jsx
│   │   │   ├── Zones.jsx
│   │   │   ├── Schedules.jsx
│   │   │   └── Settings.jsx
│   │   ├── services/
│   │   │   └── api.js              # API client
│   │   └── styles/
│   │       └── index.css
│   ├── public/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── README.md
├── .gitignore
├── README.md
└── AQUAMINDAI_VISION.md
```

## Build Order (Ground Up)

### Phase 1: Foundation
1. **Project scaffolding** - Set up both backend and frontend with proper structure
2. **Database schema** - Design and create SQLite schema for zones, schedules, events
3. **Core models** - Pydantic models for all data types
4. **Basic API** - FastAPI app with health check endpoint

### Phase 2: Hardware Interface
5. **GPIO controller** - Mock and real implementations for relay control
6. **Manual control API** - Start/stop zones manually
7. **Event logging** - Log all watering events with timestamps

### Phase 3: Intelligence Core
8. **Weather service** - Fetch and cache weather data
9. **Decision engine** - Skip/adjust logic (rain, temperature, freeze)
10. **Scheduler service** - Background task that runs schedules with decision engine

### Phase 4: User Interface
11. **Basic frontend** - React app with routing
12. **Dashboard** - System status, zone cards, weather display
13. **Zone management** - CRUD for zones
14. **Schedule management** - CRUD for schedules
15. **Manual control UI** - Quick start buttons

### Phase 5: AI Integration
16. **AI service abstraction** - Interface for AI backends
17. **Anthropic implementation** - Chat and schedule generation
18. **Chat interface** - UI for conversing with AI
19. **AI recommendations** - Generate schedules, answer questions

### Phase 6: Polish
20. **Historical data views** - Water usage, event history
21. **Settings UI** - Global configuration
22. **Mobile optimization** - Responsive design
23. **PWA features** - Install prompt, offline support

## Key Architectural Principles

### 1. GPIO Abstraction
```python
# GPIO controller should work in two modes:
class GPIOController:
    def __init__(self, mock_mode: bool = False):
        self.mock_mode = mock_mode
        # If mock, just log actions
        # If real, use gpiozero
    
    def turn_on(self, pin: int):
        # Turn relay on
        
    def turn_off(self, pin: int):
        # Turn relay off
```

### 2. AI Service Abstraction
```python
# Start with Anthropic, swap to Jetson later
class AIService(ABC):
    @abstractmethod
    async def query(self, prompt: str, context: dict) -> str:
        pass

class AnthropicAI(AIService):
    # Uses Anthropic API
    
class JetsonAI(AIService):
    # HTTP calls to local Jetson LLM server
```

### 3. Scheduler Design
- Background task (FastAPI background tasks or APScheduler)
- Wakes up every minute
- Checks if any schedules should run NOW
- Consults decision engine before executing
- Logs everything with reasoning

### 4. Decision Engine
```python
def should_water(zone: Zone, schedule: Schedule, weather: WeatherData) -> Decision:
    """
    Returns: Decision object with (should_water: bool, reason: str, duration_adjustment: float)
    """
    # Check rain forecast
    # Check recent rain
    # Check temperature extremes
    # Check freeze conditions
    # Return decision with transparent reasoning
```

## Database Schema

```sql
-- Zones: Physical areas to water
CREATE TABLE zones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    plant_type TEXT NOT NULL,          -- grass, flowers, vegetables, etc.
    soil_type TEXT NOT NULL,           -- clay, loam, sandy
    sun_exposure TEXT NOT NULL,        -- full_sun, partial_shade, full_shade
    sprinkler_type TEXT NOT NULL,      -- spray, drip, rotor, bubbler
    water_requirement TEXT NOT NULL,   -- low, standard, high
    flow_rate REAL,                    -- GPM
    area REAL,                         -- square feet
    gpio_pin INTEGER NOT NULL,
    enabled BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Schedules: When to water
CREATE TABLE schedules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    zone_id INTEGER NOT NULL,
    name TEXT,
    time TEXT NOT NULL,                -- HH:MM format
    days_of_week TEXT NOT NULL,        -- JSON array [0,1,2,3,4,5,6]
    duration INTEGER NOT NULL,         -- minutes
    enabled BOOLEAN DEFAULT 1,
    created_by TEXT,                   -- 'user' or 'ai'
    ai_reasoning TEXT,                 -- Why AI created this
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (zone_id) REFERENCES zones (id)
);

-- Watering Events: Log of all watering
CREATE TABLE watering_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    zone_id INTEGER NOT NULL,
    schedule_id INTEGER,               -- NULL if manual
    trigger TEXT NOT NULL,             -- 'scheduled', 'manual', 'ai_recommendation'
    started_at TIMESTAMP NOT NULL,
    ended_at TIMESTAMP,
    planned_duration INTEGER,          -- minutes
    actual_duration INTEGER,           -- minutes
    was_skipped BOOLEAN DEFAULT 0,
    skip_reason TEXT,                  -- Why it was skipped
    duration_adjusted BOOLEAN DEFAULT 0,
    adjustment_reason TEXT,            -- Why duration changed
    weather_at_start TEXT,             -- JSON snapshot
    FOREIGN KEY (zone_id) REFERENCES zones (id),
    FOREIGN KEY (schedule_id) REFERENCES schedules (id)
);

-- Weather Cache: Avoid hammering APIs
CREATE TABLE weather_cache (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    location TEXT NOT NULL,
    data TEXT NOT NULL,                -- JSON weather data
    fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- System Settings
CREATE TABLE settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Configuration

`backend/app/core/config.py`:
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # App
    APP_NAME: str = "AquaMindAI"
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str = "sqlite:///./aquamindai.db"
    
    # GPIO
    GPIO_MOCK_MODE: bool = True  # False when running on Pi
    
    # Weather
    WEATHER_API_KEY: str = ""  # If using OpenWeatherMap
    WEATHER_LOCATION: str = "Dallas,TX,US"
    WEATHER_CACHE_MINUTES: int = 30
    
    # AI
    AI_BACKEND: str = "anthropic"  # or "jetson"
    ANTHROPIC_API_KEY: str = ""
    JETSON_API_URL: str = "http://jetson-local:8000"
    
    # Safety
    FREEZE_TEMP_F: int = 33
    MAX_HEAT_TEMP_F: int = 105
    RAIN_SKIP_THRESHOLD_INCHES: float = 0.25
    
    class Config:
        env_file = ".env"
```

## First Steps for Cline

### Step 1: Initialize Project
- Create the directory structure
- Set up Python virtual environment
- Create `requirements.txt` with all dependencies
- Initialize React app with Vite
- Set up Tailwind CSS
- Create `.gitignore`

### Step 2: Backend Foundation
- Implement `config.py`
- Create database schema and connection
- Implement basic FastAPI app with health check
- Create Pydantic models for Zone, Schedule, WateringEvent

### Step 3: GPIO Controller
- Implement mock GPIO controller
- Test with simple on/off calls
- Add safety checks (only one zone at a time, max runtime)

### Step 4: Basic API Routes
- Zone CRUD endpoints
- Manual control endpoints (start/stop zone)
- System status endpoint

### Step 5: Basic Frontend
- Dashboard with system status
- Zone list/create/edit
- Manual control buttons
- Connect to backend API

## Testing Strategy

- **GPIO Testing:** Always use mock mode on dev machine
- **API Testing:** Use FastAPI's built-in `/docs` for manual testing
- **Frontend Testing:** Hot reload with Vite for rapid iteration
- **Integration Testing:** Start with manual testing, add pytest later

## Deployment Notes (For Later)

- Backend runs as systemd service on Pi
- Frontend built and served as static files
- SQLite database in `/var/lib/aquamindai/`
- GPIO mock mode disabled on Pi

## Success Criteria for Phase 1

You'll know Phase 1 is done when:
- ✅ Backend API is running and accessible
- ✅ Frontend loads and shows dashboard
- ✅ You can create a zone via UI
- ✅ You can manually start/stop a zone (mock mode logs the action)
- ✅ Events are logged to database

## Notes

- **Keep it simple first** - Don't optimize prematurely
- **Mock GPIO always on dev** - Never try to access real pins on ShopPC
- **Log everything** - Every decision, every action, every reason
- **Build features in order** - Don't jump ahead to AI before core works
- **Test as you go** - Make sure each piece works before moving on

## Questions to Ask Before Starting

If anything is unclear:
1. What should the freeze protection behavior be exactly?
2. Should schedules be stored in local time or UTC?
3. Do we want authentication, or is this truly single-user?
4. Any specific weather API preference?

## Let's Build!

Start with project scaffolding and database schema. Get the foundation solid, then we'll build up from there.

Remember: The vision document shows where we're going. This document shows how we get there. Build it piece by piece, make each part work before moving on, and we'll end up with something great.

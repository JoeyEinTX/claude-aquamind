# AquaMindAI 🌱💧

An AI-powered irrigation controller that makes intelligent watering decisions for your home. Built to run on Raspberry Pi with GPIO relay control.

## Vision

AquaMindAI isn't just automated - it's *adaptive*. It learns your yard, watches the weather, and adjusts watering in real-time. See [AQUAMINDAI_VISION.md](AQUAMINDAI_VISION.md) for the complete vision.

## Current Status - Phase 1: Foundation ✅

The foundation is complete! We have:

- ✅ Complete project structure
- ✅ SQLite database with schema for zones, schedules, and watering events
- ✅ Pydantic models for data validation
- ✅ FastAPI application with health check endpoints
- ✅ Mock GPIO mode for development (no Pi required!)
- ✅ Database initialization and connection management

## Tech Stack

**Backend:**
- FastAPI - Modern async Python web framework
- SQLite - Simple, reliable database
- gpiozero - GPIO control (with mock mode for dev)
- Pydantic - Data validation

**Frontend:** (Coming in Phase 4)
- React 18 + Vite
- Tailwind CSS

## Project Structure

```
aquamindai/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app entry point
│   │   ├── api/
│   │   │   └── system.py        # Health check & system status
│   │   ├── core/
│   │   │   ├── config.py        # Configuration management
│   │   │   └── database.py      # Database connection
│   │   ├── models/
│   │   │   ├── zone.py          # Zone data models
│   │   │   ├── schedule.py      # Schedule models
│   │   │   └── watering_event.py # Event logging models
│   │   ├── services/
│   │   │   └── gpio_controller.py # GPIO relay control (mock + real)
│   │   └── db/
│   │       └── schema.sql       # Database schema
│   └── requirements.txt
├── .env.example                 # Environment configuration template
└── .gitignore
```

## Getting Started

### Prerequisites

- Python 3.11 or higher
- pip (Python package manager)

### Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd Aqua
   ```

2. **Create a virtual environment:**
   ```bash
   cd backend
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   
   Windows (PowerShell):
   ```bash
   venv\Scripts\Activate.ps1
   ```
   
   Windows (CMD):
   ```bash
   venv\Scripts\activate.bat
   ```
   
   Linux/Mac:
   ```bash
   source venv/bin/activate
   ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Create environment configuration:**
   ```bash
   cp ../.env.example ../.env
   ```
   
   The defaults are fine for development (GPIO_MOCK_MODE=true)

### Running the Backend

From the `backend` directory with your virtual environment activated:

```bash
python -m app.main
```

Or use uvicorn directly:

```bash
uvicorn app.main:app --reload
```

The server will start at `http://localhost:8000`

### Testing the API

1. **Health Check:**
   ```
   http://localhost:8000/api/health
   ```

2. **System Status:**
   ```
   http://localhost:8000/api/system/status
   ```

3. **Interactive API Documentation:**
   ```
   http://localhost:8000/docs
   ```

## Development Notes

### GPIO Mock Mode

The system is currently running in **mock mode** - perfect for development on Windows/Mac/Linux machines that don't have GPIO pins. 

When you run watering commands, you'll see logs like:
```
🔵 MOCK: Turning ON pin 17 (Zone 1: Front Lawn)
🟢 MOCK: Turning OFF pin 17 (Zone 1: Front Lawn) - ran for 15.0s
```

When deployed to a Raspberry Pi, set `GPIO_MOCK_MODE=false` in your `.env` file.

### Database

The SQLite database (`aquamindai.db`) is created automatically on first run. It includes tables for:

- **zones** - Physical watering areas with plant/soil/sprinkler info
- **schedules** - When to water each zone
- **watering_events** - Complete history of all watering activities
- **weather_cache** - Cached weather data (for future phases)
- **settings** - Global system configuration

## Next Steps - Phase 2: Hardware Interface

Coming soon:
- Manual zone control API (start/stop zones)
- Event logging for all watering activities
- Zone CRUD endpoints

## Configuration

Key settings in `.env`:

- `GPIO_MOCK_MODE=true` - Use mock GPIO (no hardware needed)
- `DATABASE_URL=aquamindai.db` - SQLite database file
- `DEBUG=true` - Enable debug mode and auto-reload
- `PORT=8000` - Server port

See `.env.example` for all available options.

## Safety Features

Built-in safety measures:
- Maximum zone runtime limit (120 minutes default)
- Only one zone can run at a time
- Emergency stop functionality
- Freeze protection temperature checks
- Temperature extremes handling

## Contributing

This is a personal project, but ideas and suggestions are welcome! See the vision document for what we're building toward.

## License

Personal use project - see project documentation for details.

---

**Status:** Phase 1 Complete ✅ | **Next:** Phase 2 - Hardware Interface

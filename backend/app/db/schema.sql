-- AquaMindAI Database Schema
-- SQLite database for zones, schedules, watering events, and weather cache

-- Zones: Physical areas to water
CREATE TABLE IF NOT EXISTS zones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    plant_type TEXT NOT NULL,          -- grass, flowers, vegetables, shrubs, trees, etc.
    soil_type TEXT NOT NULL,           -- clay, loam, sandy
    sun_exposure TEXT NOT NULL,        -- full_sun, partial_shade, full_shade
    sprinkler_type TEXT NOT NULL,      -- spray, drip, rotor, bubbler
    water_requirement TEXT NOT NULL,   -- low, standard, high
    flow_rate REAL,                    -- GPM (gallons per minute)
    area REAL,                         -- square feet
    gpio_pin INTEGER NOT NULL,         -- GPIO pin number for relay control
    enabled BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Schedules: When to water
CREATE TABLE IF NOT EXISTS schedules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    zone_id INTEGER NOT NULL,
    name TEXT,
    time TEXT NOT NULL,                -- HH:MM format (24-hour)
    days_of_week TEXT NOT NULL,        -- JSON array [0,1,2,3,4,5,6] where 0=Sunday
    duration INTEGER NOT NULL,         -- minutes
    enabled BOOLEAN DEFAULT 1,
    created_by TEXT,                   -- 'user' or 'ai'
    ai_reasoning TEXT,                 -- Why AI created this schedule
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (zone_id) REFERENCES zones (id) ON DELETE CASCADE
);

-- Watering Events: Log of all watering activities
CREATE TABLE IF NOT EXISTS watering_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    zone_id INTEGER NOT NULL,
    schedule_id INTEGER,               -- NULL if manual or AI-triggered
    trigger TEXT NOT NULL,             -- 'scheduled', 'manual', 'ai_recommendation'
    started_at TIMESTAMP NOT NULL,
    ended_at TIMESTAMP,
    planned_duration INTEGER,          -- minutes
    actual_duration INTEGER,           -- minutes (calculated from start/end)
    was_skipped BOOLEAN DEFAULT 0,
    skip_reason TEXT,                  -- Why it was skipped (e.g., "Rain forecast: 0.8 inches")
    duration_adjusted BOOLEAN DEFAULT 0,
    adjustment_reason TEXT,            -- Why duration changed (e.g., "Temperature 5°F above forecast")
    weather_at_start TEXT,             -- JSON snapshot of weather conditions
    FOREIGN KEY (zone_id) REFERENCES zones (id) ON DELETE CASCADE,
    FOREIGN KEY (schedule_id) REFERENCES schedules (id) ON DELETE SET NULL
);

-- Weather Cache: Avoid hammering weather APIs
CREATE TABLE IF NOT EXISTS weather_cache (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    location TEXT NOT NULL,
    data TEXT NOT NULL,                -- JSON weather data
    fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- System Settings: Global configuration
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for common queries
CREATE INDEX IF NOT EXISTS idx_schedules_zone_id ON schedules(zone_id);
CREATE INDEX IF NOT EXISTS idx_schedules_enabled ON schedules(enabled);
CREATE INDEX IF NOT EXISTS idx_watering_events_zone_id ON watering_events(zone_id);
CREATE INDEX IF NOT EXISTS idx_watering_events_started_at ON watering_events(started_at);
CREATE INDEX IF NOT EXISTS idx_weather_cache_location ON weather_cache(location);

-- Insert default settings
INSERT OR IGNORE INTO settings (key, value) VALUES ('watering_philosophy', 'standard');
INSERT OR IGNORE INTO settings (key, value) VALUES ('location_zip', '75390');
INSERT OR IGNORE INTO settings (key, value) VALUES ('auto_apply_ai_recommendations', 'false');

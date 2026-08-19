-- Table for persistent driver settings [cite: 88, 91, 92, 93]
CREATE TABLE IF NOT EXISTS driver_profiles (
    driver_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    base_temp_c INTEGER DEFAULT 22,
    ui_theme TEXT DEFAULT 'dark'
);

-- Table for logging safety interventions [cite: 94, 98, 99]
CREATE TABLE IF NOT EXISTS intervention_logs (
    log_id TEXT PRIMARY KEY,
    driver_id TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    trigger_agent TEXT NOT NULL,
    action_taken TEXT NOT NULL,
    FOREIGN KEY (driver_id) REFERENCES driver_profiles(driver_id)
);
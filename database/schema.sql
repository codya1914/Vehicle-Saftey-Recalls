
PRAGMA foreign_keys = ON;


-- ==============================
-- Table 1: Makes
-- ==============================

CREATE TABLE IF NOT EXISTS Makes (
    make_id INTEGER PRIMARY KEY,
    make_name TEXT NOT NULL UNIQUE
);


-- ==============================
-- Table 2: Models
-- ==============================

CREATE TABLE IF NOT EXISTS Models (
    model_id INTEGER PRIMARY KEY,
    make_id INTEGER NOT NULL,
    model_name TEXT NOT NULL,

    FOREIGN KEY (make_id)
        REFERENCES Makes(make_id),

    UNIQUE (make_id, model_name)
);


-- ==============================
-- Table 3: Vehicles
-- ==============================

CREATE TABLE IF NOT EXISTS Vehicles (
    vehicle_id INTEGER PRIMARY KEY,
    model_id INTEGER NOT NULL,
    model_year INTEGER NOT NULL,

    FOREIGN KEY (model_id)
        REFERENCES Models(model_id),

    UNIQUE (model_id, model_year)
);


-- ==============================
-- Table 4: Recalls
-- ==============================

CREATE TABLE IF NOT EXISTS Recalls (
    campaign_number TEXT PRIMARY KEY NOT NULL,
    manufacturer TEXT,
    report_date TEXT,
    summary TEXT,
    consequence TEXT,
    remedy TEXT,
    notes TEXT,

    park_it INTEGER CHECK (park_it IN (0, 1)),
    park_outside INTEGER CHECK (park_outside IN (0, 1)),
    over_the_air_update INTEGER
        CHECK (over_the_air_update IN (0, 1)),

    action_number TEXT
);


-- ==============================
-- Table 5: Components
-- ==============================

CREATE TABLE IF NOT EXISTS Components (
    component_id INTEGER PRIMARY KEY,
    component_name TEXT NOT NULL UNIQUE
);


-- ==============================
-- Table 6: Recall_Vehicles
-- ==============================

CREATE TABLE IF NOT EXISTS Recall_Vehicles (
    campaign_number TEXT NOT NULL,
    vehicle_id INTEGER NOT NULL,
    component_id INTEGER NOT NULL,

    PRIMARY KEY (
        campaign_number,
        vehicle_id,
        component_id
    ),

    FOREIGN KEY (campaign_number)
        REFERENCES Recalls(campaign_number),

    FOREIGN KEY (vehicle_id)
        REFERENCES Vehicles(vehicle_id),

    FOREIGN KEY (component_id)
        REFERENCES Components(component_id)
);


-- ==============================
-- Indexes
-- ==============================

CREATE INDEX IF NOT EXISTS idx_vehicle_year
ON Vehicles(model_year);

CREATE INDEX IF NOT EXISTS idx_recall_date
ON Recalls(report_date);

CREATE INDEX IF NOT EXISTS idx_recall_vehicle
ON Recall_Vehicles(vehicle_id);

CREATE INDEX IF NOT EXISTS idx_recall_component
ON Recall_Vehicles(component_id);

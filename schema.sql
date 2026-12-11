-- SQLite database schema (data/cars.db): one table per data source.
-- The cleaned tables are filled from the cleaned CSV files (Selenium + pandas cleaning).
-- The "_scraped" tables receive the listings collected live from the app.

CREATE TABLE IF NOT EXISTS dakar_auto (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    brand            TEXT    NOT NULL,   -- V1  brand
    model            TEXT,               -- V2  model
    year             INTEGER NOT NULL,   -- V3  year
    condition        TEXT,               -- V4  condition (Used, New)
    price            INTEGER NOT NULL,   -- V5  price in FCFA
    mileage          REAL,               -- V6  mileage (NULL if unknown)
    transmission     TEXT,               -- V7  gearbox
    fuel_type        TEXT,               -- V8  fuel type
    owner            TEXT,               -- V9  seller
    img_link         TEXT,               -- V10 image URL
    vehicle_category TEXT                -- V11 vehicle category
);

CREATE TABLE IF NOT EXISTS gaaraas (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    brand          TEXT    NOT NULL,     -- V1 brand
    model          TEXT,                 -- V2 model
    year           INTEGER NOT NULL,     -- V3 year
    price          INTEGER NOT NULL,     -- V4 price in FCFA
    mileage        REAL,                 -- V5 mileage
    gearbox_type   TEXT,                 -- V6 gearbox
    region_of_sale TEXT                  -- V7 region of sale
);

CREATE TABLE IF NOT EXISTS dakar_auto_scraped (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    brand            TEXT    NOT NULL,
    model            TEXT,
    year             INTEGER NOT NULL,
    condition        TEXT,
    price            INTEGER NOT NULL,
    mileage          REAL,
    transmission     TEXT,
    fuel_type        TEXT,
    owner            TEXT,
    img_link         TEXT,
    vehicle_category TEXT,
    scraped_at       TEXT    DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS gaaraas_scraped (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    brand          TEXT    NOT NULL,
    model          TEXT,
    year           INTEGER NOT NULL,
    price          INTEGER NOT NULL,
    mileage        REAL,
    gearbox_type   TEXT,
    region_of_sale TEXT,
    scraped_at     TEXT    DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_dakar_brand ON dakar_auto (brand);
CREATE INDEX IF NOT EXISTS idx_dakar_year  ON dakar_auto (year);
CREATE INDEX IF NOT EXISTS idx_gaaraas_brand ON gaaraas (brand);
CREATE INDEX IF NOT EXISTS idx_gaaraas_year  ON gaaraas (year);

"""Data functions: SQL database, label harmonization, outliers and Selenium scraping."""
import os
import sqlite3

import pandas as pd

DB_PATH = "data/cars.db"
SOURCES = ["Dakar-Auto", "Gaaraas"]
CLEAN_FILES = {"Dakar-Auto": "data/dakar_auto_clean.csv", "Gaaraas": "data/gaaraas_clean.csv"}
RAW_FILES = {"Dakar-Auto": "data/dakar_auto_raw.csv", "Gaaraas": "data/gaaraas_raw.csv"}
TABLES = {"Dakar-Auto": "dakar_auto", "Gaaraas": "gaaraas"}               # cleaned data
SCRAPED_TABLES = {"Dakar-Auto": "dakar_auto_scraped", "Gaaraas": "gaaraas_scraped"}  # live scraping

# Common vocabulary (English, as in the cleaned Dakar-Auto file)
TRANSLATIONS = {
    "condition": {"Occasion": "Used", "Neuf": "New"},
    "transmission": {"Manuelle": "Manual", "Automatique": "Automatic"},
    "gearbox_type": {"Manuelle": "Manual", "Automatique": "Automatic"},
    "fuel_type": {"Essence": "Petrol", "Hybrides": "Hybrid", "Hybride": "Hybrid",
                  "Hybrides rechargeables": "Plug-in hybrid", "Électrique": "Electric"},
    "vehicle_category": {"4x4s & SUV": "4x4s & SUVs", "Berlines & breaks": "Sedans & wagons",
                         "Citadines": "City cars", "Coupés & cabriolets": "Coupes & convertibles",
                         "Camion & Bus": "Trucks & buses"},
}
BRAND_FIXES = {"Mercedes": "Mercedes-Benz", "Mercedes\u2012Benz": "Mercedes-Benz", "Bmw": "BMW",
               "Gmc": "GMC", "TATA": "Tata"}


# ---------------------------------------------------------------- harmonization
def harmonize(df: pd.DataFrame) -> pd.DataFrame:
    """Aligns labels (French -> common English vocabulary) and repairs wrongly split brand names."""
    df = df.copy()
    for col, mapping in TRANSLATIONS.items():
        if col in df:
            df[col] = df[col].replace(mapping)
    if "brand" in df:
        df["brand"] = df["brand"].replace(BRAND_FIXES)
        if "model" in df:
            for first, second in (("Land", "Rover"), ("Alfa", "Romeo"), ("Aston", "Martin")):
                m = df["brand"].eq(first) & df["model"].fillna("").str.startswith(second)
                df.loc[m, "model"] = df.loc[m, "model"].str[len(second):].str.strip()
                df.loc[m, "brand"] = f"{first} {second}"
            m = df["brand"].eq("C3")                       # brand missing in the listing (“C3 unkown”)
            df.loc[m, ["brand", "model"]] = ["Citroen", "C3"]
            df["model"] = df["model"].replace({"unkown": None})
    return df


# ---------------------------------------------------------------- SQL database
SCHEMA_PATH = "schema.sql"
REQUIRED = ["brand", "year", "price"]          # NOT NULL columns of the schema


def _columns(con, table):
    return [r[1] for r in con.execute(f"PRAGMA table_info({table})") if r[1] not in ("id", "scraped_at")]


def _prepare(df: pd.DataFrame, cols) -> pd.DataFrame:
    """Keeps the schema columns and drops rows that would violate the NOT NULL constraints."""
    df = harmonize(df)
    df = df[[c for c in cols if c in df.columns]].dropna(subset=REQUIRED)
    df[["year", "price"]] = df[["year", "price"]].astype(int)
    if "mileage" in df:
        df["mileage"] = pd.to_numeric(df["mileage"], errors="coerce").astype(float)
    return df


def init_db(db_path: str = DB_PATH) -> None:
    """Creates the database from schema.sql, then loads the cleaned CSV files into empty tables.
    If a cleaned CSV is newer than the database, the cleaned tables are rebuilt."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    stale = os.path.exists(db_path) and any(
        os.path.exists(p) and os.path.getmtime(p) > os.path.getmtime(db_path) for p in CLEAN_FILES.values())
    with sqlite3.connect(db_path) as con:
        if stale:
            for table in TABLES.values():
                con.execute(f"DROP TABLE IF EXISTS {table}")
        with open(SCHEMA_PATH, encoding="utf-8") as f:
            con.executescript(f.read())
        for source, table in TABLES.items():
            empty = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] == 0
            if empty and os.path.exists(CLEAN_FILES[source]):
                df = pd.read_csv(CLEAN_FILES[source], encoding="utf-8-sig")
                _prepare(df, _columns(con, table)).to_sql(table, con, if_exists="append", index=False)
    if stale:
        os.utime(db_path)


def load_table(table: str, db_path: str = DB_PATH, keep_meta: bool = False) -> pd.DataFrame:
    """Reads a table. The technical columns (id, scraped_at) are dropped by default so that the
    dimensions shown in the app match the dataset (11 columns for Dakar-Auto, 7 for Gaaraas)."""
    if not os.path.exists(db_path):
        return pd.DataFrame()
    try:
        with sqlite3.connect(db_path) as con:
            df = pd.read_sql(f"SELECT * FROM {table}", con)
    except Exception:
        return pd.DataFrame()
    return df if keep_meta else df.drop(columns=["id", "scraped_at"], errors="ignore")


def save_table(df: pd.DataFrame, table: str, db_path: str = DB_PATH) -> int:
    """Adds live-scraped listings to the SQL table (no duplicates). Returns the number of rows added."""
    init_db(db_path)
    with sqlite3.connect(db_path) as con:
        cols = _columns(con, table)
        new = _prepare(df, cols)
        old = pd.read_sql(f"SELECT {', '.join(cols)} FROM {table}", con)
        def keys(d):                                   # text key of a listing (NULL -> empty)
            return d.astype(object).where(d.notna(), "").astype(str).agg("|".join, axis=1) if len(d) else pd.Series(dtype=str)

        new = new.drop_duplicates()
        added = new[~keys(new).isin(set(keys(old)))]
        added.to_sql(table, con, if_exists="append", index=False)
    return len(added)


def table_counts(db_path: str = DB_PATH) -> dict:
    """Number of rows in each table of the database."""
    with sqlite3.connect(db_path) as con:
        names = [r[0] for r in con.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
        return {n: con.execute(f"SELECT COUNT(*) FROM {n}").fetchone()[0] for n in names}


def run_query(sql: str, db_path: str = DB_PATH, limit: int = 1000) -> pd.DataFrame:
    """Runs a read-only SELECT query (the database is opened in “ro” mode)."""
    sql = sql.strip().rstrip(";")
    if not sql.lower().startswith(("select", "with")) or ";" in sql:
        raise ValueError("Only SELECT queries (one at a time) are allowed.")
    uri = f"file:{os.path.abspath(db_path)}?mode=ro"
    with sqlite3.connect(uri, uri=True) as con:
        return pd.read_sql(f"SELECT * FROM ({sql}) LIMIT {int(limit)}", con)


# ------------------------------------------------- outliers (dashboard)
def plausible(df: pd.DataFrame):
    """Keeps listings with realistic values for the charts. Returns (df, number_excluded)."""
    ok = pd.Series(True, index=df.index)
    if "year" in df:
        ok &= df["year"].between(1960, 2026)
    if "price" in df:
        ok &= df["price"].between(100_000, 500_000_000)
    if "mileage" in df:
        ok &= df["mileage"].isna() | df["mileage"].between(0, 1_000_000)
    return df[ok].copy(), int((~ok).sum())


# ---------------------------------------------------------------- Selenium
def get_driver():
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service

    opts = Options()
    for arg in ("--headless=new", "--no-sandbox", "--disable-dev-shm-usage", "--window-size=1920,1080"):
        opts.add_argument(arg)
    if os.path.exists("/usr/bin/chromium"):            # Streamlit Cloud (packages.txt)
        opts.binary_location = "/usr/bin/chromium"
        return webdriver.Chrome(service=Service("/usr/bin/chromedriver"), options=opts)
    return webdriver.Chrome(options=opts)


def _num(s):
    return pd.to_numeric(s, errors="coerce")


def scrape_dakar_auto(start: int, end: int, progress=None) -> pd.DataFrame:
    from selenium.webdriver.common.by import By

    driver = get_driver()
    data = []
    try:
        for i, page in enumerate(range(start, end + 1), 1):
            driver.get(f"https://dakar-auto.com/senegal/voitures-4?&page={page}")
            containers = driver.find_elements(By.CLASS_NAME, "listings-cards__list-item")
            if not containers:
                break
            for c in containers:
                try:
                    el = c.find_element(By.CSS_SELECTOR, "h2.listing-card__header__title a").text.split()
                    brand, model, year = el[0], " ".join(el[1:-1]), el[-1]
                    condition = c.find_element(By.CSS_SELECTOR, ".badge.badge-pill.badge-primary").text
                    prices = c.find_elements(By.CSS_SELECTOR, "h3.listing-card__header__price")
                    price = None
                    if prices:
                        price = prices[0].text.replace("\u202f", "").replace("\xa0", "").replace(" ", "").replace("FCFA", "")
                    mileage = transmission = fuel_type = None
                    for info in c.find_elements(By.CSS_SELECTOR, "li.listing-card__attribute"):
                        text = info.text.replace("\u202f", "").replace("\xa0", "").strip()
                        words = text.split()
                        if len(words) >= 2 and words[-1] == "km" and words[-2].isdigit():
                            mileage = words[-2]
                        elif text in ("Automatique", "Manuelle"):
                            transmission = text
                        elif text in ("Essence", "Diesel", "Électrique") or text.startswith("Hybride"):
                            fuel_type = text
                    owners = c.find_elements(By.CSS_SELECTOR, "p.time-author a")
                    owner = owners[0].text.replace("Par ", "").strip() if owners else None
                    images = c.find_elements(By.TAG_NAME, "img")
                    img_link = images[0].get_attribute("src") if images else None
                    category = " ".join(c.find_element(By.CSS_SELECTOR, ".listing-card__header__category").text.split()[:-1])
                    data.append({"brand": brand, "model": model, "year": year, "condition": condition,
                                 "price": price, "mileage": mileage, "transmission": transmission,
                                 "fuel_type": fuel_type, "owner": owner, "img_link": img_link,
                                 "vehicle_category": category})
                except Exception:
                    continue
            if progress:
                progress(i, end - start + 1, page)
    finally:
        driver.quit()
    df = pd.DataFrame(data)
    for col in ("year", "price", "mileage"):
        if col in df:
            df[col] = _num(df[col])
    return harmonize(df.drop_duplicates())


def scrape_gaaraas(start: int, end: int, progress=None) -> pd.DataFrame:
    from selenium.webdriver.common.by import By

    driver = get_driver()
    data, seen = [], set()
    try:
        for i, page in enumerate(range(start, end + 1), 1):
            driver.get(f"https://www.gaaraas.com/fr/users/dakar-auto?page={page}")
            containers = driver.find_elements(By.CSS_SELECTOR, "a.common-ad-card")
            if not containers:
                break
            new = 0
            for c in containers:
                try:
                    url = c.get_attribute("href")
                    if url in seen:
                        continue
                    seen.add(url)
                    el = c.find_element(By.CSS_SELECTOR, "div.specification-section h4").text.split()
                    year, brand, model = el[0], el[1], " ".join(el[2:])
                    prices = c.find_elements(By.CSS_SELECTOR, "span.price")
                    price = prices[0].text.replace("CFA", "").replace("\u202f", "").replace("\xa0", "").replace(" ", "") if prices else None
                    miles = c.find_elements(By.CSS_SELECTOR, "div.ad-vehicle-mileage div.value")
                    mileage = miles[0].text.replace("km", "").replace("\u202f", "").replace("\xa0", "").replace(" ", "").strip("KM") if miles else None
                    gears = c.find_elements(By.CSS_SELECTOR, "div.transmission span")
                    gearbox = gears[0].text.strip() if gears else None
                    regions = c.find_elements(By.CSS_SELECTOR, "div.location")
                    region = regions[0].text.strip() if regions else None
                    data.append({"brand": brand, "model": model, "year": year, "price": price,
                                 "mileage": mileage, "gearbox_type": gearbox, "region_of_sale": region})
                    new += 1
                except Exception:
                    continue
            if progress:
                progress(i, end - start + 1, page)
            if new == 0:      # the site repeats the last page: no more listings
                break
    finally:
        driver.quit()
    df = pd.DataFrame(data)
    for col in ("year", "price", "mileage"):
        if col in df:
            df[col] = _num(df[col])
    return harmonize(df.drop_duplicates())

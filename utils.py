"""Data functions: cleaning, SQL database and Selenium scraping (Selenium only, no BeautifulSoup)."""
import os
import re
import sqlite3

import pandas as pd

DB_PATH = "data/cars.db"
SOURCES = ["Dakar-Auto", "Gaaraas"]
CLEAN_FILES = {"Dakar-Auto": "data/dakar_auto_clean.csv", "Gaaraas": "data/gaaraas_clean.csv"}
RAW_FILES = {"Dakar-Auto": "data/dakar_auto_raw.csv", "Gaaraas": "data/gaaraas_raw.csv"}
TABLES = {"Dakar-Auto": "dakar_auto", "Gaaraas": "gaaraas"}                       # cleaned data
SCRAPED_TABLES = {"Dakar-Auto": "dakar_auto_scraped", "Gaaraas": "gaaraas_scraped"}  # live scraping

# Realistic ranges (the Dakar-Auto search filter itself goes from 1960 to 2026)
YEAR_RANGE = (1960, 2026)
PRICE_RANGE = (100_000, 500_000_000)      # FCFA
MAX_MILEAGE = 1_000_000                   # km
MIN_USED_MILEAGE = 1_000                  # a used car showing 1 km or 300 km is a placeholder


# ---------------------------------------------------------------- SQL database
def init_db(db_path: str = DB_PATH) -> None:
    """Create the SQLite database from the cleaned CSV files if the tables do not exist."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    with sqlite3.connect(db_path) as con:
        existing = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        for source, table in TABLES.items():
            if table not in existing and os.path.exists(CLEAN_FILES[source]):
                pd.read_csv(CLEAN_FILES[source], encoding="utf-8-sig").to_sql(table, con, index=False)


def load_table(table: str, db_path: str = DB_PATH) -> pd.DataFrame:
    if not os.path.exists(db_path):
        return pd.DataFrame()
    try:
        with sqlite3.connect(db_path) as con:
            return pd.read_sql(f"SELECT * FROM {table}", con)
    except Exception:
        return pd.DataFrame()


def save_table(df: pd.DataFrame, table: str, db_path: str = DB_PATH) -> None:
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    with sqlite3.connect(db_path) as con:
        df.to_sql(table, con, if_exists="replace", index=False)


# ---------------------------------------------------------------- cleaning
TWO_WORD_BRANDS = ["Land Rover", "Range Rover", "Alfa Romeo", "Aston Martin"]
BRAND_FIX = {"mercedes": "Mercedes-Benz", "mercedes-benz": "Mercedes-Benz", "bmw": "BMW", "gmc": "GMC",
             "rolls-royce": "Rolls-Royce", "ssangyong": "SsangYong", "tata": "Tata"}

TRANSLATIONS = {
    "condition": {"Occasion": "Used", "Neuf": "New"},
    "transmission": {"Manuelle": "Manual", "Automatique": "Automatic"},
    "gearbox_type": {"Manuelle": "Manual", "Automatique": "Automatic"},
    "fuel_type": {"Essence": "Petrol", "Diesel": "Diesel", "Hybrides": "Hybrid",
                  "Hybrides rechargeables": "Plug-in hybrid", "Hybride": "Hybrid",
                  "Électrique": "Electric"},
    "vehicle_category": {"4x4s & SUV": "4x4s & SUVs", "Berlines & breaks": "Sedans & wagons",
                         "Citadines": "City cars", "Coupés & cabriolets": "Coupes & convertibles",
                         "Pick-ups": "Pick-ups", "Camion & Bus": "Trucks & buses"},
}


def to_english(df: pd.DataFrame) -> pd.DataFrame:
    """Translate the French category values of the websites into English."""
    df = df.copy()
    for col, mapping in TRANSLATIONS.items():
        if col in df:
            df[col] = df[col].replace(mapping)
    return df


def split_brand(tokens):
    """Brand can be one or two words ('Land Rover', 'Alfa Romeo'). Returns (brand, model_tokens)."""
    if len(tokens) >= 2 and " ".join(tokens[:2]).title() in TWO_WORD_BRANDS:
        return " ".join(tokens[:2]), tokens[2:]
    return tokens[0], tokens[1:]


def _norm_brand(b):
    if pd.isna(b):
        return b
    b = re.sub(r"[‐‑‒–—]", "-", str(b)).strip()          # unicode dashes -> "-"
    return BRAND_FIX.get(b.lower(), b.title() if b.islower() or b.isupper() else b)


def fix_brand_model(df: pd.DataFrame) -> pd.DataFrame:
    """Repair two-word brands that were cut in two ('Land' + 'Rover Range Rover')."""
    df = df.copy()
    for full in TWO_WORD_BRANDS:
        first, second = full.split()
        m = (df["brand"].str.lower() == first.lower()) & df["model"].fillna("").str.lower().str.startswith(second.lower())
        df.loc[m, "model"] = df.loc[m, "model"].str[len(second):].str.strip()
        df.loc[m, "brand"] = full
    return df


def canonical_models(df: pd.DataFrame) -> pd.DataFrame:
    """'RAV4', 'Rav4' and 'rav4' become one spelling (the most frequent one) per brand."""
    df = df.copy()
    df["model"] = df["model"].astype("string").str.replace(r"\s+", " ", regex=True).str.strip()
    key = df["model"].str.lower().str.replace(r"[\s\-_]+", " ", regex=True)
    for _, idx in df.groupby([df["brand"], key]).groups.items():
        best = df.loc[idx, "model"].mode()
        if len(best):
            df.loc[idx, "model"] = best.iloc[0]
    return df


def _common(df: pd.DataFrame) -> pd.DataFrame:
    df = fix_brand_model(df)
    df["brand"] = df["brand"].map(_norm_brand)
    df = canonical_models(df)
    for col in ("year", "price", "mileage"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    spam = df["brand"].astype(str).str.contains(r"\.\.\.|…")        # truncated fake titles: 'Jeep... 307'
    df = df[~spam & df["year"].between(*YEAR_RANGE) & df["price"].between(*PRICE_RANGE)].copy()
    df.loc[df["mileage"] > MAX_MILEAGE, "mileage"] = float("nan")
    df["year"] = df["year"].astype(int)
    df["price"] = df["price"].astype(int)
    return df


def clean_dakar_auto(df: pd.DataFrame) -> pd.DataFrame:
    """Clean the Dakar-Auto table: types, impossible values, brand/model, duplicates, English labels."""
    df = _common(df.copy())
    df = to_english(df)
    df["owner"] = df["owner"].astype("string").str.replace(r"\s+", " ", regex=True).str.strip()
    df.loc[(df["condition"] == "Used") & (df["mileage"] < MIN_USED_MILEAGE), "mileage"] = float("nan")
    df = df.drop_duplicates(subset="ref") if "ref" in df else df.drop_duplicates()
    return df.drop(columns=["ref"], errors="ignore").reset_index(drop=True)


def clean_gaaraas(df: pd.DataFrame) -> pd.DataFrame:
    """Clean the Gaaraas table (same rules; rows without brand, year or price cannot be analysed)."""
    df = df.copy()
    # a title without a model ends up with the model in the brand column ('C3'): infer the brand
    lone = df["model"].isna() & df["brand"].notna()
    if lone.any():
        lookup = df[~lone].groupby("model")["brand"].agg(lambda s: s.mode().iloc[0])
        df.loc[lone, "model"] = df.loc[lone, "brand"]
        df.loc[lone, "brand"] = df.loc[lone, "model"].map(lookup)
    df = df.dropna(subset=["brand", "year", "price"])
    df = _common(df)
    df = to_english(df)
    df = df.drop_duplicates().reset_index(drop=True)
    return df


# ------------------------------------------------- dashboard filter (safety net)
def plausible(df: pd.DataFrame):
    """Safety net for the charts. Returns (df, number_excluded). Cleaned data should lose nothing."""
    ok = pd.Series(True, index=df.index)
    if "year" in df:
        ok &= df["year"].between(*YEAR_RANGE)
    if "price" in df:
        ok &= df["price"].between(*PRICE_RANGE)
    if "mileage" in df:
        ok &= df["mileage"].isna() | df["mileage"].between(0, MAX_MILEAGE)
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


def _txt(c, by, selector):
    """Text of the first matching element, or None (a missing field must not drop the listing)."""
    els = c.find_elements(by, selector)
    return els[0].text.strip() if els else None


def scrape_dakar_auto(start: int, end: int, progress=None, clean: bool = True, driver=None) -> pd.DataFrame:
    from selenium.webdriver.common.by import By

    own = driver is None
    driver = driver or get_driver()
    data, failed = [], 0
    try:
        for i, page in enumerate(range(start, end + 1), 1):
            driver.get(f"https://dakar-auto.com/senegal/voitures-4?&page={page}")
            containers = driver.find_elements(By.CLASS_NAME, "listings-cards__list-item")
            if not containers:
                break
            for c in containers:
                try:
                    link = c.find_element(By.CSS_SELECTOR, "h2.listing-card__header__title a")
                    tokens = link.text.split()
                    brand, rest = split_brand(tokens[:-1])
                    year = tokens[-1]
                    price = _txt(c, By.CSS_SELECTOR, "h3.listing-card__header__price")
                    if price:
                        price = re.sub(r"\D", "", price)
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
                    owner = _txt(c, By.CSS_SELECTOR, "p.time-author a")
                    images = c.find_elements(By.TAG_NAME, "img")
                    category = _txt(c, By.CSS_SELECTOR, ".listing-card__header__category")
                    data.append({
                        "brand": brand, "model": " ".join(rest), "year": year,
                        "condition": _txt(c, By.CSS_SELECTOR, ".badge.badge-pill.badge-primary"),
                        "price": price, "mileage": mileage, "transmission": transmission,
                        "fuel_type": fuel_type, "owner": owner.replace("Par ", "", 1) if owner else None,
                        "img_link": images[0].get_attribute("src") if images else None,
                        "vehicle_category": " ".join(category.split()[:-1]) if category else None,
                        "ref": link.get_attribute("href").rsplit("annonce-", 1)[-1],
                    })
                except Exception:
                    failed += 1          # counted, not hidden
            if progress:
                progress(i, end - start + 1, page)
    finally:
        if own:
            driver.quit()
    df = pd.DataFrame(data)
    df.attrs["failed_listings"] = failed
    if df.empty or not clean:
        return df.drop(columns=["ref"], errors="ignore")
    return clean_dakar_auto(df)


def scrape_gaaraas(start: int, end: int, progress=None, clean: bool = True, driver=None) -> pd.DataFrame:
    from selenium.webdriver.common.by import By

    own = driver is None
    driver = driver or get_driver()
    data, seen, failed = [], set(), 0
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
                    title = _txt(c, By.CSS_SELECTOR, "div.specification-section h4") or ""
                    tokens = title.split()
                    year = next((t for t in tokens if re.fullmatch(r"(19|20)\d{2}", t)), None)
                    tokens = [t for t in tokens if t != year]          # the year is not always first
                    if not tokens:
                        failed += 1
                        continue
                    brand, rest = split_brand(tokens)
                    price = _txt(c, By.CSS_SELECTOR, "span.price")
                    mileage = _txt(c, By.CSS_SELECTOR, "div.ad-vehicle-mileage div.value")
                    data.append({
                        "brand": brand, "model": " ".join(rest) or None, "year": year,
                        "price": re.sub(r"\D", "", price) if price else None,
                        "mileage": re.sub(r"\D", "", mileage) if mileage else None,
                        "gearbox_type": _txt(c, By.CSS_SELECTOR, "div.transmission span"),
                        "region_of_sale": _txt(c, By.CSS_SELECTOR, "div.location"),
                    })
                    new += 1
                except Exception:
                    failed += 1
            if progress:
                progress(i, end - start + 1, page)
            if new == 0:      # the site repeats the last page: no more listings
                break
    finally:
        if own:
            driver.quit()
    df = pd.DataFrame(data)
    df.attrs["failed_listings"] = failed
    if df.empty or not clean:
        return df
    return clean_gaaraas(df)

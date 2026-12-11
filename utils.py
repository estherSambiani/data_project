"""Fonctions de données : base SQL, filtre des valeurs aberrantes et scraping Selenium."""
import os
import sqlite3

import pandas as pd

DB_PATH = "data/cars.db"
SOURCES = ["Dakar-Auto", "Gaaraas"]
CLEAN_FILES = {"Dakar-Auto": "data/dakar_auto_clean.csv", "Gaaraas": "data/gaaraas_clean.csv"}
RAW_FILES = {"Dakar-Auto": "data/dakar_auto_raw.csv", "Gaaraas": "data/gaaraas_raw.csv"}
TABLES = {"Dakar-Auto": "dakar_auto", "Gaaraas": "gaaraas"}               # données nettoyées
SCRAPED_TABLES = {"Dakar-Auto": "dakar_auto_scraped", "Gaaraas": "gaaraas_scraped"}  # scraping en direct


# ---------------------------------------------------------------- base SQL
def init_db(db_path: str = DB_PATH) -> None:
    """Crée la base SQLite à partir des CSV nettoyés si les tables n'existent pas."""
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


# ------------------------------------------------- valeurs aberrantes (dashboard)
def plausible(df: pd.DataFrame):
    """Garde les annonces aux valeurs réalistes pour les graphiques. Retourne (df, nb_exclues)."""
    ok = pd.Series(True, index=df.index)
    if "year" in df:
        ok &= df["year"].between(1980, 2026)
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
    return df.drop_duplicates()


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
            if new == 0:      # le site répète la dernière page : fin des annonces
                break
    finally:
        driver.quit()
    df = pd.DataFrame(data)
    for col in ("year", "price", "mileage"):
        if col in df:
            df[col] = _num(df[col])
    return df.drop_duplicates()

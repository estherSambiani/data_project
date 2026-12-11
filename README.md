# Auto Senegal — Final Exam Project, Data Collection

Streamlit app: Selenium scraping of Dakar-Auto and Gaaraas, SQL database (SQLite), dashboard, raw data and evaluation forms.

## Run locally
```
pip install -r requirements.txt
streamlit run app.py
```

## Deploy (Streamlit Community Cloud)
1. Push this folder to GitHub (`app.py` at the root of the repository).
2. share.streamlit.io → Create app → repository, branch `main`, file `app.py`.
3. `packages.txt` installs Chromium for Selenium.

## Data (`data/`)
- `dakar_auto_clean.csv`, `gaaraas_clean.csv`: cleaned data (feed the SQL database and the dashboard)
- `dakar_auto_raw.csv`, `gaaraas_raw.csv`: uncleaned Web Scraper exports
- The database `data/cars.db` is rebuilt automatically when the cleaned CSV files change.

## SQL database
- `schema.sql` defines the SQLite tables: `dakar_auto`, `gaaraas` (cleaned data) and `dakar_auto_scraped`, `gaaraas_scraped` (live scraping).
- `utils.init_db()` creates `data/cars.db` on first launch and fills it from the cleaned CSV files.
- The dashboard reads its data from the database; the “SQL database” page lets you run SELECT queries.
- On Streamlit Community Cloud the disk is temporary: the database is rebuilt at every restart (listings scraped live are then lost).

## Settings
In `app.py`: `KOBO_URL` and `GOOGLE_FORM_URL`.

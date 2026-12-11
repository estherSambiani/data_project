# Auto Senegal — Final Exam Project: Data Collection

Selenium scraping (no BeautifulSoup) of Dakar-Auto and Gaaraas, cleaning, SQL database (SQLite),
Streamlit dashboard, raw data download (Web Scraper extension) and evaluation forms (Kobo and Google Forms).

## Repository content
| Path | Role |
|---|---|
| `app.py` | Streamlit application (scraper, raw data, dashboard, evaluation forms) |
| `utils.py` | Selenium scrapers used by the application, cleaning functions, SQLite functions |
| `notebooks/dakar_auto_selenium.ipynb` | Selenium scraping and cleaning of Dakar-Auto (all pages) |
| `notebooks/gaaraas_selenium.ipynb` | Selenium scraping and cleaning of Gaaraas |
| `sitemaps/` | Web Scraper (no-code) sitemaps |
| `data/*_raw.csv` | Raw, uncleaned files obtained with the Web Scraper extension |
| `data/*_clean.csv` | Cleaned data (Selenium), loaded into the SQLite database by the application |

## Raw data (Web Scraper)
The files `data/*_raw.csv` are the raw exports of the Web Scraper extension, with no cleaning at all.
Because of time constraints, the no-code scraping could not be completed over all pages
(Dakar-Auto: 2,780 pages, Gaaraas: 100 pages of which only 13 contain listings): the files contain the data
actually collected. The complete data, collected with Selenium, is in `data/*_clean.csv`.

## Cleaning rules (Selenium data)
- duplicates removed (the websites move listings from one page to the next while scraping)
- year between 1960 and 2026, price between 100,000 and 500,000,000 FCFA
- mileage above 1,000,000 km, or below 1,000 km for a used car (placeholder values), treated as missing
- **no imputation**: missing values stay empty instead of being replaced by invented values
- two-word brands repaired (Land Rover, Range Rover, Alfa Romeo, Aston Martin), brand and model spelling unified
- truncated fake titles (such as "Jeep... 307 2008") removed
- French labels translated to English

## Run locally
```
pip install -r requirements.txt
streamlit run app.py
```

## Deploy (Streamlit Community Cloud)
1. Push this folder to GitHub (`app.py` at the root of the repository).
2. On share.streamlit.io choose Create app, then select the repository, branch `main` and file `app.py`.
3. Deploy. `packages.txt` installs Chromium for Selenium.

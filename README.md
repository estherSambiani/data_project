# Auto Sénégal — Examen final Data Collection

Appli Streamlit : scraping (Selenium) de Dakar-Auto et Gaaraas, base SQL (SQLite), dashboard, données brutes, formulaires d'évaluation.

## Lancer en local
```
pip install -r requirements.txt
streamlit run app.py
```

## Déployer (Streamlit Community Cloud)
1. Pousser ce dossier sur GitHub (app.py à la racine du dépôt).
2. share.streamlit.io → Create app → choisir le dépôt, la branche `main`, le fichier `app.py`.
3. Deploy. Le fichier `packages.txt` installe Chromium pour Selenium.

## À personnaliser
Dans `app.py` : `KOBO_URL` et `GOOGLE_FORM_URL`.

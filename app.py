import os

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import utils

st.set_page_config(page_title="Auto Sénégal", page_icon="🚗", layout="wide",
                   initial_sidebar_state="collapsed")

# ---------------------------------------------------------------- À PERSONNALISER
KOBO_URL = "https://ee.kobotoolbox.org/..."                          # ton formulaire Kobo
GOOGLE_FORM_URL = "https://docs.google.com/forms/d/e/.../viewform"   # ton Google Form
MAX_PAGES_PER_RUN = 20                                               # limite pour le scraping en direct

ORANGE, ORANGE_DARK, ORANGE_SOFT, INK = "#EA580C", "#C2410C", "#FFF7ED", "#111111"
FONT = "Bricolage Grotesque"


@st.cache_resource
def setup():
    utils.init_db()
    return True


@st.cache_data(show_spinner=False)
def get_clean(source):
    return utils.load_table(utils.TABLES[source])


@st.cache_data(show_spinner=False)
def get_raw(source):
    path = utils.RAW_FILES[source]
    if not os.path.exists(path):
        return None, 0
    return pd.read_csv(path, encoding="utf-8-sig"), os.path.getsize(path) / 1024


setup()


def fmt(n):
    if n is None or pd.isna(n):
        return "—"
    return f"{int(round(n)):,}".replace(",", " ")


def is_set(url):
    return bool(url) and "..." not in url


# ---------------------------------------------------------------- Design
DOTS = f"radial-gradient(circle, {ORANGE} 2.2px, transparent 2.7px)"
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,500;12..96,700;12..96,800&display=swap');
html, body, [class*="css"], .stApp {{ font-family: '{FONT}', sans-serif; color: {INK}; }}
.stApp {{ background: #FFFFFF; }}
header[data-testid="stHeader"] {{ background: transparent; }}
#MainMenu, footer {{ visibility: hidden; }}
[data-testid="stSidebar"], [data-testid="collapsedControl"] {{ display: none; }}
.block-container {{ padding-top: 1rem; max-width: 1150px; }}
h1, h2, h3, h4, p, li, label, span {{ color: {INK}; }}
h1 {{ font-weight: 800; letter-spacing: -0.03em; }}
h2, h3 {{ font-weight: 700; letter-spacing: -0.02em; }}
/* petits points orange sous les titres */
h1::after {{ content:""; display:block; width:120px; height:10px; margin-top:10px;
  background: {DOTS} 0 50% / 14px 10px repeat-x; }}
/* menu */
.brand {{ display:flex; align-items:center; gap:10px; font-weight:800; font-size:1.25rem; letter-spacing:-0.02em; }}
.brand i {{ width:32px; height:32px; background:{ORANGE}; color:#fff; border-radius:50%;
  display:flex; align-items:center; justify-content:center; font-style:normal; }}
div[role="radiogroup"] {{ gap: 0.2rem; flex-wrap: wrap; }}
div[role="radiogroup"] label {{ padding: 0.35rem 0.85rem; border-radius: 999px; cursor: pointer; }}
div[role="radiogroup"] label > div:first-child {{ display: none; }}
div[role="radiogroup"] label p {{ font-weight: 700; font-size: 0.95rem; }}
div[role="radiogroup"] label:hover {{ background: {ORANGE_SOFT}; }}
div[role="radiogroup"] label:has(input:checked) {{ background: {ORANGE}; }}
div[role="radiogroup"] label:has(input:checked) p {{ color: #fff; }}
.navline {{ height: 10px; margin: 0.3rem 0 1.4rem; background: {DOTS} 0 50% / 14px 10px repeat-x; }}
/* boutons */
div.stButton > button, div.stDownloadButton > button,
a[data-testid="stBaseLinkButton-secondary"], a[data-testid="stBaseLinkButton-primary"] {{
  background: {ORANGE}; color: #fff; border: none; border-radius: 999px;
  padding: 0.7rem 1.5rem; font-weight: 700; min-height: 44px; }}
div.stButton > button p, div.stDownloadButton > button p, a[data-testid^="stBaseLinkButton"] p {{ color: #fff; }}
div.stButton > button:hover, div.stDownloadButton > button:hover,
a[data-testid^="stBaseLinkButton"]:hover {{ background: {ORANGE_DARK}; color: #fff; }}
/* onglets */
button[data-baseweb="tab"] p {{ font-weight: 700; }}
div[data-baseweb="tab-highlight"] {{ background: {ORANGE}; height: 3px; }}
/* accueil */
.badge {{ display:inline-block; border:1.5px solid {ORANGE}; color:{ORANGE_DARK}; font-weight:700;
  font-size:0.85rem; padding:3px 12px; border-radius:999px; margin-bottom:0.9rem; }}
.hero-title {{ font-size:3.1rem; font-weight:800; line-height:1.06; letter-spacing:-0.035em; margin:0 0 0.9rem; max-width:720px; }}
.hero-title::after {{ content:""; display:block; width:150px; height:12px; margin-top:16px;
  background: {DOTS} 0 50% / 16px 12px repeat-x; }}
.hero-sub {{ font-size:1.1rem; line-height:1.6; max-width:600px; margin:0 0 1.2rem; }}
.preview {{ border:1.5px solid {INK}; border-radius:16px; padding:1.1rem 1.3rem; background:#fff; }}
.preview b {{ font-size:1rem; }}
.bar-row {{ display:flex; align-items:center; gap:10px; margin-top:0.7rem; font-size:0.9rem; }}
.bar-row .n {{ width:84px; font-weight:600; }}
.bar-row .b {{ height:12px; background: {DOTS} 0 50% / 12px 12px repeat-x; display:block; }}
.band {{ display:flex; flex-wrap:wrap; background:{INK}; border-radius:14px; margin:1.6rem 0; }}
.band div {{ flex:1 1 150px; padding:1.1rem 1.4rem; }}
.band b {{ display:block; font-size:2rem; font-weight:800; color:#FB923C; }}
.band span {{ color:#fff; font-size:0.95rem; }}
.feat {{ border:1px solid #e5e5e5; border-top:4px solid {ORANGE}; border-radius:12px; padding:1rem; height:100%; background:#fff; }}
.feat b {{ display:block; font-size:1.05rem; margin-bottom:0.2rem; }}
.card {{ background:#fff; border:1.5px solid {INK}; border-left:6px solid {ORANGE}; border-radius:12px; padding:0.8rem 1.1rem; }}
.card b {{ font-size:1.6rem; color:{ORANGE}; display:block; line-height:1.2; }}
.foot {{ margin-top:2.5rem; padding-top:0.8rem; font-size:0.85rem; }}
.foot::before {{ content:""; display:block; height:10px; margin-bottom:0.6rem;
  background: {DOTS} 0 50% / 14px 10px repeat-x; }}
[data-testid="stDataFrame"] {{ overflow-x:auto; }}
@media (max-width: 900px) {{
  .block-container {{ padding: 0.8rem 1rem; }} .hero-title {{ font-size: 2.2rem; }}
}}
@media (max-width: 640px) {{
  .hero-title {{ font-size: 1.75rem; }} .hero-sub {{ font-size: 1rem; }} .band b {{ font-size: 1.6rem; }}
  div.stButton > button, div.stDownloadButton > button, a[data-testid^="stBaseLinkButton"] {{ width: 100%; }}
}}
</style>
""", unsafe_allow_html=True)

PAGES = ["Accueil", "Scraper", "Données brutes", "Dashboard", "Évaluer"]
if "page" not in st.session_state:
    st.session_state.page = "Accueil"


def goto(p):
    st.session_state.page = p


c_brand, c_nav = st.columns([1, 3])
c_brand.markdown('<div class="brand"><i>A</i>Auto Sénégal</div>', unsafe_allow_html=True)
page = c_nav.radio("Navigation", PAGES, key="page", horizontal=True, label_visibility="collapsed")
st.markdown('<div class="navline"></div>', unsafe_allow_html=True)


# ---------------------------------------------------------------- graphiques en points
def style(fig, h=340):
    fig.update_layout(plot_bgcolor="white", paper_bgcolor="white", font_family=FONT, font_color=INK,
                      margin=dict(l=0, r=10, t=44, b=0), height=h, title_font_size=15,
                      separators=", ", showlegend=False)
    fig.update_xaxes(gridcolor="#F1F1F1", zeroline=False)
    fig.update_yaxes(gridcolor="#F1F1F1", zeroline=False)
    return fig


def dot_chart(data, x, y, title, hover="%{y} : %{x:,.0f}", xlabel=None):
    """Graphique en points (sucette) : une tige fine et un gros point orange."""
    fig = go.Figure()
    fig.add_trace(go.Bar(x=data[x], y=data[y], orientation="h", width=0.07,
                         marker_color=ORANGE, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=data[x], y=data[y], mode="markers",
                             marker=dict(size=14, color=ORANGE, line=dict(color=INK, width=1.5)),
                             hovertemplate=hover + "<extra></extra>"))
    fig.update_layout(title=title, xaxis_title=xlabel, yaxis_title=None)
    fig.update_yaxes(autorange="reversed")
    return style(fig)


# ---------------------------------------------------------------- Accueil
if page == "Accueil":
    d, g = get_clean("Dakar-Auto"), get_clean("Gaaraas")
    total = len(d) + len(g)
    left, right = st.columns([3, 2], gap="large")
    with left:
        st.markdown("""
        <span class="badge">Dakar-Auto et Gaaraas</span>
        <div class="hero-title">Analysez le marché automobile du Sénégal</div>
        <div class="hero-sub">Collectez les annonces, téléchargez les données et explorez
        les prix, les marques et les tendances au même endroit.</div>
        """, unsafe_allow_html=True)
        b1, b2, _ = st.columns([1.2, 1.2, 1])
        b1.button("Lancer le scraping", on_click=goto, args=("Scraper",))
        b2.button("Voir le dashboard", on_click=goto, args=("Dashboard",), key="home_dash")
    with right:
        if not d.empty:
            top = d["brand"].value_counts().head(4)
            rows = "".join(
                f'<div class="bar-row"><span class="n">{b}</span>'
                f'<span class="b" style="width:{max(14, int(150 * n / top.iloc[0]))}px"></span>'
                f'<span>{fmt(n)}</span></div>' for b, n in top.items())
            st.markdown(f'<div class="preview"><b>Marques les plus présentes sur Dakar-Auto</b>{rows}</div>',
                        unsafe_allow_html=True)
    st.markdown(f"""
    <div class="band">
      <div><b>{fmt(total)}</b><span>annonces collectées</span></div>
      <div><b style="color:#fff">{d['brand'].nunique() if not d.empty else 0}</b><span>marques sur Dakar-Auto</span></div>
      <div><b>{fmt(len(d))}</b><span>annonces Dakar-Auto</span></div>
      <div><b style="color:#fff">{fmt(len(g))}</b><span>annonces Gaaraas</span></div>
    </div>""", unsafe_allow_html=True)
    feats = [("Scraper", "Collecter plusieurs pages en direct"),
             ("Données brutes", "Télécharger les fichiers non nettoyés"),
             ("Dashboard", "Explorer les données nettoyées"),
             ("Évaluer", "Répondre sur Kobo ou Google Forms")]
    for col, (t, desc) in zip(st.columns(4), feats):
        col.markdown(f'<div class="feat"><b>{t}</b>{desc}</div>', unsafe_allow_html=True)
    st.write("")
    st.markdown("Sources : [Dakar-Auto](https://dakar-auto.com/senegal/voitures-4?&page=1) "
                "et [Gaaraas](https://www.gaaraas.com/fr/users/dakar-auto?page=1)")

# ---------------------------------------------------------------- Scraper
elif page == "Scraper":
    st.title("Scraper des données")
    st.write("Choisis une source et les pages à collecter. Les annonces sont nettoyées, "
             "enregistrées dans la base SQL, puis affichées.")
    source = st.radio("Source", utils.SOURCES, horizontal=True)
    c1, c2 = st.columns(2)
    start = c1.number_input("De la page", 1, 3000, 1)
    end = c2.number_input("À la page", 1, 3000, 2)
    if end < start:
        st.warning("La dernière page doit être supérieure ou égale à la première.")
    elif end - start + 1 > MAX_PAGES_PER_RUN:
        st.warning(f"Pour la démonstration, collecte au maximum {MAX_PAGES_PER_RUN} pages à la fois.")
    elif st.button("Lancer le scraping"):
        bar = st.progress(0.0, text="Démarrage du navigateur…")

        def progress(i, n, page_no):
            bar.progress(i / n, text=f"Page {page_no} collectée ({i} sur {n})")

        try:
            scraper = utils.scrape_dakar_auto if source == "Dakar-Auto" else utils.scrape_gaaraas
            df = scraper(int(start), int(end), progress)
        except Exception as e:
            bar.empty()
            st.error("Le navigateur de collecte n'a pas pu démarrer sur ce serveur. "
                     "Les données déjà collectées restent disponibles dans le dashboard.")
            st.caption(f"Détail technique : {e}")
        else:
            bar.empty()
            if df.empty:
                st.warning("Aucune annonce sur ces pages. Essaie d'autres numéros de page.")
            else:
                utils.save_table(df, utils.SCRAPED_TABLES[source])
                st.session_state.last_scrape = (source, df)
                st.success("Données collectées et enregistrées dans la base SQL.")

    # le résultat reste affiché même après un clic sur « Télécharger »
    last = st.session_state.get("last_scrape")
    if last and last[0] == source:
        df = last[1]
        st.subheader("Dimension des données")
        st.write(f"{df.shape[0]} lignes et {df.shape[1]} colonnes")
        st.dataframe(df, width="stretch")
        st.download_button("Télécharger en CSV", df.to_csv(index=False).encode("utf-8-sig"),
                           f"{utils.SCRAPED_TABLES[source]}.csv", "text/csv", on_click="ignore")
    with st.expander("Voir la dernière collecte enregistrée, sans relancer le scraping"):
        saved = utils.load_table(utils.SCRAPED_TABLES[source])
        if saved.empty:
            st.info("Aucune collecte enregistrée pour cette source.")
        else:
            st.write(f"{saved.shape[0]} lignes et {saved.shape[1]} colonnes")
            st.dataframe(saved, width="stretch")

# ---------------------------------------------------------------- Données brutes
elif page == "Données brutes":
    st.title("Données brutes")
    st.write("Fichiers obtenus avec l'extension Web Scraper, sans aucun nettoyage.")
    cols = st.columns(2, gap="large")
    for col, source in zip(cols, utils.SOURCES):
        path = utils.RAW_FILES[source]
        with col:
            raw, size = get_raw(source)
            if raw is not None:
                st.markdown(f'<div class="feat"><b>{source}</b>{fmt(len(raw))} lignes, '
                            f'{raw.shape[1]} colonnes, {fmt(size)} Ko<br><small>Données non nettoyées</small></div>',
                            unsafe_allow_html=True)
                st.write("")
                with open(path, "rb") as f:
                    st.download_button(f"Télécharger : {source}", f.read(), file_name=os.path.basename(path),
                                       mime="text/csv", key=f"raw_{source}", on_click="ignore")
                with st.expander("Aperçu"):
                    st.dataframe(raw.head(100), width="stretch")
            else:
                st.info(f"{source} : ajoute le fichier {path} au dépôt pour activer le téléchargement.")

# ---------------------------------------------------------------- Dashboard
elif page == "Dashboard":
    st.title("Dashboard")
    source = st.radio("Source", utils.SOURCES, horizontal=True)
    df_all = get_clean(source)
    if df_all.empty:
        st.info("Pas encore de données pour cette source.")
        st.stop()
    df, excluded = utils.plausible(df_all)

    has_cond = "condition" in df.columns
    f = st.columns(3 if has_cond else 2)
    brands = ["Toutes"] + sorted(df["brand"].dropna().unique().tolist())
    brand = f[0].selectbox("Marque", brands)
    y_min, y_max = int(df["year"].min()), int(df["year"].max())
    years = f[1].slider("Année", y_min, y_max, (y_min, y_max))
    view = df[df["year"].between(*years)]
    if brand != "Toutes":
        view = view[view["brand"] == brand]
    if has_cond:
        cond = f[2].selectbox("État", ["Tous"] + sorted(df["condition"].dropna().unique().tolist()))
        if cond != "Tous":
            view = view[view["condition"] == cond]
    if view.empty:
        st.warning("Aucune annonce avec ces filtres.")
        st.stop()

    m = st.columns(4)
    for col, (val, lab) in zip(m, [
        (fmt(len(view)), "annonces"),
        (str(view["brand"].nunique()), "marques"),
        (fmt(view["price"].median()), "prix médian (FCFA)"),
        (fmt(view["mileage"].median()), "kilométrage médian (km)"),
    ]):
        col.markdown(f'<div class="card"><b>{val}</b>{lab}</div>', unsafe_allow_html=True)
    st.write("")

    tab_graph, tab_table = st.tabs(["Graphiques", "Tableau"])

    with tab_graph:
        g1, g2 = st.columns(2, gap="large")
        top = view["brand"].value_counts().head(10).reset_index()
        top.columns = ["Marque", "Annonces"]
        g1.plotly_chart(dot_chart(top, "Annonces", "Marque", "Les dix marques les plus fréquentes"),
                        width="stretch")
        by_year = view.groupby("year")["price"].median().reset_index()
        by_year["price"] = by_year["price"] / 1e6
        fig = px.line(by_year, x="year", y="price", markers=True, color_discrete_sequence=[ORANGE],
                      title="Prix médian selon l'année",
                      labels={"year": "Année", "price": "Prix médian (millions FCFA)"})
        fig.update_traces(line=dict(dash="dot", width=2), marker=dict(size=9, line=dict(color=INK, width=1)))
        g2.plotly_chart(style(fig), width="stretch")

        g3, g4 = st.columns(2, gap="large")
        if source == "Dakar-Auto":
            cat_col, cat_title = "fuel_type", "Répartition par carburant"
        else:
            cat_col, cat_title = "gearbox_type", "Répartition par boîte de vitesse"
        cats = view[cat_col].value_counts().reset_index()
        cats.columns = ["Type", "Annonces"]
        g3.plotly_chart(dot_chart(cats, "Annonces", "Type", cat_title), width="stretch")

        pts = view.dropna(subset=["mileage"])
        pts = pts[pts["mileage"] <= 500_000]
        pts = pts.sample(min(len(pts), 1500), random_state=1) if len(pts) else pts
        pts = pts.assign(price=pts["price"] / 1e6)
        fig = px.scatter(pts, x="mileage", y="price", opacity=0.6, color_discrete_sequence=[ORANGE],
                         title="Prix selon le kilométrage",
                         labels={"mileage": "Kilométrage (km)", "price": "Prix (millions FCFA)"})
        fig.update_traces(marker=dict(size=7))
        g4.plotly_chart(style(fig), width="stretch")

        g5, g6 = st.columns(2, gap="large")
        top_names = view["brand"].value_counts().head(10).index
        med = (view[view["brand"].isin(top_names)].groupby("brand")["price"].median()
               .sort_values(ascending=False).reset_index())
        med["price"] = med["price"] / 1e6
        g5.plotly_chart(dot_chart(med, "price", "brand", "Prix médian des dix marques les plus fréquentes",
                                  hover="%{y} : %{x:.1f} M FCFA", xlabel="Millions FCFA"),
                        width="stretch")
        if source == "Dakar-Auto":
            side_col, side_title = "vehicle_category", "Annonces par catégorie de véhicule"
        else:
            side_col, side_title = "region_of_sale", "Annonces par région de vente"
        side = view[side_col].value_counts().head(8).reset_index()
        side.columns = ["Type", "Annonces"]
        g6.plotly_chart(dot_chart(side, "Annonces", "Type", side_title), width="stretch")
        if excluded:
            st.caption(f"{fmt(excluded)} annonces aux valeurs impossibles (année, prix ou kilométrage) "
                       "sont exclues des graphiques.")

    with tab_table:
        show = view.drop(columns=["img_link"], errors="ignore")
        st.write(f"{fmt(len(show))} annonces correspondent aux filtres.")
        st.dataframe(show.head(1000), width="stretch", hide_index=True)
        st.download_button("Télécharger la sélection (CSV)", show.to_csv(index=False).encode("utf-8-sig"),
                           f"{source.lower()}_selection.csv", "text/csv", on_click="ignore")

# ---------------------------------------------------------------- Évaluer
else:
    st.title("Donnez votre avis")
    st.write("Cinq à dix minutes suffisent. Choisis le formulaire que tu préfères.")
    c1, c2 = st.columns(2, gap="large")
    for col, name, desc, url in ((c1, "Kobo", "Formulaire d'évaluation sur Kobo Toolbox", KOBO_URL),
                                 (c2, "Google Forms", "Formulaire d'évaluation sur Google", GOOGLE_FORM_URL)):
        with col:
            st.markdown(f'<div class="feat"><b>{name}</b>{desc}</div>', unsafe_allow_html=True)
            st.write("")
            if is_set(url):
                st.link_button(f"Ouvrir {name}", url)
            else:
                st.warning(f"Lien {name} à renseigner dans app.py.")

st.markdown('<div class="foot">Examen final · Data Collection · décembre 2026</div>', unsafe_allow_html=True)

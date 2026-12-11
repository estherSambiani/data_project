import base64
import os

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

import utils

st.set_page_config(page_title="Auto Senegal", page_icon="🚗", layout="wide",
                   initial_sidebar_state="collapsed")

# ---------------------------------------------------------------- SETTINGS
KOBO_URL = "https://ee.kobotoolbox.org/x/qjq8zsAG"                  # Kobo form
GOOGLE_FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSe8csXTP95Bks5dQAS16toQMetadv3LT2aBvbC807NjTyOe4Q/viewform"  # Google Form
MAX_PAGES_PER_RUN = 20                                               # limit for live scraping

ORANGE, ORANGE_DARK, ORANGE_SOFT, INK = "#EA580C", "#C2410C", "#FFF4E8", "#1C1917"
MUTED, LINE, PAPER = "#78716C", "#EFE7DD", "#FFFCF8"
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


@st.cache_data(show_spinner=False)
def img_b64(path):
    with open(path, "rb") as f:
        return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()


def fmt(n):
    if n is None or pd.isna(n):
        return "—"
    return f"{int(round(n)):,}"


def is_set(url):
    return bool(url) and "..." not in url


# ---------------------------------------------------------------- Design
DOTS = f"radial-gradient(circle, {ORANGE} 2px, transparent 2.5px)"
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,500;12..96,700;12..96,800&display=swap');
html, body, [class*="css"], .stApp {{ font-family: '{FONT}', sans-serif; color: {INK}; }}
.stApp {{ background: {PAPER}; }}
header[data-testid="stHeader"] {{ background: transparent; }}
#MainMenu, footer {{ visibility: hidden; }}
[data-testid="stSidebar"], [data-testid="collapsedControl"] {{ display: none; }}
.block-container {{ padding-top: 1.2rem; max-width: 1180px; }}
h1, h2, h3, h4, p, li, label, span {{ color: {INK}; }}
[data-testid="stIconMaterial"], span[class*="material"] {{ font-family: 'Material Symbols Rounded', 'Material Icons' !important; }}
h1 {{ font-weight: 800; letter-spacing: -0.035em; font-size: 2.4rem; }}
h2, h3 {{ font-weight: 700; letter-spacing: -0.02em; }}
h1::after {{ content:""; display:block; width:96px; height:8px; margin-top:10px;
  background: {DOTS} 0 50% / 14px 8px repeat-x; }}
.lead {{ color:{MUTED}; font-size:1.05rem; max-width:640px; margin:-0.2rem 0 1.4rem; }}
/* navigation bar */
.brand {{ display:flex; align-items:center; gap:10px; font-weight:800; font-size:1.2rem; letter-spacing:-0.02em; padding-top:6px; }}
.brand i {{ width:34px; height:34px; background:{ORANGE}; color:#fff; border-radius:11px;
  display:flex; align-items:center; justify-content:center; font-style:normal; box-shadow:0 4px 12px rgba(234,88,12,.35); }}
div[role="radiogroup"] {{ gap: 0.15rem; flex-wrap: wrap; background:#fff; border:1px solid {LINE};
  border-radius:999px; padding:4px; width:fit-content; margin-left:auto; }}
div[role="radiogroup"] label {{ padding: 0.35rem 1rem; border-radius: 999px; cursor: pointer; transition: background .15s; }}
div[role="radiogroup"] label > div:first-child {{ display: none; }}
div[role="radiogroup"] label p {{ font-weight: 600; font-size: 0.92rem; }}
div[role="radiogroup"] label:hover {{ background: {ORANGE_SOFT}; }}
div[role="radiogroup"] label:has(input:checked) {{ background: {ORANGE}; }}
div[role="radiogroup"] label:has(input:checked) p {{ color: #fff; }}
.navline {{ height:1px; margin:0.6rem 0 1.8rem; background:{LINE}; }}
/* buttons */
div.stButton > button, div.stDownloadButton > button,
a[data-testid="stBaseLinkButton-secondary"], a[data-testid="stBaseLinkButton-primary"] {{
  background: {ORANGE}; color: #fff; border: none; border-radius: 999px;
  padding: 0.7rem 1.6rem; font-weight: 700; min-height: 46px; box-shadow:0 6px 16px rgba(234,88,12,.25);
  transition: transform .12s, background .15s; }}
div.stButton > button p, div.stDownloadButton > button p, a[data-testid^="stBaseLinkButton"] p {{ color: #fff; }}
div.stButton > button:hover, div.stDownloadButton > button:hover,
a[data-testid^="stBaseLinkButton"]:hover {{ background: {ORANGE_DARK}; color: #fff; transform: translateY(-1px); }}
button[data-baseweb="tab"] p {{ font-weight: 700; }}
div[data-baseweb="tab-highlight"] {{ background: {ORANGE}; height: 3px; }}
/* home */
.badge {{ display:inline-block; background:{ORANGE_SOFT}; color:{ORANGE_DARK}; font-weight:700;
  font-size:0.85rem; padding:5px 14px; border-radius:999px; margin-bottom:1rem; }}
.hero-title {{ font-size:3.4rem; font-weight:800; line-height:1.04; letter-spacing:-0.04em; margin:0 0 1rem; max-width:720px; }}
.hero-title em {{ font-style:normal; color:{ORANGE}; }}
.hero-sub {{ font-size:1.12rem; line-height:1.6; max-width:560px; margin:0 0 1.4rem; color:{MUTED}; }}
.page-hero {{ position:relative; border-radius:22px; overflow:hidden; padding:2.4rem 2.2rem; margin-bottom:1.6rem;
  background-size:cover; background-position:center; min-height:170px; display:flex; flex-direction:column; justify-content:flex-end; }}
.page-hero h1 {{ color:#fff; margin:0; font-size:2.5rem; }}
.page-hero h1::after {{ background: radial-gradient(circle, #FB923C 2px, transparent 2.5px) 0 50% / 14px 8px repeat-x; }}
.page-hero p {{ color:#F5F5F4; margin:0.5rem 0 0; font-size:1.05rem; max-width:620px; }}
.steps {{ display:flex; gap:12px; flex-wrap:wrap; margin:0 0 1.6rem; }}
.steps div {{ flex:1 1 180px; background:#fff; border:1px solid {LINE}; border-radius:14px; padding:0.9rem 1.1rem; }}
.steps b {{ display:block; color:{ORANGE}; font-size:1.5rem; letter-spacing:-0.03em; }}
.steps span {{ color:{MUTED}; font-size:0.9rem; }}
.form-card {{ background:#fff; border:1px solid {LINE}; border-radius:20px; overflow:hidden;
  box-shadow:0 14px 34px -20px rgba(28,25,23,.3); }}
.form-card .top {{ height:120px; background-size:cover; background-position:center; }}
.form-card .body {{ padding:1.2rem 1.4rem 0.6rem; }}
.form-card h3 {{ margin:0 0 .3rem; }}
.form-card p {{ color:{MUTED}; margin:0 0 .4rem; font-size:.95rem; }}
.collage {{ position:relative; height:330px; margin-bottom:1rem; }}
.collage img {{ position:absolute; object-fit:cover; border-radius:18px; border:4px solid #fff;
  box-shadow:0 18px 40px -14px rgba(28,25,23,.38); }}
.collage .c1 {{ left:0; top:0; width:66%; height:200px; transform:rotate(-2deg); }}
.collage .c2 {{ right:0; top:24px; width:31%; height:200px; transform:rotate(3deg); }}
.collage .c3 {{ left:14%; bottom:0; width:46%; height:122px; transform:rotate(1.5deg); }}
.preview {{ background:#fff; border:1px solid {LINE}; border-radius:20px; padding:1.3rem 1.5rem;
  box-shadow:0 18px 40px -18px rgba(28,25,23,.22); }}
.preview b {{ font-size:1rem; }}
.bar-row {{ display:flex; align-items:center; gap:10px; margin-top:0.8rem; font-size:0.9rem; }}
.bar-row .n {{ width:92px; font-weight:600; }}
.bar-row .b {{ height:12px; background: {DOTS} 0 50% / 12px 12px repeat-x; display:block; }}
.band {{ display:flex; flex-wrap:wrap; background:{INK}; border-radius:20px; margin:2rem 0; overflow:hidden; }}
.band div {{ flex:1 1 150px; padding:1.3rem 1.5rem; }}
.band b {{ display:block; font-size:2.1rem; font-weight:800; color:#FB923C; letter-spacing:-0.03em; }}
.band span {{ color:#E7E5E4; font-size:0.95rem; }}
.feat {{ background:#fff; border:1px solid {LINE}; border-radius:16px; padding:1.1rem 1.2rem; height:100%;
  transition: box-shadow .15s, transform .15s; }}
.feat:hover {{ box-shadow:0 12px 28px -16px rgba(28,25,23,.3); transform: translateY(-2px); }}
.feat b {{ display:block; font-size:1.05rem; margin-bottom:0.25rem; }}
.feat small, .feat {{ color:{MUTED}; }}
.feat b {{ color:{INK}; }}
.feat .ic {{ display:inline-flex; width:34px; height:34px; border-radius:10px; background:{ORANGE_SOFT};
  color:{ORANGE_DARK}; align-items:center; justify-content:center; font-weight:800; margin-bottom:0.6rem; }}
.card {{ background:#fff; border:1px solid {LINE}; border-radius:16px; padding:0.9rem 1.2rem; position:relative;
  box-shadow:0 8px 22px -16px rgba(28,25,23,.25); }}
.card::before {{ content:""; position:absolute; left:0; top:16px; bottom:16px; width:4px; border-radius:0 4px 4px 0; background:{ORANGE}; }}
.card b {{ font-size:1.65rem; color:{INK}; display:block; line-height:1.2; letter-spacing:-0.03em; }}
.card span {{ color:{MUTED}; font-size:0.88rem; }}
.foot {{ margin-top:3rem; padding-top:0.8rem; font-size:0.85rem; color:{MUTED}; }}
.foot::before {{ content:""; display:block; height:8px; margin-bottom:0.7rem;
  background: {DOTS} 0 50% / 14px 8px repeat-x; opacity:.6; }}
[data-testid="stDataFrame"] {{ overflow-x:auto; border-radius:12px; }}
@media (max-width: 900px) {{
  .block-container {{ padding: 0.8rem 1rem; }} .hero-title {{ font-size: 2.4rem; }}
  div[role="radiogroup"] {{ margin-left:0; }}
}}
@media (max-width: 640px) {{
  .collage {{ height:270px; }} .collage .c1, .collage .c2 {{ height:160px; }} .collage .c3 {{ height:100px; }}
  .hero-title {{ font-size: 1.9rem; }} .hero-sub {{ font-size: 1rem; }} .band b {{ font-size: 1.7rem; }}
  div.stButton > button, div.stDownloadButton > button, a[data-testid^="stBaseLinkButton"] {{ width: 100%; }}
}}
</style>
""", unsafe_allow_html=True)

PAGES = ["Home", "Scraper", "Raw data", "Dashboard", "SQL database", "Evaluate"]
if "page" not in st.session_state:
    st.session_state.page = "Home"


def goto(p):
    st.session_state.page = p


c_brand, c_nav = st.columns([1, 3])
c_brand.markdown('<div class="brand"><i>A</i>Auto Senegal</div>', unsafe_allow_html=True)
page = c_nav.radio("Navigation", PAGES, key="page", horizontal=True, label_visibility="collapsed")
st.markdown('<div class="navline"></div>', unsafe_allow_html=True)


def page_hero(title, sub, img="assets/car_citroen.jpg"):
    """Page banner: background photo, dark orange overlay, title and subtitle."""
    bg = (f"linear-gradient(rgba(0,0,0,.35), rgba(0,0,0,.35)), "
          f"linear-gradient(100deg, rgba(20,16,14,.93) 25%, rgba(150,50,10,.72)), url('{img_b64(img)}')"
          if os.path.exists(img) else f"linear-gradient(100deg, {INK}, {ORANGE_DARK})")
    st.markdown(f'<div class="page-hero" style="background-image:{bg}"><h1>{title}</h1><p>{sub}</p></div>',
                unsafe_allow_html=True)


# ---------------------------------------------------------------- charts
def style(fig, h=340, legend=False):
    fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_family=FONT, font_color=INK,
                      margin=dict(l=0, r=10, t=44, b=0), height=h, title_font_size=15,
                      separators=".,", showlegend=legend,
                      legend=dict(orientation="h", y=-0.2, title_text=""))
    fig.update_xaxes(gridcolor="#F3EDE5", zeroline=False)
    fig.update_yaxes(gridcolor="#F3EDE5", zeroline=False)
    return fig


def dot_chart(data, x, y, title, hover="%{y} : %{x:,.0f}", xlabel=None):
    """Dot (lollipop) chart: a thin stem and a large orange dot."""
    fig = go.Figure()
    fig.add_trace(go.Bar(x=data[x], y=data[y], orientation="h", width=0.07,
                         marker_color=ORANGE, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=data[x], y=data[y], mode="markers",
                             marker=dict(size=14, color=ORANGE, line=dict(color="#fff", width=2)),
                             hovertemplate=hover + "<extra></extra>"))
    fig.update_layout(title=title, xaxis_title=xlabel, yaxis_title=None)
    fig.update_yaxes(autorange="reversed")
    return style(fig)


# ---------------------------------------------------------------- Accueil
if page == "Home":
    d, g = get_clean("Dakar-Auto"), get_clean("Gaaraas")
    total = len(d) + len(g)
    left, right = st.columns([3, 2], gap="large")
    with left:
        st.markdown("""
        <span class="badge">Dakar-Auto and Gaaraas</span>
        <div class="hero-title">The <em>Senegalese</em> car market, at a glance</div>
        <div class="hero-sub">Collect listings, download the data and explore
        prices, brands and trends in one place.</div>
        """, unsafe_allow_html=True)
        b1, b2, _ = st.columns([1.2, 1.2, 1])
        b1.button("Start scraping", on_click=goto, args=("Scraper",), key="home_scrape")
        b2.button("View the dashboard", on_click=goto, args=("Dashboard",), key="home_dash")
    with right:
        if os.path.exists("assets/car_citroen.jpg") and os.path.exists("assets/car_peugeot.jpg"):
            st.markdown(f'<div class="collage"><img class="c1" src="{img_b64("assets/car_citroen.jpg")}" alt="Citroen">'
                        f'<img class="c2" src="{img_b64("assets/car_peugeot.jpg")}" alt="Peugeot 308">'
                        + (f'<img class="c3" src="{img_b64("assets/car_hyundai.jpg")}" alt="Hyundai">'
                           if os.path.exists("assets/car_hyundai.jpg") else "") + "</div>",
                        unsafe_allow_html=True)
        if not d.empty:
            top = d["brand"].value_counts().head(4)
            rows = "".join(
                f'<div class="bar-row"><span class="n">{b}</span>'
                f'<span class="b" style="width:{max(14, int(150 * n / top.iloc[0]))}px"></span>'
                f'<span>{fmt(n)}</span></div>' for b, n in top.items())
            st.markdown(f'<div class="preview"><b>Most common brands on Dakar-Auto</b>{rows}</div>',
                        unsafe_allow_html=True)
    st.markdown(f"""
    <div class="band">
      <div><b>{fmt(total)}</b><span>cleaned listings</span></div>
      <div><b>{d['brand'].nunique() if not d.empty else 0}</b><span>brands on Dakar-Auto</span></div>
      <div><b>{fmt(len(d))}</b><span>Dakar-Auto listings</span></div>
      <div><b>{fmt(len(g))}</b><span>Gaaraas listings</span></div>
    </div>""", unsafe_allow_html=True)
    feats = [("1", "Scraper", "Collect several pages live"),
             ("2", "Raw data", "Download the uncleaned files"),
             ("3", "Dashboard", "Explore the cleaned data"),
             ("4", "Evaluate", "Answer on Kobo or Google Forms")]
    for col, (n, t, desc) in zip(st.columns(4), feats):
        col.markdown(f'<div class="feat"><span class="ic">{n}</span><b>{t}</b>{desc}</div>', unsafe_allow_html=True)
    st.write("")
    st.markdown("Sources: [Dakar-Auto](https://dakar-auto.com/senegal/voitures-4?&page=1) "
                "and [Gaaraas](https://www.gaaraas.com/fr/users/dakar-auto?page=1)")

# ---------------------------------------------------------------- Scraper
elif page == "Scraper":
    page_hero("Scrape data", "Choose a source and the pages to collect. Listings are cleaned, "
              "saved to the SQL database, then displayed.", "assets/car_peugeot.jpg")
    source = st.radio("Source", utils.SOURCES, horizontal=True)
    c1, c2 = st.columns(2)
    start = c1.number_input("From page", 1, 3000, 1)
    end = c2.number_input("To page", 1, 3000, 2)
    if end < start:
        st.warning("The last page must be greater than or equal to the first page.")
    elif end - start + 1 > MAX_PAGES_PER_RUN:
        st.warning(f"For this demo, you can collect at most {MAX_PAGES_PER_RUN} pages at a time.")
    elif st.button("Start scraping"):
        bar = st.progress(0.0, text="Starting the browser…")

        def progress(i, n, page_no):
            bar.progress(i / n, text=f"Page {page_no} collected ({i} of {n})")

        try:
            scraper = utils.scrape_dakar_auto if source == "Dakar-Auto" else utils.scrape_gaaraas
            df = scraper(int(start), int(end), progress)
        except Exception as e:
            bar.empty()
            st.error("The scraping browser could not start on this server. "
                     "Data that was already collected is still available in the dashboard.")
            st.caption(f"Technical details: {e}")
        else:
            bar.empty()
            if df.empty:
                st.warning("No listings found on these pages. Try other page numbers.")
            else:
                added = utils.save_table(df, utils.SCRAPED_TABLES[source])
                st.session_state.last_scrape = (source, df)
                st.success(f"{len(df):,} listings collected, {added:,} new ones saved "
                           f"to the SQL table “{utils.SCRAPED_TABLES[source]}”.")

    # the result stays visible even after clicking “Download”
    last = st.session_state.get("last_scrape")
    if last and last[0] == source:
        df = last[1]
        st.subheader("Data dimensions")
        st.write(f"{df.shape[0]:,} rows and {df.shape[1]} columns")
        st.dataframe(df, width="stretch")
        st.download_button("Download as CSV", df.to_csv(index=False).encode("utf-8-sig"),
                           f"{utils.SCRAPED_TABLES[source]}.csv", "text/csv", on_click="ignore")
    with st.expander("View listings already saved in the SQL database, without scraping again"):
        saved = utils.load_table(utils.SCRAPED_TABLES[source])
        if saved.empty:
            st.info("No live-scraped listings for this source yet.")
        else:
            st.write(f"{saved.shape[0]:,} rows and {saved.shape[1]} columns")
            st.dataframe(saved, width="stretch")

# ---------------------------------------------------------------- Raw data
elif page == "Raw data":
    page_hero("Raw data", "The files from the Web Scraper extension, without any cleaning.")
    cols = st.columns(2, gap="large")
    for col, source in zip(cols, utils.SOURCES):
        path = utils.RAW_FILES[source]
        with col:
            raw, size = get_raw(source)
            if raw is not None:
                st.markdown(f'<div class="feat"><b>{source}</b>{fmt(len(raw))} rows, '
                            f'{raw.shape[1]} columns, {fmt(size)} KB<br><small>Uncleaned data</small></div>',
                            unsafe_allow_html=True)
                st.write("")
                with open(path, "rb") as f:
                    st.download_button(f"Download: {source}", f.read(), file_name=os.path.basename(path),
                                       mime="text/csv", key=f"raw_{source}", on_click="ignore")
                with st.expander("Preview"):
                    st.dataframe(raw.head(100), width="stretch")
            else:
                st.info(f"{source}: add the file {path} to the repository to enable the download.")

# ---------------------------------------------------------------- Dashboard
elif page == "Dashboard":
    page_hero("Dashboard", "Filter the listings and compare prices.", "assets/car_peugeot.jpg")
    source = st.radio("Source", utils.SOURCES, horizontal=True)
    df_all = get_clean(source)
    if df_all.empty:
        st.info("No data for this source yet.")
        st.stop()
    df, excluded = utils.plausible(df_all)

    has_cond = "condition" in df.columns
    f = st.columns(3 if has_cond else 2)
    brands = ["All"] + sorted(df["brand"].dropna().unique().tolist())
    brand = f[0].selectbox("Brand", brands)
    y_min, y_max = int(df["year"].min()), int(df["year"].max())
    years = f[1].slider("Year", y_min, y_max, (y_min, y_max))
    view = df[df["year"].between(*years)]
    if brand != "All":
        view = view[view["brand"] == brand]
    if has_cond:
        cond = f[2].selectbox("Condition", ["All"] + sorted(df["condition"].dropna().unique().tolist()))
        if cond != "All":
            view = view[view["condition"] == cond]
    if view.empty:
        st.warning("No listings match these filters.")
        st.stop()

    m = st.columns(4)
    for col, (val, lab) in zip(m, [
        (fmt(len(view)), "listings"),
        (str(view["brand"].nunique()), "brands"),
        (fmt(view["price"].median()), "median price (FCFA)"),
        (fmt(view["mileage"].median()), "median mileage (km)"),
    ]):
        col.markdown(f'<div class="card"><b>{val}</b><span>{lab}</span></div>', unsafe_allow_html=True)
    st.write("")

    tab_graph, tab_table = st.tabs(["Charts", "Table"])

    with tab_graph:
        SEQ = [ORANGE, INK, "#A8A29E", "#FB923C"]
        g1, g2 = st.columns(2, gap="large")
        top = view["brand"].value_counts().head(5).reset_index()
        top.columns = ["Brand", "Listings"]
        fig = px.bar(top, x="Brand", y="Listings", title="Top 5 most frequent brands",
                     color_discrete_sequence=[ORANGE], text_auto=True)
        g1.plotly_chart(style(fig), width="stretch")

        if source == "Dakar-Auto":
            cat_col, cat_title, grp_col, grp_name = "vehicle_category", "Listings by vehicle category", "condition", "Condition"
        else:
            cat_col, cat_title, grp_col, grp_name = "gearbox_type", "Listings by gearbox type", "gearbox_type", "Gearbox"
        cats = view[cat_col].value_counts().head(6).reset_index()
        cats.columns = ["Type", "Listings"]
        fig = px.bar(cats, x="Type", y="Listings", title=cat_title, color_discrete_sequence=[INK], text_auto=True)
        g2.plotly_chart(style(fig), width="stretch")

        g3, g4 = st.columns(2, gap="large")
        by_year = (view[view["year"] >= 1990].groupby(["year", grp_col])["price"].median().reset_index())
        by_year["price"] = by_year["price"] / 1e6
        fig = px.line(by_year, x="year", y="price", color=grp_col, color_discrete_sequence=SEQ,
                      title="Median price by year",
                      labels={"year": "Year", "price": "Median price (million FCFA)", grp_col: grp_name})
        g3.plotly_chart(style(fig, legend=True), width="stretch")

        top_names = view["brand"].value_counts().head(5).index
        med = (view[view["brand"].isin(top_names)].groupby("brand")["price"].median()
               .sort_values(ascending=False).reset_index())
        med["price"] = (med["price"] / 1e6).round(1)
        fig = px.bar(med, x="brand", y="price", title="Median price of the 5 most frequent brands",
                     color_discrete_sequence=[ORANGE], text_auto=True,
                     labels={"brand": "Brand", "price": "Million FCFA"})
        g4.plotly_chart(style(fig), width="stretch")
        if excluded:
            st.caption(f"{fmt(excluded)} listings with impossible values (year, price or mileage) "
                       "are excluded from the charts.")

    with tab_table:
        show = view
        st.write(f"Dimensions: {len(show):,} rows and {show.shape[1]} columns match the filters.")
        if len(show) > 1000:
            st.caption("Only the first 1,000 rows are displayed. Download the CSV to get the full selection.")
        st.dataframe(show.head(1000), width="stretch", hide_index=True)
        st.download_button("Download the selection (CSV)", show.to_csv(index=False).encode("utf-8-sig"),
                           f"{source.lower()}_selection.csv", "text/csv", on_click="ignore")

# ---------------------------------------------------------------- Base SQL
elif page == "SQL database":
    page_hero("SQL database", "Listings are stored in a SQLite database: one table per source. "
              "Explore it with your own SELECT queries.")
    counts = utils.table_counts()
    labels = {"dakar_auto": "Dakar-Auto (cleaned)", "gaaraas": "Gaaraas (cleaned)",
              "dakar_auto_scraped": "Dakar-Auto (live scraping)", "gaaraas_scraped": "Gaaraas (live scraping)"}
    for col, (table, label) in zip(st.columns(4), labels.items()):
        col.markdown(f'<div class="card"><b>{fmt(counts.get(table, 0))}</b><span>{table}<br>{label}</span></div>',
                     unsafe_allow_html=True)
    st.write("")
    tab_q, tab_schema = st.tabs(["SQL queries", "Database schema"])

    with tab_q:
        examples = {
            "Average price by brand (Dakar-Auto)":
                "SELECT brand, COUNT(*) AS listings, ROUND(AVG(price)) AS avg_price\nFROM dakar_auto\nGROUP BY brand\nORDER BY listings DESC\nLIMIT 15",
            "Listings by vehicle category":
                "SELECT vehicle_category, COUNT(*) AS listings\nFROM dakar_auto\nGROUP BY vehicle_category\nORDER BY listings DESC",
            "Gearbox type: Dakar-Auto and Gaaraas":
                "SELECT 'Dakar-Auto' AS source, transmission AS gearbox, COUNT(*) AS listings FROM dakar_auto GROUP BY transmission\nUNION ALL\nSELECT 'Gaaraas', gearbox_type, COUNT(*) FROM gaaraas GROUP BY gearbox_type",
            "10 most expensive cars (Gaaraas)":
                "SELECT brand, model, year, price, region_of_sale\nFROM gaaraas\nORDER BY price DESC\nLIMIT 10",
            "Average price by year (Dakar-Auto)":
                "SELECT year, COUNT(*) AS listings, ROUND(AVG(price)) AS avg_price\nFROM dakar_auto\nWHERE year >= 2000\nGROUP BY year\nORDER BY year",
        }
        choice = st.selectbox("Example queries", list(examples))
        sql = st.text_area("SQL query (read-only, SELECT only)", examples[choice], height=150,
                           key=f"sql_{choice}")
        if st.button("Run query"):
            try:
                res = utils.run_query(sql)
            except Exception as e:
                st.error("The query could not be run.")
                st.caption(f"Details: {e}")
            else:
                st.write(f"{len(res):,} rows and {res.shape[1]} columns")
                st.dataframe(res, width="stretch", hide_index=True)
                st.download_button("Download the result (CSV)", res.to_csv(index=False).encode("utf-8-sig"),
                                   "sql_result.csv", "text/csv", on_click="ignore")

    with tab_schema:
        st.write("File `schema.sql`: it creates the tables on first launch, then the cleaned CSV files fill them.")
        if os.path.exists(utils.SCHEMA_PATH):
            with open(utils.SCHEMA_PATH, encoding="utf-8") as f:
                st.code(f.read(), language="sql")

# ---------------------------------------------------------------- Evaluate
else:
    page_hero("Give your feedback", "Your evaluation helps us improve Auto Senegal. "
              "Choose the form that suits you.")
    st.markdown("""
    <div class="steps">
      <div><b>5 to 10 min</b><span>needed to answer</span></div>
      <div><b>2 forms</b><span>your choice: Kobo or Google Forms</span></div>
      <div><b>Only 1 needed</b><span>no need to fill in both</span></div>
    </div>""", unsafe_allow_html=True)
    c1, c2 = st.columns(2, gap="large")
    cards = ((c1, "Kobo Toolbox", "Evaluation form hosted on KoboToolbox, mobile-friendly.",
              KOBO_URL, "assets/car_peugeot.jpg", "Open the Kobo form"),
             (c2, "Google Forms", "Evaluation form hosted on Google Forms.",
              GOOGLE_FORM_URL, "assets/car_citroen.jpg", "Open Google Forms"))
    for col, name, desc, url, img, label in cards:
        with col:
            bg = f"background-image:linear-gradient(rgba(0,0,0,.45), rgba(120,40,8,.6)), url('{img_b64(img)}')" \
                if os.path.exists(img) else f"background:{ORANGE}"
            st.markdown(f'<div class="form-card"><div class="top" style="{bg}"></div>'
                        f'<div class="body"><h3>{name}</h3><p>{desc}</p></div></div>', unsafe_allow_html=True)
            st.write("")
            if is_set(url):
                st.link_button(label, url)
            else:
                st.warning(f"Link for {name} must be set in app.py.")
    if is_set(GOOGLE_FORM_URL):
        with st.expander("Fill in the Google form directly here"):
            embed = GOOGLE_FORM_URL.split("?")[0] + "?embedded=true"
            if hasattr(st, "iframe"):          # components.iframe is removed in recent Streamlit versions
                st.iframe(embed, height=700)
            else:
                components.iframe(embed, height=700, scrolling=True)

st.markdown('<div class="foot">Auto Senegal · Final Exam Project – Data Collection · December 2026</div>', unsafe_allow_html=True)

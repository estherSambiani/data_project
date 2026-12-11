import os

import pandas as pd
import plotly.express as px
import streamlit as st

import utils

st.set_page_config(page_title="Auto Senegal", page_icon="🚗", layout="wide",
                   initial_sidebar_state="collapsed")

# ---------------------------------------------------------------- SETTINGS
KOBO_URL = "https://ee.kobotoolbox.org/x/qjq8zsAG"
GOOGLE_FORM_URL = ("https://docs.google.com/forms/d/e/"
                   "1FAIpQLSe8csXTP95Bks5dQAS16toQMetadv3LT2aBvbC807NjTyOe4Q/viewform")
MAX_PAGES_PER_RUN = 20          # limit for live scraping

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
    return f"{int(round(n)):,}"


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
/* small orange dots under titles */
h1::after {{ content:""; display:block; width:120px; height:10px; margin-top:10px;
  background: {DOTS} 0 50% / 14px 10px repeat-x; }}
/* brand + menu */
.brand {{ display:flex; align-items:center; gap:10px; font-weight:800; font-size:1.25rem;
  letter-spacing:-0.02em; min-height:48px; }}
.brand i {{ width:32px; height:32px; background:{ORANGE}; color:#fff; border-radius:50%;
  display:flex; align-items:center; justify-content:center; font-style:normal; }}
.navline {{ height: 10px; margin: 0.4rem 0 1.4rem; background: {DOTS} 0 50% / 14px 10px repeat-x; }}
/* menu buttons: large, light, easy to tap */
.st-key-nav [data-testid="stHorizontalBlock"] {{ gap: 0.5rem; flex-wrap: wrap; }}
.st-key-nav [data-testid="stColumn"] {{ min-width: 110px !important; flex: 1 1 110px !important; }}
.st-key-nav div.stButton > button {{ width: 100%; min-height: 48px; padding: 0.5rem 0.9rem;
  border-radius: 999px; font-weight: 700; cursor: pointer; transition: background .08s;
  background: #fff; color: {INK}; border: 1.5px solid #E5E5E5; }}
.st-key-nav div.stButton > button p {{ color: {INK}; font-size: 0.95rem; }}
.st-key-nav div.stButton > button:hover {{ background: {ORANGE_SOFT}; border-color: {ORANGE}; }}
.st-key-nav div.stButton > button:active {{ background: {ORANGE}; }}
.st-key-nav div.stButton > button[data-testid="stBaseButton-primary"] {{ background: {ORANGE}; border-color: {ORANGE}; }}
.st-key-nav div.stButton > button[data-testid="stBaseButton-primary"] p {{ color: #fff; }}
/* source selector (radio): big clickable pills */
div[role="radiogroup"] {{ gap: 0.5rem; flex-wrap: wrap; }}
div[role="radiogroup"] label {{ padding: 0.5rem 1.1rem; min-height: 44px; border-radius: 999px; cursor: pointer;
  border: 1.5px solid #E5E5E5; align-items: center; }}
div[role="radiogroup"] label > div:first-child {{ display: none; }}
div[role="radiogroup"] label p {{ font-weight: 700; font-size: 0.95rem; }}
div[role="radiogroup"] label:hover {{ background: {ORANGE_SOFT}; border-color: {ORANGE}; }}
div[role="radiogroup"] label:has(input:checked) {{ background: {ORANGE}; border-color: {ORANGE}; }}
div[role="radiogroup"] label:has(input:checked) p {{ color: #fff; }}
/* action buttons */
div.stButton > button[data-testid="stBaseButton-secondary"], div.stDownloadButton > button,
a[data-testid="stBaseLinkButton-secondary"], a[data-testid="stBaseLinkButton-primary"] {{
  background: {ORANGE}; color: #fff; border: none; border-radius: 999px;
  padding: 0.7rem 1.5rem; font-weight: 700; min-height: 48px; }}
div.stButton > button p, div.stDownloadButton > button p, a[data-testid^="stBaseLinkButton"] p {{ color: #fff; }}
div.stButton > button[data-testid="stBaseButton-secondary"]:hover, div.stDownloadButton > button:hover,
a[data-testid^="stBaseLinkButton"]:hover {{ background: {ORANGE_DARK}; color: #fff; }}
/* tabs */
button[data-baseweb="tab"] p {{ font-weight: 700; }}
div[data-baseweb="tab-highlight"] {{ background: {ORANGE}; height: 3px; }}
/* home */
.badge {{ display:inline-block; border:1.5px solid {ORANGE}; color:{ORANGE_DARK}; font-weight:700;
  font-size:0.85rem; padding:3px 12px; border-radius:999px; margin-bottom:0.9rem; }}
.hero-title {{ font-size:3.1rem; font-weight:800; line-height:1.06; letter-spacing:-0.035em; margin:0 0 0.9rem; max-width:720px; }}
.hero-title::after {{ content:""; display:block; width:150px; height:12px; margin-top:16px;
  background: {DOTS} 0 50% / 16px 12px repeat-x; }}
.hero-sub {{ font-size:1.1rem; line-height:1.6; max-width:600px; margin:0 0 1.2rem; }}
.tech {{ font-size:0.92rem; line-height:1.6; max-width:620px; margin:0 0 1.2rem; }}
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

PAGES = ["Home", "Scraper", "Raw data", "Dashboard", "Evaluate"]
if "page" not in st.session_state:
    st.session_state.page = "Home"


def goto(p):
    st.session_state.page = p


c_brand, c_nav = st.columns([1, 3], vertical_alignment="center")
c_brand.markdown('<div class="brand"><i>A</i>Auto Senegal</div>', unsafe_allow_html=True)
with c_nav:
    with st.container(key="nav"):
        for col, p in zip(st.columns(len(PAGES)), PAGES):
            col.button(p, key=f"nav_{p}", on_click=goto, args=(p,), width="stretch",
                       type="primary" if st.session_state.page == p else "secondary")
st.markdown('<div class="navline"></div>', unsafe_allow_html=True)
page = st.session_state.page


# ---------------------------------------------------------------- charts (simple, vertical)
def style(fig, h=360):
    fig.update_layout(plot_bgcolor="white", paper_bgcolor="white", font_family=FONT, font_color=INK,
                      margin=dict(l=0, r=10, t=48, b=0), height=h, title_font_size=16,
                      separators=".,", showlegend=False)
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="#F1F1F1", zeroline=False, rangemode="tozero")
    return fig


def bar_chart(data, x, y, title, xlabel, ylabel, decimals=0):
    """Simple vertical bar chart with the value written on top of each bar."""
    fig = px.bar(data, x=x, y=y, text=y, color_discrete_sequence=[ORANGE], title=title,
                 labels={x: xlabel, y: ylabel})
    fig.update_traces(texttemplate="%{text:,." + str(decimals) + "f}", textposition="outside",
                      cliponaxis=False, marker_line_color=INK, marker_line_width=1)
    fig.update_yaxes(range=[0, float(data[y].max()) * 1.18])
    return style(fig)


def counts(series, name, top=None):
    out = series.value_counts()
    out = out.head(top) if top else out
    out = out.reset_index()
    out.columns = [name, "Listings"]
    return out


# ---------------------------------------------------------------- Home
if page == "Home":
    d, g = get_clean("Dakar-Auto"), get_clean("Gaaraas")
    total = len(d) + len(g)
    left, right = st.columns([3, 2], gap="large")
    with left:
        st.markdown("""
        <span class="badge">Dakar-Auto and Gaaraas</span>
        <div class="hero-title">Analyze the Senegalese car market</div>
        <div class="hero-sub">Collect listings, download the data and explore
        prices, brands and trends in one place.</div>
        <div class="tech"><b>Scraping:</b> Selenium (headless Chrome browser) &nbsp;·&nbsp;
        <b>Database:</b> SQLite<br>
        <b>Python libraries:</b> streamlit, pandas, plotly, selenium, sqlite3</div>
        """, unsafe_allow_html=True)
        b1, b2, _ = st.columns([1.3, 1.3, 1])
        b1.button("Start scraping", on_click=goto, args=("Scraper",), width="stretch", key="home_scrape")
        b2.button("Open the dashboard", on_click=goto, args=("Dashboard",), width="stretch", key="home_dash")
    with right:
        if not d.empty:
            top = d["brand"].value_counts().head(4)
            rows = "".join(
                f'<div class="bar-row"><span class="n">{b}</span>'
                f'<span class="b" style="width:{max(14, int(150 * n / top.iloc[0]))}px"></span>'
                f'<span>{fmt(n)}</span></div>' for b, n in top.items())
            st.markdown(f'<div class="preview"><b>Most listed brands on Dakar-Auto</b>{rows}</div>',
                        unsafe_allow_html=True)
    st.markdown(f"""
    <div class="band">
      <div><b>{fmt(total)}</b><span>listings collected</span></div>
      <div><b style="color:#fff">{d['brand'].nunique() if not d.empty else 0}</b><span>brands on Dakar-Auto</span></div>
      <div><b>{fmt(len(d))}</b><span>Dakar-Auto listings</span></div>
      <div><b style="color:#fff">{fmt(len(g))}</b><span>Gaaraas listings</span></div>
    </div>""", unsafe_allow_html=True)
    feats = [("Scraper", "Collect several pages live with Selenium"),
             ("Raw data", "Download the uncleaned files"),
             ("Dashboard", "Explore the cleaned data"),
             ("Evaluate", "Answer on Kobo or Google Forms")]
    for col, (t, desc) in zip(st.columns(4), feats):
        col.markdown(f'<div class="feat"><b>{t}</b>{desc}</div>', unsafe_allow_html=True)
    st.write("")
    st.markdown("Sources: [Dakar-Auto](https://dakar-auto.com/senegal/voitures-4?&page=1) "
                "and [Gaaraas](https://www.gaaraas.com/fr/users/dakar-auto?page=1)")

# ---------------------------------------------------------------- Scraper
elif page == "Scraper":
    st.title("Scrape data using Selenium")
    st.write("Pages are collected live with Selenium (a headless Chrome browser). "
             "Choose a source and the pages to collect. Listings are cleaned, "
             "saved to the SQL database, then displayed.")
    source = st.radio("Source", utils.SOURCES, horizontal=True)
    c1, c2 = st.columns(2)
    start = c1.number_input("From page", 1, 3000, 1)
    end = c2.number_input("To page", 1, 3000, 2)
    if end < start:
        st.warning("The last page must be greater than or equal to the first page.")
    elif end - start + 1 > MAX_PAGES_PER_RUN:
        st.warning(f"For this demo, collect at most {MAX_PAGES_PER_RUN} pages at a time.")
    elif st.button("Start scraping", key="run_scrape"):
        bar = st.progress(0.0, text="Starting the Selenium browser…")

        def progress(i, n, page_no):
            bar.progress(i / n, text=f"Page {page_no} collected ({i} of {n})")

        try:
            scraper = utils.scrape_dakar_auto if source == "Dakar-Auto" else utils.scrape_gaaraas
            df = scraper(int(start), int(end), progress)
        except Exception as e:
            bar.empty()
            st.error("The Selenium browser could not start on this server. "
                     "Previously collected data is still available in the dashboard.")
            st.caption(f"Technical detail: {e}")
        else:
            bar.empty()
            if df.empty:
                st.warning("No listings on these pages. Try other page numbers.")
            else:
                df = utils.to_english(df)
                utils.save_table(df, utils.SCRAPED_TABLES[source])
                st.session_state.last_scrape = (source, df)
                st.success("Data collected and saved to the SQL database.")

    # the result stays visible even after clicking "Download"
    last = st.session_state.get("last_scrape")
    if last and last[0] == source:
        df = last[1]
        st.subheader("Data dimensions")
        st.write(f"{df.shape[0]} rows and {df.shape[1]} columns")
        st.dataframe(df, width="stretch")
        st.download_button("Download as CSV", df.to_csv(index=False).encode("utf-8-sig"),
                           f"{utils.SCRAPED_TABLES[source]}.csv", "text/csv", on_click="ignore")
    with st.expander("View the last saved collection without scraping again"):
        saved = utils.load_table(utils.SCRAPED_TABLES[source])
        if saved.empty:
            st.info("No saved collection for this source.")
        else:
            st.write(f"{saved.shape[0]} rows and {saved.shape[1]} columns")
            st.dataframe(saved, width="stretch")

# ---------------------------------------------------------------- Raw data
elif page == "Raw data":
    st.title("Raw data")
    st.write("Files obtained with the Web Scraper extension (no-code tool), with no cleaning at all.")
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
    st.title("Dashboard")
    st.write("Cleaned data collected with Selenium and stored in the SQL database.")
    source = st.radio("Source", utils.SOURCES, horizontal=True)
    df_all = get_clean(source)
    if df_all.empty:
        st.info("No data yet for this source.")
        st.stop()
    df, excluded = utils.plausible(df_all)
    df = utils.to_english(df)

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
        col.markdown(f'<div class="card"><b>{val}</b>{lab}</div>', unsafe_allow_html=True)
    st.write("")

    tab_graph, tab_table = st.tabs(["Charts", "Table"])

    with tab_graph:
        # 1 and 2: brands
        top_names = view["brand"].value_counts().head(10).index
        c1, c2 = st.columns(2, gap="large")
        c1.plotly_chart(bar_chart(counts(view["brand"], "Brand", 10), "Brand", "Listings",
                                  "Number of listings per brand (top 10)", "Brand", "Number of listings"),
                        width="stretch")
        c1.caption("Each bar is the number of listings for a brand. The taller the bar, the more cars of that brand are for sale.")
        med = (view[view["brand"].isin(top_names)].groupby("brand")["price"].median()
               .reindex(top_names).reset_index())
        med["price"] = med["price"] / 1e6
        c2.plotly_chart(bar_chart(med, "brand", "price", "Median price per brand (same 10 brands)",
                                  "Brand", "Median price (million FCFA)", 1), width="stretch")
        c2.caption("The median is the middle price: half of the cars of this brand cost less, half cost more.")

        # 3 and 4: price by year, price ranges
        c3, c4 = st.columns(2, gap="large")
        by_year = view.groupby("year")["price"].agg(["median", "size"])
        by_year = by_year[by_year["size"] >= 5].reset_index()
        by_year["median"] = by_year["median"] / 1e6
        fig = px.line(by_year, x="year", y="median", markers=True, color_discrete_sequence=[ORANGE],
                      title="Median price by year of the car",
                      labels={"year": "Year", "median": "Median price (million FCFA)"})
        fig.update_traces(line=dict(width=3), marker=dict(size=8, line=dict(color=INK, width=1)))
        c3.plotly_chart(style(fig), width="stretch")
        c3.caption("Newer cars are usually more expensive. Only years with at least 5 listings are shown.")
        price_m = view["price"] / 1e6
        bins = [0, 2, 4, 6, 8, 10, 15, 20, 30, float("inf")]
        labels = ["< 2", "2-4", "4-6", "6-8", "8-10", "10-15", "15-20", "20-30", "30+"]
        pr = pd.cut(price_m, bins=bins, labels=labels, right=False).value_counts(sort=False).reset_index()
        pr.columns = ["Price range", "Listings"]
        c4.plotly_chart(bar_chart(pr, "Price range", "Listings", "Number of listings per price range",
                                  "Price range (million FCFA)", "Number of listings"), width="stretch")
        c4.caption("Shows which price ranges are the most common on the market.")

        # 5 and 6: mileage, fuel or gearbox
        c5, c6 = st.columns(2, gap="large")
        mv = view.dropna(subset=["mileage"])
        mbins = [0, 50_000, 100_000, 150_000, 200_000, 300_000, float("inf")]
        mlabels = ["0-50k", "50-100k", "100-150k", "150-200k", "200-300k", "300k+"]
        mp = (mv.assign(range=pd.cut(mv["mileage"], bins=mbins, labels=mlabels, include_lowest=True))
              .groupby("range", observed=True)["price"].median().reset_index())
        mp["price"] = mp["price"] / 1e6
        c5.plotly_chart(bar_chart(mp, "range", "price", "Median price by mileage",
                                  "Mileage (km)", "Median price (million FCFA)", 1), width="stretch")
        c5.caption("The more kilometres a car has driven, the lower its price tends to be.")
        if source == "Dakar-Auto":
            cat_col, cat_title, cat_x = "fuel_type", "Number of listings per fuel type", "Fuel type"
        else:
            cat_col, cat_title, cat_x = "gearbox_type", "Number of listings per gearbox type", "Gearbox type"
        c6.plotly_chart(bar_chart(counts(view[cat_col], cat_x), cat_x, "Listings", cat_title,
                                  cat_x, "Number of listings"), width="stretch")
        c6.caption("Each bar is the number of listings for that type.")

        # 7 and 8: only Dakar-Auto has these columns
        if source == "Dakar-Auto":
            c7, c8 = st.columns(2, gap="large")
            c7.plotly_chart(bar_chart(counts(view["vehicle_category"], "Category"), "Category", "Listings",
                                      "Number of listings per vehicle category", "Vehicle category",
                                      "Number of listings"), width="stretch")
            c7.caption("SUVs, sedans, city cars, etc.: which type of vehicle is sold the most.")
            c8.plotly_chart(bar_chart(counts(view["transmission"], "Transmission"), "Transmission", "Listings",
                                      "Number of listings per transmission", "Transmission",
                                      "Number of listings"), width="stretch")
            c8.caption("Manual versus automatic cars.")
        if excluded:
            st.caption(f"{fmt(excluded)} listings with impossible values (year, price or mileage) "
                       "are excluded from the charts.")

    with tab_table:
        show = view.drop(columns=["img_link"], errors="ignore")
        st.write(f"{fmt(len(show))} listings match the filters (first 1,000 shown).")
        st.dataframe(show.head(1000), width="stretch", hide_index=True)
        st.download_button("Download selection (CSV)", show.to_csv(index=False).encode("utf-8-sig"),
                           f"{source.lower()}_selection.csv", "text/csv", on_click="ignore")

# ---------------------------------------------------------------- Evaluate
else:
    st.title("Give your feedback")
    st.write("It takes 5 to 10 minutes. Choose the form you prefer.")
    c1, c2 = st.columns(2, gap="large")
    for col, name, desc, url in ((c1, "Kobo", "Evaluation form on KoboToolbox", KOBO_URL),
                                 (c2, "Google Forms", "Evaluation form on Google Forms", GOOGLE_FORM_URL)):
        with col:
            st.markdown(f'<div class="feat"><b>{name}</b>{desc}</div>', unsafe_allow_html=True)
            st.write("")
            if is_set(url):
                st.link_button(f"Open {name}", url, width="stretch")
            else:
                st.warning(f"The {name} link still needs to be set in app.py.")

st.markdown('<div class="foot">Final exam · Data Collection · December 2026</div>', unsafe_allow_html=True)

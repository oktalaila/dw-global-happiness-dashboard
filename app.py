import html
import math
import os
from typing import Dict, List

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, text


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================
st.set_page_config(
    page_title="Global Happiness Intelligence",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)
load_dotenv()

# Nilai acuan dari laporan UTS / berkas WHR 2026 untuk validasi Source -> DWH -> Dasbor
EXPECTED_ROWS = 2116
EXPECTED_COUNTRIES = 167
EXPECTED_YEAR_MIN, EXPECTED_YEAR_MAX = 2011, 2025


# ============================================================
# 2. VISUAL DESIGN
#    Cream canvas + black sidebar + restrained pastel accents.
#    Text is deliberately dark on light surfaces for readability.
# ============================================================
CUSTOM_CSS = r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
:root{--canvas:#FBF4E4;--paper:#FFFDF7;--ink:#161513;--muted:#6F675A;--line:#E7DCC6;--beige:#EFE6D3;--yellow:#F3D459;--pink:#F4B6D6;--green:#A3B65D;--blue:#B7C9EE;--black:#121212}
.stApp,[data-testid="stAppViewContainer"]{background:var(--canvas)!important;color:var(--ink)!important;font-family:'Plus Jakarta Sans',system-ui,-apple-system,'Segoe UI',sans-serif!important}
[data-testid="stHeader"]{background:transparent!important}
.block-container{max-width:1500px;padding:1.6rem 2rem 3rem}
h1,h2,h3,h4{color:var(--ink)!important;letter-spacing:-.03em!important;font-weight:800!important}
h3{font-size:1.3rem!important}
p,label{color:#4A453B}
[data-testid="stCaptionContainer"]{color:var(--muted)!important}
/* Sidebar: panel hitam mengambang */
section[data-testid="stSidebar"]{background:transparent!important;border:0!important}
section[data-testid="stSidebar"]>div{background:var(--black)!important;border-radius:30px;margin:14px 0 14px 14px;height:calc(100vh - 28px)!important}
section[data-testid="stSidebar"] h1,section[data-testid="stSidebar"] h2,section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,section[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
section[data-testid="stSidebar"] label,section[data-testid="stSidebar"] small{color:#F4EFE4!important}
section[data-testid="stSidebar"] hr{border-color:#333!important}
.sidebar-brand{font-weight:800;font-size:1.25rem;letter-spacing:-.02em;color:#fff;padding:.3rem 0 .2rem}
section[data-testid="stSidebar"] [data-baseweb="select"]>div,section[data-testid="stSidebar"] [data-baseweb="input"]>div{background:#242424!important;border:1px solid #3B3B3B!important;border-radius:14px!important}
section[data-testid="stSidebar"] [data-baseweb="select"] input,section[data-testid="stSidebar"] [data-baseweb="input"] input{color:#FFFDF8!important;-webkit-text-fill-color:#FFFDF8!important}
section[data-testid="stSidebar"] [data-baseweb="tag"]{background:var(--pink)!important;border:0!important;border-radius:999px!important}
section[data-testid="stSidebar"] [data-baseweb="tag"] *{color:#2A1F25!important}
section[data-testid="stSidebar"] .stButton button{background:var(--pink)!important;color:#2A1F25!important;border:0!important;border-radius:999px!important;font-weight:800!important}
/* Header */
.hero{padding:.2rem 0 1.2rem}
.hero-kicker{display:inline-block;padding:.35rem .85rem;border-radius:999px;background:var(--pink);color:#3A2530;font-size:.66rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase}
.hero-title{font-size:clamp(2.2rem,3.6vw,3.2rem);line-height:1.05;font-weight:800;letter-spacing:-.05em;margin:.7rem 0 .5rem;color:var(--ink)}
.hero-description{max-width:820px;color:var(--muted);font-size:.95rem;line-height:1.65;margin:0}
.hero-meta{color:#8A8170;font-size:.68rem;font-weight:700;letter-spacing:.12em;margin-top:.8rem}
/* KPI: kartu besar warna pekat + bentuk dekoratif */
.kpi-card{position:relative;overflow:hidden;min-height:150px;padding:1.2rem 1.3rem;border-radius:26px;display:flex;flex-direction:column;justify-content:space-between}
.kpi-yellow{background:var(--yellow)}.kpi-pink{background:var(--pink)}.kpi-sage{background:var(--green)}.kpi-blue{background:var(--blue)}
.kpi-deco{position:absolute;right:-14px;top:-14px;width:100px;height:100px;opacity:.55}
.kpi-yellow .kpi-deco{background:#DDB93A;transform:rotate(20deg);clip-path:polygon(35% 0,65% 0,65% 35%,100% 35%,100% 65%,65% 65%,65% 100%,35% 100%,35% 65%,0 65%,0 35%,35% 35%)}
.kpi-pink .kpi-deco{background:#E08DB9;border-radius:50%}
.kpi-sage .kpi-deco{background:#7F9443;clip-path:polygon(0 0,100% 0,50% 100%)}
.kpi-blue .kpi-deco{background:#8CA6D8;clip-path:polygon(50% 0,61% 20%,85% 15%,80% 39%,100% 50%,80% 61%,85% 85%,61% 80%,50% 100%,39% 80%,15% 85%,20% 61%,0 50%,20% 39%,15% 15%,39% 20%)}
.kpi-label{position:relative;color:#2B2820;font-size:.7rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase}
.kpi-value{position:relative;color:var(--ink);font-size:clamp(1.7rem,2.3vw,2.4rem);line-height:1.05;font-weight:800;letter-spacing:-.045em;margin:.5rem 0 .3rem}
.kpi-note{position:relative;color:#3E3A30;font-size:.76rem;font-weight:500}
/* Kartu faktor WHR */
.factor-card{min-height:158px;padding:1rem 1.1rem;border-radius:22px;margin-bottom:.7rem;transition:transform .15s ease}
.factor-card:hover{transform:translateY(-3px)}
.factor-head{display:flex;align-items:center;gap:.6rem}
.factor-icon{width:34px;height:34px;border-radius:50%;background:rgba(255,255,255,.65);display:flex;align-items:center;justify-content:center;font-size:1rem;flex:none}
.factor-bar{height:7px;border-radius:99px;background:rgba(0,0,0,.12);margin:.55rem 0 .45rem;overflow:hidden}
.factor-bar>span{display:block;height:100%;border-radius:99px;background:var(--ink)}
.factor-gold{background:#F6E08A}.factor-rose{background:#F4C6DD}.factor-sage{background:#C5D39A}.factor-blue{background:#CBD9F2}.factor-lilac{background:#DCCDF0}.factor-peach{background:#F5CDB0}
.factor-name{color:var(--ink);font-size:.76rem;font-weight:800;letter-spacing:.05em;text-transform:uppercase}
.factor-description{color:#4A453B;font-size:.76rem;line-height:1.45;margin:.35rem 0 .6rem;min-height:4.4em}
.factor-value{color:var(--ink);font-size:1.7rem;font-weight:800;letter-spacing:-.04em}
.factor-observations{color:#4A453B;font-size:.72rem}
/* Kontainer grafik, judul, insight */
[data-testid="stVerticalBlockBorderWrapper"]{background:var(--paper);border:1px solid var(--line)!important;border-radius:26px!important;padding:.4rem .6rem;box-shadow:none}
.section-eyebrow{display:inline-block;margin-top:.6rem;padding:.25rem .7rem;border-radius:999px;background:var(--black);color:#FBF4E4;font-size:.62rem;font-weight:800;letter-spacing:.14em}
.section-help{color:var(--muted);font-size:.9rem;line-height:1.6;margin:.1rem 0 1rem;max-width:900px}
.chart-title{color:var(--ink);font-size:1.02rem;font-weight:800;letter-spacing:-.02em}
.chart-help{color:var(--muted);font-size:.78rem;margin:.1rem 0 .5rem}
.insight-box{margin:1.1rem 0 1.3rem;padding:1rem 1.3rem;background:var(--black);color:#F4EFE4;border-radius:22px;font-size:.92rem;line-height:1.65}
.insight-box strong{color:var(--pink)}
/* Tab berbentuk pil */
.stTabs [data-baseweb="tab-list"]{gap:.5rem;background:transparent;border:0;padding:.2rem 0 .6rem}
.stTabs [data-baseweb="tab"]{height:auto;padding:.6rem 1.15rem;border-radius:999px;background:var(--beige);border:0}
.stTabs [data-baseweb="tab"] p{color:#4A453B!important;font-weight:700}
.stTabs [aria-selected="true"]{background:var(--black)!important}
.stTabs [aria-selected="true"] p{color:#FBF4E4!important}
.stTabs [data-baseweb="tab-highlight"],.stTabs [data-baseweb="tab-border"]{display:none}
/* Input, tabel, tombol, footer */
[data-testid="stMain"] [data-baseweb="input"]>div,[data-testid="stMain"] [data-baseweb="select"]>div{background:var(--paper)!important;border:1px solid var(--line)!important;border-radius:14px!important}
[data-testid="stDataFrame"]{border-radius:20px;overflow:hidden;border:1px solid var(--line)}
.stButton button,.stDownloadButton button{background:var(--black)!important;color:#FBF4E4!important;border:0!important;border-radius:999px!important;font-weight:700!important;padding:.55rem 1.3rem}
.stButton button p,.stDownloadButton button p{color:inherit!important}
hr{border-color:var(--line)!important}
.footer-note{margin-top:2rem;color:#8A8170;font-size:.75rem;text-align:center}
/* Perbaikan presisi */
.stApp :is(p,h1,h2,h3,h4,label,li,button,input,textarea,td,th,div,span):not([data-testid="stIconMaterial"]):not([class*="aterial"]){font-family:'Plus Jakarta Sans',system-ui,'Segoe UI',sans-serif}
[data-testid="stAppDeployButton"]{display:none!important}
section[data-testid="stSidebar"]{box-shadow:none!important;border-right:0!important}
section[data-testid="stSidebar"]>div{margin:14px!important;width:calc(100% - 28px)!important}
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"]{padding-top:.2rem}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"]{gap:.7rem}
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p{color:#BDB6A8!important}
section[data-testid="stSidebar"] *{scrollbar-width:thin;scrollbar-color:#444 transparent}
.sidebar-brand{letter-spacing:-.01em}
.hero-title{letter-spacing:-.035em}
.kpi-deco{width:84px;height:84px;right:-16px;top:-16px}
.kpi-note{min-height:2.4em;display:flex;align-items:flex-end}
.stTabs [data-baseweb="tab-list"]{gap:.5rem!important;border-bottom:0!important;box-shadow:none!important}
.stTabs [data-baseweb="tab"]{background:var(--beige)!important;border-radius:999px!important;padding:.6rem 1.2rem!important;height:auto!important;border:0!important}
.stTabs [aria-selected="true"]{background:var(--black)!important}
.stTabs [data-baseweb="tab-highlight"],.stTabs [data-baseweb="tab-border"]{display:none!important;background:transparent!important}
section[data-testid="stSidebar"] .stButton button,section[data-testid="stSidebar"] .stButton button *{color:#2A1F25!important;font-weight:700!important}
.insight-note{background:#F3EAD5;border-left:5px solid #D6648F;border-radius:12px;padding:.75rem 1rem;margin:.6rem 0 1rem;font-size:.9rem;line-height:1.5;color:#2A2620}
/* Chip multiselect area utama: netral, bukan merah */
[data-testid="stMain"] [data-baseweb="tag"]{background:var(--beige)!important;border:1px solid var(--line)!important;border-radius:999px!important}
[data-testid="stMain"] [data-baseweb="tag"] *{color:var(--ink)!important}
[data-testid="stMain"] [data-testid="stRadio"] label p{color:var(--ink)!important;font-weight:600}
/* Tab pil: cakup semua kemungkinan struktur DOM Streamlit (button/div, baseweb/testid) */
.stTabs [role="tablist"]{gap:.5rem!important;border-bottom:0!important;box-shadow:none!important;background:transparent!important;padding:.2rem 0 .8rem!important}
.stTabs [role="tab"],.stTabs [data-testid="stTab"],.stTabs [data-baseweb="tab"]{height:auto!important;padding:.6rem 1.2rem!important;border-radius:999px!important;background:var(--beige)!important;border:0!important;box-shadow:none!important;margin:0!important;color:#4A453B!important}
.stTabs [role="tab"][aria-selected="true"],.stTabs [data-testid="stTab"][aria-selected="true"],.stTabs [data-baseweb="tab"][aria-selected="true"]{background:var(--black)!important;color:#FBF4E4!important}
.stTabs [role="tab"] *,.stTabs [data-testid="stTab"] *{background:transparent!important;color:inherit!important;font-weight:700!important}
.stTabs [role="tab"]::after,.stTabs [role="tab"]::before,.stTabs [role="tablist"]::after{display:none!important}
.stTabs [data-baseweb="tab-highlight"],.stTabs [data-baseweb="tab-border"]{display:none!important}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ============================================================
# 3. DATABASE CONNECTION
# ============================================================
@st.cache_resource(show_spinner=False)
def get_engine():
    password = os.getenv("DB_PASSWORD")
    if not password:
        raise ValueError("DB_PASSWORD belum diisi pada file .env di folder proyek.")

    # DB_SSLMODE opsional: isi "require" bila memakai database cloud (mis. Neon). Kosong = lokal.
    sslmode = os.getenv("DB_SSLMODE", "").strip()
    database_url = URL.create(
        "postgresql+psycopg",
        username=os.getenv("DB_USER", "postgres"),
        password=password,
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "dw_global_happiness"),
        query={"sslmode": sslmode} if sslmode else {},
    )
    return create_engine(database_url, pool_pre_ping=True, future=True)


@st.cache_data(ttl=300, show_spinner="Mengambil data dari PostgreSQL...")
def load_data() -> pd.DataFrame:
    query = "SELECT * FROM mart_schema.vw_global_happiness_dashboard"
    with get_engine().connect() as connection:
        return pd.read_sql(text(query), connection)


# ============================================================
# 4. SMALL REUSABLE HELPERS
# ============================================================
# Merah (rendah) -> kuning -> hijau tua (tinggi): kontras jelas, selaras dengan palet dashboard
HAPPINESS_SCALE = ["#D9644A", "#F0A15A", "#F3D459", "#A3B65D", "#2F6F5E"]


def score_range(series: pd.Series, pad: float = 0.1) -> tuple:
    """Rentang skala warna dari data aktual (hindari skala 0-10 yang membuat warna seragam)."""
    low, high = float(series.min()), float(series.max())
    if high - low < 1e-9:
        low, high = low - 0.5, high + 0.5
    span = high - low
    return (low - span * pad, high + span * pad)


def safe_text(value) -> str:
    if pd.isna(value):
        return "Tidak tersedia"
    return html.escape(str(value))


def section_heading(title: str, description: str = "") -> None:
    st.markdown(f'<div class="section-eyebrow">ANALISIS DATA</div>', unsafe_allow_html=True)
    st.markdown(f"### {title}")
    if description:
        st.markdown(f'<div class="section-help">{html.escape(description)}</div>', unsafe_allow_html=True)


DRIVER_LABELS = {
    "explained_log_gdp_per_capita": "GDP per kapita",
    "explained_social_support": "Dukungan sosial",
    "explained_healthy_life_expectancy": "Harapan hidup sehat",
    "explained_freedom": "Kebebasan memilih",
    "explained_generosity": "Kemurahan hati",
    "explained_perceptions_of_corruption": "Persepsi korupsi",
    "dystopia_residual": "Tidak terjelaskan (residual)",
}
RESIDUAL_LABEL = "Tidak terjelaskan (residual)"
DRIVER_COLORS = {
    "GDP per kapita": "#D9B84A",
    "Dukungan sosial": "#D88BB0",
    "Harapan hidup sehat": "#8FAA5B",
    "Kebebasan memilih": "#6F8FD0",
    "Kemurahan hati": "#9B82C4",
    "Persepsi korupsi": "#E0966A",
    RESIDUAL_LABEL: "#9AA0A6",
}


def compute_driver_shares(frame: pd.DataFrame):
    """Uraikan selisih skor antara 25% negara teratas dan 25% terbawah menurut faktor WHR.

    Skor WHR = enam faktor penjelas + (Dystopia + residual), sehingga selisih skor antar kelompok
    dapat dibagi tepat ke tiap komponen (jumlah persen = 100).
    """
    six_factors = [c for c in DRIVER_LABELS if c != "dystopia_residual"]
    needed = ["country_name", "year", "happiness_score"] + six_factors
    if not set(needed).issubset(frame.columns):
        return None
    complete = frame.dropna(subset=["happiness_score"] + six_factors).copy()
    # Residual dihitung dari identitas skor = enam faktor + (Dystopia + residual); tidak memakai join ISO3
    complete["dystopia_residual"] = complete["happiness_score"] - complete[six_factors].sum(axis=1)
    value_cols = ["happiness_score"] + list(DRIVER_LABELS)
    country_mean = complete.groupby("country_name")[value_cols].mean()
    if len(country_mean) < 8:
        return None
    q_low, q_high = country_mean["happiness_score"].quantile([0.25, 0.75])
    top_group = country_mean[country_mean["happiness_score"] >= q_high]
    low_group = country_mean[country_mean["happiness_score"] <= q_low]
    gap = top_group.mean() - low_group.mean()
    total_gap = float(gap["happiness_score"])
    if total_gap <= 0:
        return None
    shares = gap[list(DRIVER_LABELS)] / total_gap * 100
    result = (
        pd.DataFrame({"Faktor": [DRIVER_LABELS[c] for c in shares.index], "Persen": shares.values})
        .sort_values("Persen", ascending=False)
        .reset_index(drop=True)
    )
    return result, total_gap, len(top_group), len(low_group), int(complete["year"].min()), int(complete["year"].max())


def correlation_strength(rho: float) -> str:
    size = abs(rho)
    if size >= 0.7:
        return "kuat"
    if size >= 0.4:
        return "sedang"
    if size >= 0.2:
        return "lemah"
    return "sangat lemah"


def insight_box(text: str) -> None:
    """Kotak insight singkat: apa yang terlihat, artinya, dan rekomendasi."""
    st.markdown(f'<div class="insight-note"><b>Insight:</b> {html.escape(text)}</div>', unsafe_allow_html=True)


def chart_heading(title: str, description: str = "") -> None:
    st.markdown(f'<div class="chart-title">{html.escape(title)}</div>', unsafe_allow_html=True)
    if description:
        st.markdown(f'<div class="chart-help">{html.escape(description)}</div>', unsafe_allow_html=True)


def style_chart(fig, height: int = 360):
    fig.update_layout(
        template="plotly_white",
        colorway=["#161513", "#E58FB5", "#E9C74A", "#8FA85A", "#7FA0D8", "#B792DB"],
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, Arial, sans-serif", size=12, color="#3B3832"),
        title=dict(font=dict(size=16, color="#302D27")),
        margin=dict(l=18, r=22, t=35, b=22),
        height=height,
        hoverlabel=dict(
            bgcolor="#161513",
            bordercolor="#161513",
            font=dict(color="#FFFFFF"),
        ),
        legend=dict(
            bgcolor="rgba(255,255,255,0)",
            font=dict(color="#555047", size=10),
        ),
    )
    fig.update_xaxes(
        showgrid=True,
        gridcolor="#EFE7D6",
        zeroline=False,
        linecolor="#D9CDB4",
        tickfont=dict(color="#625C53"),
        title_font=dict(color="#625C53"),
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="#EFE7D6",
        zeroline=False,
        linecolor="#D9CDB4",
        tickfont=dict(color="#625C53"),
        title_font=dict(color="#625C53"),
    )
    return fig


def show_chart(fig, height: int = 360) -> None:
    style_chart(fig, height=height)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False, "responsive": True})


def pastel_kpi(label: str, value: str, note: str, color_class: str) -> str:
    return (
        f'<div class="kpi-card {color_class}"><span class="kpi-deco"></span>'
        f'<div class="kpi-label">{html.escape(label)}</div>'
        f'<div class="kpi-value">{html.escape(value)}</div>'
        f'<div class="kpi-note">{html.escape(note)}</div>'
        f'</div>'
    )


FACTOR_ICONS = {"gold": "💰", "rose": "🤝", "sage": "🩺", "blue": "🕊️", "lilac": "🎁", "peach": "🔍"}


def factor_summary_card(
    label: str, description: str, value, observations: int, color_class: str, max_value: float = 1.0
) -> str:
    value_text = f"{float(value):.3f}" if pd.notna(value) else "Belum tersedia"
    observation_text = f"{observations:,} observasi tersedia"
    share = max(0.0, min(100.0, float(value) / max_value * 100)) if pd.notna(value) and max_value > 0 else 0.0
    return (
        f'<div class="factor-card factor-{color_class}">'
        f'<div class="factor-head"><span class="factor-icon">{FACTOR_ICONS.get(color_class, "•")}</span>'
        f'<div class="factor-name">{html.escape(label)}</div></div>'
        f'<div class="factor-description">{html.escape(description)}</div>'
        f'<div class="factor-value">{html.escape(value_text)}</div>'
        f'<div class="factor-bar"><span style="width:{share:.0f}%"></span></div>'
        f'<div class="factor-observations">{html.escape(observation_text)}</div>'
        f'</div>'
    )


# ============================================================
# 5. LOAD AND PREPARE DATA
# ============================================================
try:
    df = load_data()
except Exception as exc:
    st.error("Dashboard belum dapat membaca Data Mart PostgreSQL.")
    st.code(str(exc))
    st.info(
        "Periksa PostgreSQL, file .env, nama database, serta keberadaan "
        "mart_schema.vw_global_happiness_dashboard."
    )
    st.stop()

if df.empty:
    st.warning("Data Mart berhasil diakses, tetapi belum memiliki data.")
    st.stop()

raw_rows = len(df)  # jumlah baris apa adanya dari view, dipakai pada validasi di tab Kualitas Data

required_columns = ["country_name", "year", "happiness_score"]
missing_required = [col for col in required_columns if col not in df.columns]
if missing_required:
    st.error("Kolom wajib tidak ditemukan pada view dashboard:")
    st.code(", ".join(missing_required))
    st.stop()

numeric_columns = [
    "year", "happiness_score", "happiness_rank", "lower_whisker", "upper_whisker",
    "dystopia_residual", "gdp_per_kapita", "pengangguran", "inflasi", "populasi",
    "explained_log_gdp_per_capita", "explained_social_support",
    "explained_healthy_life_expectancy", "explained_freedom",
    "explained_generosity", "explained_perceptions_of_corruption", "band_key",
]
for column in numeric_columns:
    if column in df.columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

df = df.dropna(subset=["country_name", "year", "happiness_score"]).copy()
df["year"] = df["year"].astype(int)
if df.empty:
    st.warning("Tidak ada baris dengan negara, tahun, dan skor kebahagiaan yang valid.")
    st.stop()


# ============================================================
# 6. HEADER
# ============================================================
st.markdown(
    """
    <div class="hero">
      <div class="hero-kicker">Business Intelligence Dashboard</div>
      <div class="hero-title">Global Happiness Intelligence</div>
      <p class="hero-description">
        Memahami pola kebahagiaan antarnegara melalui data World Happiness Report
        dan indikator ekonomi World Bank periode 2011–2025.
      </p>
      <div class="hero-meta">WORLD HAPPINESS REPORT · WORLD BANK · DATA WAREHOUSE POSTGRESQL</div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 7. SIDEBAR FILTERS
# ============================================================
with st.sidebar:
    st.markdown('<div class="sidebar-brand">GLOBAL <span style="color:#F1DCE5">HAPPINESS</span></div>', unsafe_allow_html=True)
    st.caption("PANEL FILTER ANALISIS")
    st.divider()

    all_years = sorted(df["year"].dropna().astype(int).unique().tolist())
    if len(all_years) > 1:
        year_range = st.slider(
            "Rentang tahun",
            min_value=int(min(all_years)),
            max_value=int(max(all_years)),
            value=(int(min(all_years)), int(max(all_years))),
            key="filter_year_range",
        )
    else:
        year_range = (int(all_years[0]), int(all_years[0]))
        st.caption(f"Data hanya tersedia untuk tahun {all_years[0]}")

    region_options = sorted(df["region_name"].dropna().astype(str).unique().tolist()) if "region_name" in df.columns else []
    selected_regions = st.multiselect("Wilayah", region_options, default=[], key="filter_regions", placeholder="Semua wilayah")

    income_options = sorted(df["income_level_name"].dropna().astype(str).unique().tolist()) if "income_level_name" in df.columns else []
    selected_income = st.multiselect("Kelompok pendapatan", income_options, default=[], key="filter_income", placeholder="Semua kelompok")

    country_options = sorted(df["country_name"].dropna().astype(str).unique().tolist())
    selected_countries = st.multiselect("Negara", country_options, default=[], key="filter_countries", placeholder="Semua negara")
    st.caption("Filter di atas berlaku untuk semua tab.")

    st.divider()
    if st.button("↻  Muat ulang data", width="stretch"):
        st.cache_data.clear()
        st.rerun()
    st.caption("Sumber data: Data Mart PostgreSQL")


# ============================================================
# 8. FILTER APPLICATION
# ============================================================
data = df[df["year"].between(year_range[0], year_range[1])].copy()
if selected_regions and "region_name" in data.columns:
    data = data[data["region_name"].isin(selected_regions)]
if selected_income and "income_level_name" in data.columns:
    data = data[data["income_level_name"].isin(selected_income)]
if selected_countries:
    data = data[data["country_name"].isin(selected_countries)]

if data.empty:
    st.warning("Tidak ada data untuk kombinasi filter yang dipilih. Ubah atau hapus sebagian filter di panel kiri.")
    st.stop()


# ============================================================
# 9. KPI AND FILTERED INSIGHTS
# ============================================================
country_average = (
    data.groupby("country_name", dropna=True)["happiness_score"]
    .mean()
    .sort_values(ascending=False)
)
avg_happiness = float(country_average.mean())  # rata-rata antar negara, bukan antar baris
total_countries = int(data["country_name"].nunique())
total_observations = int(len(data))
avg_gdp = float(data["gdp_per_kapita"].mean()) if "gdp_per_kapita" in data.columns else float("nan")

kpi_cols = st.columns(4, gap="medium")
kpi_values = [
    ("RATA-RATA KEBAHAGIAAN", f"{avg_happiness:.2f} / 10", "Rata-rata skor antar negara pada filter aktif", "kpi-yellow"),
    ("JUMLAH NEGARA", f"{total_countries:,}", "Negara unik yang ditampilkan", "kpi-pink"),
    ("OBSERVASI", f"{total_observations:,}", "Kombinasi negara dan tahun", "kpi-sage"),
    ("RATA-RATA GDP / KAPITA", f"US$ {avg_gdp:,.0f}" if pd.notna(avg_gdp) else "—", "Rata-rata indikator yang tersedia", "kpi-blue"),
]
for col, values in zip(kpi_cols, kpi_values):
    with col:
        st.markdown(pastel_kpi(*values), unsafe_allow_html=True)

if not country_average.empty:
    highest_country = str(country_average.index[0])
    highest_score = float(country_average.iloc[0])
    lowest_country = str(country_average.index[-1])
    lowest_score = float(country_average.iloc[-1])
    insight_html = (
        f"<strong>Sorotan data:</strong> Dalam filter saat ini, rata-rata skor tertinggi ada pada "
        f"<strong>{safe_text(highest_country)}</strong> ({highest_score:.2f}), sedangkan rata-rata "
        f"terendah ada pada <strong>{safe_text(lowest_country)}</strong> ({lowest_score:.2f}). "
        f"Selisih keduanya {highest_score - lowest_score:.2f} poin."
    )
    st.markdown(f'<div class="insight-box">{insight_html}</div>', unsafe_allow_html=True)


# ============================================================
# 10. MAIN NAVIGATION
# ============================================================
tab_overview, tab_trend, tab_economy, tab_data, tab_quality = st.tabs(
    ["Ringkasan Global", "Tren Kebahagiaan", "Ekonomi & Sosial", "Jelajahi Data", "Kualitas Data & Lineage"]
)


# ============================================================
# TAB 1 — GLOBAL OVERVIEW
# ============================================================
with tab_overview:
    section_heading(
        "Gambaran kebahagiaan dunia",
        "Peta memperlihatkan rata-rata skor per negara. Grafik di samping menunjukkan negara dengan rata-rata skor tertinggi dan terendah pada filter aktif.",
    )

    col_map, col_rank = st.columns([1.35, 1], gap="large")
    with col_map:
        with st.container(border=True):
            chart_heading("Peta skor kebahagiaan", "Warna lebih gelap menunjukkan skor rata-rata yang lebih tinggi.")
            map_years = sorted(data["year"].unique().tolist(), reverse=True)
            map_choice = st.selectbox("Periode peta", ["Rata-rata seluruh periode"] + map_years, key="map_year")
            map_source = data if map_choice == "Rata-rata seluruh periode" else data[data["year"] == map_choice]
            if "iso3" in data.columns:
                map_data = (
                    map_source.dropna(subset=["iso3"])
                    .groupby(["iso3", "country_name"], as_index=False)["happiness_score"]
                    .mean()
                )
                if not map_data.empty:
                    fig_map = px.choropleth(
                        map_data,
                        locations="iso3",
                        locationmode="ISO-3",
                        color="happiness_score",
                        hover_name="country_name",
                        color_continuous_scale=HAPPINESS_SCALE,
                        range_color=score_range(map_data["happiness_score"], pad=0),
                        labels={"happiness_score": "Skor kebahagiaan"},
                    )
                    fig_map.update_geos(
                        projection_type="natural earth",
                        showcoastlines=True,
                        coastlinecolor="#C9C0B5",
                        showland=True,
                        landcolor="#EAE5DC",
                        showocean=True,
                        oceancolor="#F5F1EA",
                        showcountries=True,
                        countrycolor="#D0C8BC",
                        showframe=False,
                        bgcolor="rgba(0,0,0,0)",
                        lataxis_range=[-58, 85],
                        projection_rotation=dict(lon=0),
                    )
                    fig_map.update_layout(
                        paper_bgcolor="rgba(0,0,0,0)",
                        font=dict(color="#3B3832", family="Arial, sans-serif"),
                        margin=dict(l=0, r=0, t=5, b=0),
                        height=440,
                        coloraxis_colorbar=dict(
                            title=dict(text="Skor", font=dict(color="#161513")),
                            tickfont=dict(color="#161513"),
                            thickness=13, len=.72,
                        ),
                    )
                    st.plotly_chart(fig_map, width="stretch", config={"displayModeBar": False, "responsive": True})
                else:
                    st.info("Belum ada kode ISO3 yang dapat digunakan untuk membuat peta.")
            else:
                st.info("Kolom ISO3 tidak tersedia pada Data Mart.")

    with col_rank:
        with st.container(border=True):
            chart_heading("5 negara dengan skor tertinggi", "Diurutkan berdasarkan rata-rata skor kebahagiaan.")
            top5 = country_average.head(5).sort_values(ascending=True).rename_axis("Negara").reset_index(name="Skor")
            fig_top = px.bar(
                top5,
                x="Skor",
                y="Negara",
                orientation="h",
                text="Skor",
            )
            fig_top.update_traces(marker_color="#6F8F3A")
            fig_top.update_traces(texttemplate="%{text:.2f}", textposition="outside", cliponaxis=False)
            fig_top.update_layout(showlegend=False, margin=dict(l=5, r=35, t=10, b=10), height=220)
            fig_top.update_xaxes(range=[0, 9])  # skala sama dengan grafik skor terendah
            show_chart(fig_top, height=220)

        with st.container(border=True):
            chart_heading("5 negara dengan skor terendah", "Negara dengan rata-rata skor terendah pada filter aktif.")
            bottom5 = country_average.tail(5).sort_values(ascending=False).rename_axis("Negara").reset_index(name="Skor")
            fig_bottom = px.bar(
                bottom5,
                x="Skor",
                y="Negara",
                orientation="h",
                text="Skor",
            )
            fig_bottom.update_traces(marker_color="#D9644A")
            fig_bottom.update_traces(texttemplate="%{text:.2f}", textposition="outside", cliponaxis=False)
            fig_bottom.update_layout(showlegend=False, margin=dict(l=5, r=35, t=10, b=10), height=220)
            fig_bottom.update_xaxes(range=[0, 9])
            show_chart(fig_bottom, height=220)

    st.caption("Catatan: skor pada peta dan peringkat merupakan rata-rata dari data yang lolos filter. Cakupan negara dapat berbeda antarperiode.")

    # [BARU] Insight untuk peta dan peringkat
    if len(country_average) >= 10:
        top_mean = float(country_average.head(5).mean())
        bottom_mean = float(country_average.tail(5).mean())
        insight_box(
            f"Lima negara teratas rata-rata skornya {top_mean:.2f}, sedangkan lima terbawah {bottom_mean:.2f}, "
            f"selisih {top_mean - bottom_mean:.2f} poin dari total {len(country_average)} negara pada filter aktif. "
            "Jarak sebesar ini menunjukkan ketimpangan kesejahteraan subjektif antarnegara; sebabnya perlu ditelusuri, "
            "bukan disimpulkan dari peta. Rekomendasi: gunakan filter wilayah atau kelompok pendapatan untuk "
            "membandingkan negara yang kondisinya setara, lalu lihat faktor penyebabnya di tab Ekonomi & Sosial."
        )
    elif len(country_average) >= 2:
        insight_box(
            f"Pada filter aktif hanya ada {len(country_average)} negara, sehingga peringkat lima teratas dan terbawah "
            "kurang bermakna. Rekomendasi: longgarkan filter untuk melihat pola yang lebih luas."
        )

    # Six explanatory components from the WHR dataset, shown directly in the overview.
    st.markdown("---")
    section_heading(
        "Enam faktor yang digunakan WHR untuk menjelaskan kebahagiaan",
        "Bagian ini merangkum kontribusi enam komponen penjelas pada data World Happiness Report. Angka merupakan rata-rata kontribusi yang tersedia pada filter aktif, bukan persentase dan bukan bukti sebab-akibat.",
    )
    factor_definitions = [
        ("explained_log_gdp_per_capita", "GDP per kapita", "Komponen kontribusi kondisi ekonomi berdasarkan log GDP per kapita.", "gold"),
        ("explained_social_support", "Dukungan sosial", "Komponen kontribusi dukungan yang dirasakan seseorang dari lingkungan sosialnya.", "rose"),
        ("explained_healthy_life_expectancy", "Harapan hidup sehat", "Komponen kontribusi perkiraan lama hidup dalam kondisi sehat.", "sage"),
        ("explained_freedom", "Kebebasan memilih", "Komponen kontribusi kebebasan dalam menentukan pilihan hidup.", "blue"),
        ("explained_generosity", "Kemurahan hati", "Komponen kontribusi perilaku memberi atau membantu orang lain.", "lilac"),
        ("explained_perceptions_of_corruption", "Persepsi korupsi", "Komponen kontribusi persepsi terhadap tingkat korupsi.", "peach"),
    ]
    factor_cards = []
    for column, label, description, color_class in factor_definitions:
        if column in data.columns:
            factor_values = pd.to_numeric(data[column], errors="coerce")
            factor_cards.append((
                label,
                description,
                factor_values.mean(),
                int(factor_values.notna().sum()),
                color_class,
            ))

    if factor_cards:
        max_factor = max((c[2] for c in factor_cards if pd.notna(c[2])), default=1.0)
        factor_columns = st.columns(3, gap="medium")
        for index, (label, description, value, observations, color_class) in enumerate(factor_cards):
            with factor_columns[index % 3]:
                st.markdown(
                    factor_summary_card(label, description, value, observations, color_class, max_factor),
                    unsafe_allow_html=True,
                )
        st.caption(
            "Catatan data: faktor penjelas WHR lebih banyak tersedia pada tahun-tahun terbaru dan tidak selalu lengkap untuk setiap negara. "
            "Karena itu, jumlah observasi setiap faktor dapat berbeda. Nilai kosong tidak dianggap nol."
        )
    else:
        st.info("Kolom enam faktor penjelas WHR belum tersedia pada view Data Mart.")


    # Performa wilayah dan kelompok pendapatan (drill-down sesuai DIM_REGION dan DIM_INCOME_GROUP)
    if {"region_name", "income_level_name"}.issubset(data.columns) and not data.empty:
        section_heading(
            "Performa wilayah dan kelompok pendapatan",
            "Rata-rata dihitung dari rata-rata tiap negara terlebih dahulu, sehingga setiap negara berbobot sama.",
        )
        country_level = data.groupby(["country_name", "region_name", "income_level_name"], as_index=False)["happiness_score"].mean()
        region_perf = (
            country_level.groupby("region_name")
            .agg(skor=("happiness_score", "mean"), negara=("country_name", "nunique"))
            .reset_index()
            .sort_values("skor", ascending=False)
        )
        income_order = ["Low income", "Lower middle income", "Upper middle income", "High income"]
        income_perf = (
            country_level.groupby("income_level_name")
            .agg(skor=("happiness_score", "mean"), negara=("country_name", "nunique"))
            .reset_index()
        )
        income_perf["urutan"] = income_perf["income_level_name"].map({n: k for k, n in enumerate(income_order)}).fillna(99)
        income_perf = income_perf.sort_values("urutan")

        col_region, col_income = st.columns([1.35, 1], gap="large")
        with col_region:
            with st.container(border=True):
                chart_heading("Rata-rata skor per wilayah", "Angka dalam kurung adalah jumlah negara.")
                region_perf["label"] = region_perf["region_name"] + " (" + region_perf["negara"].astype(str) + ")"
                fig_region = px.bar(region_perf, x="skor", y="label", orientation="h", text="skor")
                fig_region.update_traces(marker_color="#6F8FB8", texttemplate="%{text:.2f}", textposition="outside", cliponaxis=False)
                fig_region.update_yaxes(categoryorder="array", categoryarray=list(region_perf["label"])[::-1], automargin=True)
                fig_region.update_layout(showlegend=False, xaxis_title="Rata-rata skor", yaxis_title="", margin=dict(l=10, r=70, t=12, b=12))
                fig_region.update_xaxes(range=[0, float(region_perf["skor"].max()) * 1.2])
                show_chart(fig_region, height=340)
        with col_income:
            with st.container(border=True):
                chart_heading("Rata-rata skor per kelompok pendapatan", "Diurutkan dari pendapatan rendah ke tinggi.")
                income_perf["label"] = income_perf["income_level_name"] + " (" + income_perf["negara"].astype(str) + ")"
                fig_income = px.bar(income_perf, x="label", y="skor", text="skor")
                fig_income.update_traces(marker_color="#C28A48", texttemplate="%{text:.2f}", textposition="outside", cliponaxis=False)
                fig_income.update_layout(showlegend=False, xaxis_title="", yaxis_title="Rata-rata skor", margin=dict(l=10, r=10, t=12, b=12))
                show_chart(fig_income, height=340)

        n_all_countries = int(data["country_name"].nunique())
        n_classified = int(country_level["country_name"].nunique())
        if n_all_countries > n_classified:
            st.caption(
                f"{n_all_countries - n_classified} dari {n_all_countries} negara belum memiliki klasifikasi wilayah/pendapatan "
                "World Bank sehingga tidak dihitung pada dua grafik ini."
            )
        ranked_regions = region_perf[region_perf["negara"] >= 3]
        if len(ranked_regions) < 2:
            ranked_regions = region_perf
        if len(ranked_regions) >= 2:
            hi_r, lo_r = ranked_regions.iloc[0], ranked_regions.iloc[-1]
            text = (
                f"Di antara wilayah dengan minimal 3 negara, rata-rata skor tertinggi ada di {hi_r['region_name']} "
                f"({hi_r['skor']:.2f}; {int(hi_r['negara'])} negara) dan terendah di {lo_r['region_name']} "
                f"({lo_r['skor']:.2f}; {int(lo_r['negara'])} negara), selisih {hi_r['skor'] - lo_r['skor']:.2f} poin."
            )
            if len(income_perf) >= 2:
                hi_i, lo_i = income_perf.sort_values("skor").iloc[-1], income_perf.sort_values("skor").iloc[0]
                text += (
                    f" Menurut kelompok pendapatan, {hi_i['income_level_name']} rata-rata {hi_i['skor']:.2f} berbanding "
                    f"{lo_i['income_level_name']} {lo_i['skor']:.2f}."
                )
            text += " Rekomendasi: prioritaskan telaah faktor penyebab pada wilayah dan kelompok dengan skor terendah."
            insight_box(text)



    # [BARU] Sebaran kategori kebahagiaan (memakai DIM_HAPPINESS_BAND)
    if {"band_key", "band_label"}.issubset(data.columns) and data["band_label"].notna().any():
        section_heading(
            "Sebaran kategori kebahagiaan",
            "Setiap observasi dikelompokkan ke lima kategori (DIM_HAPPINESS_BAND) berdasarkan batas skor tetap, sehingga kategori dapat dibandingkan antartahun.",
        )
        band_years = sorted(data["year"].unique().tolist(), reverse=True)
        band_year = st.selectbox("Tahun yang ditampilkan", band_years, index=0, key="band_year")
        all_bands = data[["band_key", "band_label"]].dropna().drop_duplicates().sort_values("band_key")
        band_colors = dict(zip(all_bands["band_label"], HAPPINESS_SCALE))
        band_frame = data[data["year"] == band_year].dropna(subset=["band_label"])
        band_counts = (
            band_frame.groupby(["band_key", "band_label"], as_index=False)
            .agg(negara=("country_name", "nunique"))
            .sort_values("band_key")
        )
        with st.container(border=True):
            chart_heading(f"Jumlah negara per kategori — {band_year}", "Dari kategori terendah (kiri) ke tertinggi (kanan).")
            fig_band = px.bar(
                band_counts, x="band_label", y="negara", text="negara",
                color="band_label", color_discrete_map=band_colors,
                labels={"band_label": "", "negara": "Jumlah negara"},
            )
            fig_band.update_traces(textposition="outside", cliponaxis=False)
            fig_band.update_xaxes(categoryorder="array", categoryarray=list(all_bands["band_label"]))
            fig_band.update_layout(showlegend=False, xaxis_title="", yaxis_title="Jumlah negara", margin=dict(l=10, r=10, t=12, b=12))
            show_chart(fig_band, height=340)
        if not band_counts.empty:
            total_b = int(band_counts["negara"].sum())
            biggest = band_counts.sort_values("negara", ascending=False).iloc[0]
            top_two = list(all_bands["band_label"])[-2:]
            def top_share(year):
                frame = data[data["year"] == year].dropna(subset=["band_label"])
                n = frame["country_name"].nunique()
                return (frame[frame["band_label"].isin(top_two)]["country_name"].nunique() / n * 100) if n else float("nan")
            text = (
                f"Pada {band_year}, kategori terbanyak adalah {biggest['band_label']} ({int(biggest['negara'])} dari {total_b} negara)."
            )
            y0, y1 = int(min(band_years)), int(max(band_years))
            if y0 != y1 and len(top_two) == 2:
                text += (
                    f" Porsi negara di dua kategori tertinggi ({top_two[0]} dan {top_two[1]}) berubah dari {top_share(y0):.0f}% ({y0}) "
                    f"menjadi {top_share(y1):.0f}% ({y1}); cakupan negara berbeda tiap tahun sehingga bandingkan dengan hati-hati."
                )
            text += " Rekomendasi: gunakan filter wilayah atau pendapatan untuk melihat kelompok mana yang menumpuk di kategori rendah."
            insight_box(text)


# ============================================================
# TAB 2 — HAPPINESS TRENDS
# ============================================================
with tab_trend:
    section_heading(
        "Perubahan skor dari tahun ke tahun",
        "Gunakan grafik global untuk melihat arah perubahan, lalu pilih negara untuk melihat pola masing-masing.",
    )

    annual = (
        data.groupby("year", as_index=False)
        .agg(rata_rata_skor=("happiness_score", "mean"), jumlah_negara=("country_name", "nunique"))
        .sort_values("year")
    )
    with st.container(border=True):
        chart_heading("Tren rata-rata kebahagiaan global", "Jumlah negara ditampilkan pada informasi saat kursor diarahkan ke titik grafik.")
        fig_annual = px.line(
            annual,
            x="year",
            y="rata_rata_skor",
            markers=True,
            hover_data={"jumlah_negara": True, "rata_rata_skor": ":.2f"},
            labels={"year": "Tahun", "rata_rata_skor": "Rata-rata skor", "jumlah_negara": "Jumlah negara"},
        )
        fig_annual.update_traces(line=dict(color="#566E86", width=3), marker=dict(size=9, color="#C47D9C"))
        fig_annual.update_layout(showlegend=False, yaxis_title="Rata-rata skor", xaxis_title="Tahun")
        show_chart(fig_annual, height=360)

    st.caption(
        "Catatan: skor WHR merupakan rata-rata 3 tahun (Life evaluation, 3-year average), sehingga tren tampak lebih halus. "
        f"Sumbu Y dipotong ({annual['rata_rata_skor'].min():.2f}–{annual['rata_rata_skor'].max():.2f}) agar perubahan kecil terlihat; "
        f"jumlah negara berbeda tiap tahun ({int(annual['jumlah_negara'].min())}–{int(annual['jumlah_negara'].max())}) "
        "dan tahun 2013 tidak tersedia pada sumber WHR."
    )

    # [BARU] Insight untuk tren global
    if len(annual) >= 2:
        first_a, last_a = annual.iloc[0], annual.iloc[-1]
        delta_a = float(last_a["rata_rata_skor"] - first_a["rata_rata_skor"])
        insight_box(
            f"Rata-rata skor global bergerak dari {first_a['rata_rata_skor']:.2f} ({int(first_a['year'])}) ke "
            f"{last_a['rata_rata_skor']:.2f} ({int(last_a['year'])}), selisih {delta_a:+.2f} poin. Jumlah negara yang tercakup "
            f"berubah dari {int(first_a['jumlah_negara'])} ke {int(last_a['jumlah_negara'])}, sehingga sebagian perubahan dapat "
            "berasal dari perubahan komposisi negara, bukan perubahan skor negara yang sama. Rekomendasi: untuk kesimpulan yang "
            "adil, bandingkan negara yang sama lewat grafik perbandingan negara di bawah."
        )

    trend_countries = sorted(data["country_name"].dropna().astype(str).unique().tolist())
    compare_default = [c for c in ["Indonesia", "Finland", "Norway"] if c in trend_countries] or trend_countries[:1]
    nordic_list = [c for c in ["Denmark", "Finland", "Iceland", "Norway", "Sweden"] if c in trend_countries]

    def _set_nordic():
        st.session_state["compare_countries"] = list(nordic_list)

    def _set_default():
        st.session_state["compare_countries"] = list(compare_default)

    if "compare_countries" not in st.session_state:
        st.session_state["compare_countries"] = list(compare_default)
    # buang pilihan yang tidak ada lagi pada data terfilter (mis. setelah filter sidebar diubah)
    st.session_state["compare_countries"] = [c for c in st.session_state["compare_countries"] if c in trend_countries][:5]

    st.markdown("##### Bandingkan negara")
    btn_a, btn_b, _spacer = st.columns([1, 1, 4])
    btn_a.button("Negara Nordik", on_click=_set_nordic, key="btn_nordic", disabled=not nordic_list, width="stretch")
    btn_b.button("Pilihan awal", on_click=_set_default, key="btn_default", width="stretch")
    compare_selected = st.multiselect(
        "Negara yang dibandingkan (1–5)",
        trend_countries,
        max_selections=5,
        key="compare_countries",
        placeholder="Pilih negara",
    )
    st.caption("Daftar negara mengikuti filter di panel kiri. Tombol \"Negara Nordik\" mengisi Denmark, Finlandia, Islandia, Norwegia, dan Swedia yang tersedia.")
    if compare_selected:
        compare_data = (
            data[data["country_name"].isin(compare_selected)]
            .groupby(["country_name", "year"], as_index=False)["happiness_score"]
            .mean()
            .sort_values(["country_name", "year"])
        )
        with st.container(border=True):
            chart_heading("Perbandingan tren antarnegara", "Satu garis per negara; arahkan kursor untuk melihat skor tiap tahun.")
            fig_compare = px.line(
                compare_data,
                x="year",
                y="happiness_score",
                color="country_name",
                markers=True,
                labels={"year": "Tahun", "happiness_score": "Skor kebahagiaan", "country_name": "Negara"},
                color_discrete_sequence=["#6686A8", "#A56F89", "#8A9F70", "#C28A48", "#8C7AAE"],
            )
            fig_compare.update_traces(line=dict(width=3), marker=dict(size=8))
            fig_compare.update_layout(
                legend=dict(title_text="", orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
                xaxis_title="Tahun",
                yaxis_title="Skor kebahagiaan",
            )
            show_chart(fig_compare, height=380)
        changes = []
        for name, grp in compare_data.groupby("country_name"):
            grp = grp.sort_values("year")
            if len(grp) >= 2:
                changes.append((name, float(grp["happiness_score"].iloc[-1] - grp["happiness_score"].iloc[0]), int(grp["year"].iloc[0]), int(grp["year"].iloc[-1])))
        if len(changes) >= 2:
            top_c, low_c = max(changes, key=lambda c: c[1]), min(changes, key=lambda c: c[1])
            insight_box(
                f"Dari awal hingga akhir periode yang tersedia, perubahan skor terbesar ada pada {top_c[0]} "
                f"({top_c[1]:+.2f} poin, {top_c[2]}–{top_c[3]}) dan terkecil pada {low_c[0]} ({low_c[1]:+.2f} poin, "
                f"{low_c[2]}–{low_c[3]}). Rekomendasi: telusuri faktor penyebab di tab Ekonomi & Sosial pada negara yang skornya menurun."
            )
        elif len(changes) == 1:
            insight_box(
                f"Skor {changes[0][0]} berubah {changes[0][1]:+.2f} poin pada {changes[0][2]}–{changes[0][3]}. "
                "Tambahkan negara lain untuk melihat perbandingan."
            )
    else:
        st.info("Pilih minimal satu negara untuk melihat perbandingan.")

    # [BARU] Tren skor per wilayah (performa wilayah dari tahun ke tahun)
    if "region_name" in data.columns and data["region_name"].notna().any():
        reg_year = (
            data.dropna(subset=["region_name"])
            .groupby(["region_name", "year"], as_index=False)
            .agg(skor=("happiness_score", "mean"), negara=("country_name", "nunique"))
            .sort_values(["region_name", "year"])
        )
        with st.container(border=True):
            chart_heading("Tren skor rata-rata per wilayah", "Rata-rata antarnegara dalam wilayah per tahun; jumlah negara ada di informasi hover.")
            fig_reg = px.line(
                reg_year, x="year", y="skor", color="region_name", markers=True,
                hover_data={"negara": True, "skor": ":.2f"},
                labels={"year": "Tahun", "skor": "Rata-rata skor", "region_name": "Wilayah", "negara": "Jumlah negara"},
                color_discrete_sequence=["#6686A8", "#A56F89", "#8A9F70", "#C28A48", "#8C7AAE", "#55978F", "#C87563", "#7E8795"],
            )
            fig_reg.update_traces(line=dict(width=2.5), marker=dict(size=6))
            fig_reg.update_layout(
                legend=dict(title_text="", orientation="h", yanchor="top", y=-0.18, xanchor="left", x=0),
                xaxis_title="Tahun", yaxis_title="Rata-rata skor",
            )
            show_chart(fig_reg, height=420)
        reg_changes = []
        for name, grp in reg_year.groupby("region_name"):
            grp = grp.sort_values("year")
            if len(grp) >= 2 and int(grp["negara"].iloc[0]) >= 3 and int(grp["negara"].iloc[-1]) >= 3:
                reg_changes.append((name, float(grp["skor"].iloc[-1] - grp["skor"].iloc[0]), int(grp["year"].iloc[0]), int(grp["year"].iloc[-1])))
        if len(reg_changes) >= 2:
            up = max(reg_changes, key=lambda r: r[1])
            down = min(reg_changes, key=lambda r: r[1])
            insight_box(
                f"Di antara wilayah dengan minimal 3 negara pada awal dan akhir periode, kenaikan terbesar ada di {up[0]} "
                f"({up[1]:+.2f} poin, {up[2]}–{up[3]}) dan yang terendah di {down[0]} ({down[1]:+.2f} poin). "
                "Cakupan negara per wilayah dapat berbeda antartahun, sehingga sebagian perubahan bisa berasal dari komposisi negara. "
                "Rekomendasi: untuk wilayah yang skornya turun atau stagnan, telusuri negara penyebabnya lewat perbandingan negara di atas."
            )

    # Skor vs indikator ekonomi dalam satu negara (time-series dalam negara; relevan dengan Paradoks Easterlin)
    pair_options = {
        "gdp_per_kapita": ("GDP per kapita (US$)", "GDP per kapita"),
        "pengangguran": ("Pengangguran (%)", "pengangguran"),
        "inflasi": ("Inflasi (%)", "inflasi"),
    }
    pair_options = {k: v for k, v in pair_options.items() if k in data.columns}
    if pair_options:
        pc1, pc2 = st.columns(2)
        default_trend_idx = trend_countries.index("Indonesia") if "Indonesia" in trend_countries else 0
        selected_trend_country = pc1.selectbox(
            "Negara untuk analisis skor dan indikator ekonomi",
            trend_countries,
            index=default_trend_idx,
            key="trend_country",
        )
        pair_ind = pc2.selectbox(
            "Indikator ekonomi",
            list(pair_options),
            format_func=lambda k: pair_options[k][0],
            key="pair_indicator",
        )
        ind_axis_label, ind_name = pair_options[pair_ind]
        pair = (
            data[data["country_name"] == selected_trend_country]
            .groupby("year", as_index=False)
            .agg(skor=("happiness_score", "mean"), nilai=(pair_ind, "mean"))
            .dropna(subset=["skor", "nilai"])
            .sort_values("year")
        )
        with st.container(border=True):
            chart_heading(
                f"Skor dan {ind_name} — {selected_trend_country}",
                f"Garis kiri: skor kebahagiaan. Garis putus-putus kanan: {ind_axis_label}.",
            )
            if len(pair) >= 2:
                v_lo, v_hi = float(pair["nilai"].min()), float(pair["nilai"].max())
                raw_step = (v_hi - v_lo) / 5 if v_hi - v_lo > 0 else 1.0
                magnitude = 10 ** math.floor(math.log10(raw_step))
                v_step = next(m * magnitude for m in (1, 2, 2.5, 5, 10) if m * magnitude >= raw_step)
                v_tick0 = math.floor(v_lo / v_step) * v_step
                fig_pair = go.Figure()
                fig_pair.add_trace(go.Scatter(x=pair["year"], y=pair["skor"], name="Skor kebahagiaan", mode="lines+markers",
                                              line=dict(color="#9A5D78", width=3), marker=dict(size=8)))
                fig_pair.add_trace(go.Scatter(x=pair["year"], y=pair["nilai"], name=ind_axis_label, mode="lines+markers", yaxis="y2",
                                              line=dict(color="#C28A48", width=3, dash="dot"), marker=dict(size=8)))
                fig_pair.update_layout(
                    xaxis_title="Tahun",
                    yaxis=dict(title="Skor kebahagiaan"),
                    yaxis2=dict(title=ind_axis_label, overlaying="y", side="right", showgrid=False, tickmode="linear", tick0=v_tick0, dtick=v_step,
                                tickformat=",.0f" if pair_ind == "gdp_per_kapita" else ",.1f"),
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
                )
                show_chart(fig_pair, height=360)
                n_pair = len(pair)
                rho_c = pair["skor"].rank().corr(pair["nilai"].rank()) if n_pair >= 4 else float("nan")
                first_row, last_row = pair.iloc[0], pair.iloc[-1]
                score_change = float(last_row["skor"] - first_row["skor"])
                if pair_ind == "gdp_per_kapita":
                    ind_change = (last_row["nilai"] / first_row["nilai"] - 1) * 100 if first_row["nilai"] else float("nan")
                    change_text = f"{ind_change:+.0f}%"
                else:
                    ind_change = float(last_row["nilai"] - first_row["nilai"])
                    change_text = f"{ind_change:+.1f} poin persentase"
                if pd.isna(rho_c) or pd.isna(ind_change):
                    insight_box(
                        f"Untuk {selected_trend_country} hanya ada {n_pair} tahun data lengkap, sehingga korelasi belum dapat dihitung secara wajar "
                        "(minimal 4 tahun). Rekomendasi: perluas rentang tahun pada filter atau pilih negara lain."
                    )
                else:
                    extra = ""
                    if pair_ind == "gdp_per_kapita":
                        if ind_change >= 10 and score_change <= 0.1:
                            extra = " GDP naik tetapi skor nyaris tidak berubah atau turun, pola yang sejalan dengan Paradoks Easterlin."
                        elif ind_change >= 10:
                            extra = " GDP dan skor sama-sama naik, sehingga pada negara ini tidak tampak pola Paradoks Easterlin."
                    insight_box(
                        f"Di {selected_trend_country}, dari {int(first_row['year'])} ke {int(last_row['year'])} {ind_name} berubah "
                        f"{change_text} dan skor {score_change:+.2f} poin (Spearman ρ = {rho_c:+.2f}, hubungan "
                        f"{correlation_strength(rho_c)}, {n_pair} tahun).{extra} Dengan jumlah tahun sesedikit ini, nilai ρ mudah berubah oleh satu atau dua titik, "
                        "dan dua deret yang sama-sama bertren mudah tampak berkorelasi. Tafsirkan sebagai petunjuk awal, bukan bukti sebab-akibat."
                    )
            else:
                st.info("Data skor dan indikator belum cukup untuk negara ini pada filter aktif.")


# ============================================================
# TAB 3 — ECONOMIC AND SOCIAL ANALYSIS
# ============================================================
with tab_economy:
    section_heading(
        "Ekonomi dan faktor sosial",
        "Bagian ini menunjukkan pola hubungan dan kontribusi yang tersedia. Hubungan statistik tidak otomatis membuktikan sebab-akibat.",
    )

    # Faktor penentu perbedaan kebahagiaan antarnegara (dekomposisi selisih kelompok atas vs bawah)
    driver_result = compute_driver_shares(data)
    if driver_result is not None:
        driver_df, total_gap, n_top, n_low, year_min, year_max = driver_result
        with st.container(border=True):
            chart_heading(
                "Faktor apa yang paling membedakan negara bahagia dan kurang bahagia?",
                f"Selisih rata-rata skor {total_gap:.2f} poin antara {n_top} negara teratas dan {n_low} negara terbawah "
                f"(25% atas vs 25% bawah, data lengkap {year_min}–{year_max}) dibagi ke tiap komponen skor WHR.",
            )
            fig_driver = px.bar(
                driver_df, x="Persen", y="Faktor", orientation="h", color="Faktor",
                color_discrete_map=DRIVER_COLORS, text="Persen",
            )
            fig_driver.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False, hovertemplate="%{y}: %{x:.1f}% dari selisih skor<extra></extra>")
            fig_driver.update_yaxes(categoryorder="array", categoryarray=list(driver_df["Faktor"])[::-1], automargin=True)
            fig_driver.update_layout(
                showlegend=False, xaxis_title="Porsi selisih skor (%)", yaxis_title="",
                margin=dict(l=10, r=50, t=12, b=12),
            )
            fig_driver.update_xaxes(range=[min(0.0, float(driver_df["Persen"].min())) - 5, float(driver_df["Persen"].max()) * 1.15])
            show_chart(fig_driver, height=380)
            named = driver_df[driver_df["Faktor"] != RESIDUAL_LABEL]
            residual_share = float(driver_df.loc[driver_df["Faktor"] == RESIDUAL_LABEL, "Persen"].iloc[0])
            if len(named) >= 2:
                first, second = named.iloc[0], named.iloc[1]
                insight_box(
                    f"{first['Faktor']} menjelaskan {first['Persen']:.0f}% dan {second['Faktor']} {second['Persen']:.0f}% "
                    f"dari selisih skor antara negara teratas dan terbawah; sekitar {residual_share:.0f}% tidak dijelaskan "
                    "keenam faktor. Rekomendasi: prioritaskan analisis dan kebijakan pada dua faktor teratas, dengan catatan "
                    "faktor-faktor ini saling berkaitan sehingga bukan pengaruh yang berdiri sendiri dan bukan bukti sebab-akibat."
                )
        st.caption(
            "Tidak terjelaskan (residual): bagian skor yang tidak bisa dijelaskan oleh keenam faktor. Di WHR bagian ini digabung dengan "
            "nilai dasar \"Dystopia\" yang sama untuk semua negara, sehingga selisih antarnegara pada komponen ini murni residual. "
            "Cara membaca: nilai dihitung dari komponen skor WHR (hasil estimasi statistik), bukan eksperimen. "
            "Porsi besar berarti faktor itu paling banyak membedakan kedua kelompok negara, bukan terbukti menyebabkan kebahagiaan."
        )
    else:
        st.info("Data enam faktor WHR belum cukup (minimal 8 negara dengan data lengkap) untuk menguraikan faktor penentu pada filter ini.")

    col_scatter, col_economic = st.columns([1.2, 1], gap="large")
    with col_scatter:
        with st.container(border=True):
            scatter_options = {
                "gdp_per_kapita": ("GDP per kapita (US$)", True),
                "pengangguran": ("Pengangguran (%)", False),
                "inflasi": ("Inflasi (%)", False),
            }
            available_x = {k: v for k, v in scatter_options.items() if k in data.columns}
            if "happiness_score" not in data.columns or not available_x:
                chart_heading("Indikator ekonomi dan kebahagiaan", "Pasangan indikator ekonomi dan skor kebahagiaan.")
                st.info("Kolom indikator ekonomi atau skor kebahagiaan tidak ditemukan pada Data Mart.")
            else:
                x_col = st.radio(
                    "Bandingkan skor kebahagiaan dengan",
                    list(available_x),
                    format_func=lambda key: {"gdp_per_kapita": "GDP per kapita", "pengangguran": "Pengangguran", "inflasi": "Inflasi"}.get(key, key),
                    horizontal=True,
                    key="scatter_x",
                )
                x_label, use_log = available_x[x_col]
                chart_heading(
                    f"{x_label} dan kebahagiaan",
                    "Setiap titik mewakili satu observasi negara-tahun"
                    + ("; sumbu X menggunakan skala logaritmik." if use_log else "."),
                )
                scatter_data = data.dropna(subset=[x_col, "happiness_score"]).copy()
                if use_log:
                    scatter_data = scatter_data[scatter_data[x_col] > 0]

                if scatter_data.empty:
                    st.info("Belum ada pasangan nilai indikator dan skor kebahagiaan yang valid pada filter ini.")
                else:
                    # Rentang sumbu X dikunci agar titik bergerak tanpa lompatan skala.
                    if use_log:
                        x_range = [math.log10(scatter_data[x_col].min() * 0.8), math.log10(scatter_data[x_col].max() * 1.25)]
                        hidden_points = 0
                    else:
                        # Pangkas ke persentil 1-99 agar nilai ekstrem (mis. hiperinflasi) tidak menutupi pola.
                        low, high = scatter_data[x_col].quantile([0.01, 0.99])
                        pad = (high - low) * 0.08 or 1.0
                        x_range = [float(low - pad), float(high + pad)]
                        hidden_points = int((~scatter_data[x_col].between(x_range[0], x_range[1])).sum())

                    scatter_args = {
                        "data_frame": scatter_data,
                        "x": x_col,
                        "y": "happiness_score",
                        "hover_name": "country_name",
                        "log_x": use_log,
                        "labels": {x_col: x_label, "happiness_score": "Skor kebahagiaan"},
                    }
                    animate = scatter_data["year"].nunique() > 1
                    if animate:
                        scatter_data = scatter_data.sort_values(["year", "country_name"])
                        scatter_args["data_frame"] = scatter_data
                        scatter_args["animation_frame"] = "year"
                        scatter_args["animation_group"] = "country_name"
                        scatter_args["range_y"] = [scatter_data["happiness_score"].min() - 0.3, scatter_data["happiness_score"].max() + 0.3]
                        scatter_args["labels"]["year"] = "Tahun"
                    if "region_name" in scatter_data.columns and scatter_data["region_name"].notna().any():
                        scatter_args["color"] = "region_name"
                        scatter_args["color_discrete_sequence"] = [
                            "#6686A8", "#A56F89", "#8A9F70", "#C28A48",
                            "#8C7AAE", "#55978F", "#C87563", "#7E8795",
                        ]
                    fig_scatter = px.scatter(**scatter_args)
                    marker_style = dict(size=9, opacity=.78, line=dict(width=.5, color="#FFFFFF"))
                    fig_scatter.update_traces(marker=marker_style)
                    for frame in fig_scatter.frames:  # gaya juga harus diterapkan ke tiap frame animasi
                        for trace in frame.data:
                            trace.update(marker=marker_style)
                    fig_scatter.update_layout(
                        legend=dict(title_text="Wilayah", orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
                        xaxis_title=x_label + (" (skala log)" if use_log else ""),
                        yaxis_title="Skor kebahagiaan",
                    )
                    fig_scatter.update_xaxes(range=x_range)  # sumbu log memakai satuan log10
                    if use_log:
                        fig_scatter.update_xaxes(
                            tickvals=[500, 1000, 2000, 5000, 10000, 20000, 50000, 100000],
                            ticktext=["500", "1K", "2K", "5K", "10K", "20K", "50K", "100K"],
                        )
                    if animate and fig_scatter.layout.updatemenus:
                        button = fig_scatter.layout.updatemenus[0].buttons[0]
                        button.args[1]["frame"]["duration"] = 900
                        button.args[1]["transition"]["duration"] = 600
                        fig_scatter.layout.sliders[0].currentvalue.prefix = "Tahun: "
                    show_chart(fig_scatter, height=560 if animate else 430)

                    # Korelasi Spearman = korelasi Pearson pada peringkat (tanpa butuh scipy).
                    rho = scatter_data[x_col].rank().corr(scatter_data["happiness_score"].rank())
                    caption = (
                        f"Korelasi Spearman (gabungan semua tahun pada filter): ρ = {rho:+.2f}, n = {len(scatter_data):,}. "
                        "Ini ukuran asosiasi, bukan bukti sebab-akibat."
                    )
                    if hidden_points:
                        caption += f" {hidden_points:,} titik di luar rentang sumbu (persentil 1–99) tidak tampil pada grafik."
                    st.caption(caption)
                    insight_box(
                        f"Pada filter ini, hubungan {x_label} dengan skor kebahagiaan bersifat {correlation_strength(rho)} dan "
                        f"{'positif' if rho > 0 else 'negatif'} (ρ = {rho:+.2f}). Rekomendasi: jadikan petunjuk awal untuk analisis "
                        "lanjutan, bukan bukti sebab-akibat."
                    )

    with col_economic:
        economic_charts = [
            ("inflasi", "Tren inflasi", "Median inflasi (%)", "#C16F83"),
            ("pengangguran", "Tren pengangguran", "Median pengangguran (%)", "#5B8790"),
        ]
        for field, title, y_label, color in economic_charts:
            with st.container(border=True):
                chart_heading(title, "Median antarnegara per tahun; tahan terhadap nilai ekstrem seperti hiperinflasi.")
                if field not in data.columns:
                    st.info(f"Kolom {field} tidak tersedia pada Data Mart.")
                    continue
                annual_economic = data.groupby("year", as_index=False)[field].median().dropna(subset=[field])
                if annual_economic.empty:
                    st.info(f"Belum ada nilai {field} yang tersedia pada filter ini.")
                    continue
                fig_economic = px.line(
                    annual_economic,
                    x="year",
                    y=field,
                    markers=True,
                    labels={"year": "Tahun", field: y_label},
                )
                fig_economic.update_traces(line=dict(color=color, width=3), marker=dict(size=7, color="#D8B86D"))
                fig_economic.update_layout(showlegend=False, xaxis_title="Tahun", yaxis_title=y_label)
                show_chart(fig_economic, height=205)
                if len(annual_economic) >= 3:
                    first_e, last_e = annual_economic.iloc[0], annual_economic.iloc[-1]
                    peak_e = annual_economic.loc[annual_economic[field].idxmax()]
                    low_e = annual_economic.loc[annual_economic[field].idxmin()]
                    insight_box(
                        f"Median {field} antarnegara bergerak dari {first_e[field]:.1f}% ({int(first_e['year'])}) ke {last_e[field]:.1f}% "
                        f"({int(last_e['year'])}); puncaknya {peak_e[field]:.1f}% pada {int(peak_e['year'])} dan terendah {low_e[field]:.1f}% "
                        f"pada {int(low_e['year'])}. Rekomendasi: bandingkan dengan filter wilayah atau pendapatan untuk melihat apakah pola ini "
                        "merata atau hanya terjadi pada kelompok tertentu."
                    )

    st.markdown("### Enam faktor kontribusi World Happiness Report")
    st.markdown(
        '<div class="section-help">Nilai rata-rata dihitung dari data yang tersedia untuk setiap faktor. Jumlah observasi dapat berbeda karena kelengkapan data tidak sama.</div>',
        unsafe_allow_html=True,
    )
    factor_labels: Dict[str, str] = {
        "explained_log_gdp_per_capita": "GDP per kapita",
        "explained_social_support": "Dukungan sosial",
        "explained_healthy_life_expectancy": "Harapan hidup sehat",
        "explained_freedom": "Kebebasan memilih",
        "explained_generosity": "Kemurahan hati",
        "explained_perceptions_of_corruption": "Persepsi korupsi",
    }
    factor_color_map = {  # selaras dengan warna kartu faktor di atasnya
        "GDP per kapita": "#D9B84A",
        "Dukungan sosial": "#D88BB0",
        "Harapan hidup sehat": "#8FAA5B",
        "Kebebasan memilih": "#6F8FD0",
        "Kemurahan hati": "#9B82C4",
        "Persepsi korupsi": "#E0966A",
    }
    available_factor_columns = [column for column in factor_labels if column in data.columns]
    if available_factor_columns:
        factor_rows = []
        for column in available_factor_columns:
            values = pd.to_numeric(data[column], errors="coerce")
            factor_rows.append(
                {
                    "Faktor": factor_labels[column],
                    "Rata-rata kontribusi": values.mean(),
                    "Observasi tersedia": int(values.notna().sum()),
                }
            )
        factor_data = pd.DataFrame(factor_rows).dropna(subset=["Rata-rata kontribusi"])
        if not factor_data.empty:
            factor_data = factor_data.sort_values("Rata-rata kontribusi", ascending=False)
            with st.container(border=True):
                chart_heading("Perbandingan kontribusi enam faktor", "Diurutkan dari kontribusi terbesar; warna sama dengan kartu faktor di atas.")
                fig_factor = px.bar(
                    factor_data,
                    x="Rata-rata kontribusi",
                    y="Faktor",
                    orientation="h",
                    color="Faktor",
                    color_discrete_map=factor_color_map,
                    text="Rata-rata kontribusi",
                    hover_data={"Observasi tersedia": True},
                    labels={"Rata-rata kontribusi": "Rata-rata kontribusi", "Faktor": "Faktor"},
                )
                fig_factor.update_traces(texttemplate="%{text:.2f}", textposition="outside", cliponaxis=False)
                fig_factor.update_yaxes(categoryorder="array", categoryarray=list(factor_data["Faktor"])[::-1])  # terbesar di atas
                fig_factor.update_layout(showlegend=False, xaxis_title="Rata-rata kontribusi", yaxis_title="", margin=dict(l=10, r=55, t=12, b=12))
                show_chart(fig_factor, height=360)
                insight_box(
                    f"Faktor dengan kontribusi rata-rata terbesar adalah {factor_data.iloc[0]['Faktor']} "
                    f"({factor_data.iloc[0]['Rata-rata kontribusi']:.2f}) dan terkecil {factor_data.iloc[-1]['Faktor']} "
                    f"({factor_data.iloc[-1]['Rata-rata kontribusi']:.2f}). Nilai ini menggambarkan besar komponen penjelas pada skor, "
                    "bukan penyebab langsung; telaah per wilayah lewat filter di sidebar."
                )
        else:
            st.info("Belum ada nilai faktor kontribusi yang tersedia pada filter ini.")
    else:
        st.info("Kolom faktor kontribusi WHR tidak ditemukan pada Data Mart.")


# ============================================================
# TAB 4 — DATA EXPLORER
# ============================================================
with tab_data:
    section_heading(
        "Jelajahi data negara dan tahun",
        "Tabel menampilkan atribut yang berasal dari view Data Mart. Pilih kolom yang diperlukan atau unduh seluruh kolom dalam format CSV.",
    )

    display_column_labels: Dict[str, str] = {
        "fact_happiness_key": "Kunci Fakta Kebahagiaan",
        "country_key": "Kunci Negara",
        "iso3": "Kode ISO3",
        "country_name": "Negara",
        "region_name": "Wilayah",
        "income_level_name": "Kelompok Pendapatan",
        "year": "Tahun",
        "happiness_score": "Skor Kebahagiaan",
        "happiness_rank": "Peringkat Kebahagiaan",
        "lower_whisker": "Batas Bawah Skor",
        "upper_whisker": "Batas Atas Skor",
        "dystopia_residual": "Dystopia Residual",
        "gdp_per_kapita": "GDP per Kapita (US$)",
        "pengangguran": "Pengangguran",
        "inflasi": "Inflasi",
        "explained_log_gdp_per_capita": "Kontribusi GDP per Kapita",
        "explained_social_support": "Kontribusi Dukungan Sosial",
        "explained_healthy_life_expectancy": "Kontribusi Harapan Hidup Sehat",
        "explained_freedom": "Kontribusi Kebebasan",
        "explained_generosity": "Kontribusi Kemurahan Hati",
        "explained_perceptions_of_corruption": "Kontribusi Persepsi Korupsi",
        "populasi": "Populasi",
        "band_key": "Kunci Kategori",
        "band_label": "Kategori Kebahagiaan",
    }
    preferred_order = list(display_column_labels.keys())
    available_raw_columns = [col for col in preferred_order if col in data.columns]
    # Include any additional columns from the view rather than silently hiding them.
    extra_columns = [col for col in data.columns if col not in available_raw_columns]
    all_display_columns = available_raw_columns + extra_columns
    display_labels = {col: display_column_labels.get(col, col) for col in all_display_columns}

    st.caption(f"Jumlah data sesuai filter: {len(data):,} baris · {data['country_name'].nunique():,} negara · {data['year'].nunique():,} tahun")

    all_labels = [display_labels[col] for col in all_display_columns]
    factor_cols = [c for c in all_display_columns if c.startswith("explained_")]
    presets = {
        "Ringkas": [
            "country_name", "year", "happiness_score", "happiness_rank",
            "gdp_per_kapita", "pengangguran", "inflasi", "region_name", "income_level_name",
        ],
        "Faktor WHR": ["country_name", "year", "happiness_score"] + factor_cols,
        "Semua kolom": all_display_columns,
    }
    preset = st.radio("Tampilan tabel", list(presets), horizontal=True, key="table_preset")
    preset_labels = [display_labels[c] for c in presets[preset] if c in display_labels]
    with st.expander("Atur kolom secara manual"):
        selected_display_labels = st.multiselect(
            "Kolom yang ditampilkan",
            options=all_labels,
            default=preset_labels,
            key=f"table_columns_{preset}",  # key per preset agar default ikut berganti
        )
    label_to_col = {label: col for col, label in display_labels.items()}
    selected_raw_columns = [label_to_col[label] for label in selected_display_labels if label in label_to_col]
    if not selected_raw_columns:
        st.info("Pilih minimal satu kolom untuk menampilkan tabel.")
    else:
        display_data = data[selected_raw_columns].copy()
        display_data = display_data.rename(columns={col: display_labels[col] for col in selected_raw_columns})
        sort_columns = [col for col in ["Tahun", "Negara"] if col in display_data.columns]
        if sort_columns:
            display_data = display_data.sort_values(sort_columns, ascending=[False, True][:len(sort_columns)])

        number_formats = {
            "Skor Kebahagiaan": "%.3f",
            "Batas Bawah Skor": "%.3f",
            "Batas Atas Skor": "%.3f",
            "Dystopia Residual": "%.3f",
            "GDP per Kapita (US$)": "$%.2f",
            "Pengangguran": "%.2f",
            "Inflasi": "%.2f",
            "Kontribusi GDP per Kapita": "%.3f",
            "Kontribusi Dukungan Sosial": "%.3f",
            "Kontribusi Harapan Hidup Sehat": "%.3f",
            "Kontribusi Kebebasan": "%.3f",
            "Kontribusi Kemurahan Hati": "%.3f",
            "Kontribusi Persepsi Korupsi": "%.3f",
            "Populasi": "%.0f",
        }
        column_config = {}
        for label, fmt in number_formats.items():
            if label in display_data.columns:
                column_config[label] = st.column_config.NumberColumn(label, format=fmt)
        st.dataframe(
            display_data,
            width="stretch",
            height=560,
            hide_index=True,
            column_config=column_config,
        )
        st.caption('Sel yang tampil "None" berarti data tidak tersedia di sumber (NULL), bukan error.')

    with st.expander("Periksa kelengkapan data"):
        completeness = pd.DataFrame(
            {
                "Kolom": data.columns,
                "Nilai tersedia": [int(data[col].notna().sum()) for col in data.columns],
                "Nilai kosong": [int(data[col].isna().sum()) for col in data.columns],
                "Kelengkapan (%)": [round(float(data[col].notna().mean() * 100), 1) for col in data.columns],
            }
        ).sort_values("Kelengkapan (%)", ascending=True)
        st.dataframe(completeness, width="stretch", hide_index=True, height=330)
        st.caption("Nilai kosong dipertahankan sebagai NULL karena tidak semua indikator tersedia untuk setiap negara dan tahun.")

    st.download_button(
        "⬇ Unduh seluruh data hasil filter (CSV)",
        data=data.to_csv(index=False).encode("utf-8-sig"),
        file_name="global_happiness_data_filtered.csv",
        mime="text/csv",
    )


# ============================================================
# TAB 5 — DATA QUALITY AND LINEAGE  [BARU]
#   Bukti validasi Source -> DWH -> Dasbor, lineage, dan akses (RBAC).
#   Memakai seluruh data view (tanpa filter sidebar) agar angkanya bisa dicocokkan dengan sumber.
# ============================================================
with tab_quality:
    section_heading(
        "Kualitas data, validasi, dan lineage",
        "Bagian ini membuktikan bahwa angka di dasbor sama dengan sumber, menunjukkan asal data tiap lapisan, dan akun database yang dipakai. "
        "Semua angka di sini dihitung dari seluruh isi view, tidak terpengaruh filter di panel kiri.",
    )

    # --- 1. Validasi rekonsiliasi ---
    years_present = sorted(df["year"].unique().tolist())
    year_min_v, year_max_v = int(min(years_present)), int(max(years_present))
    validation = pd.DataFrame(
        [
            ("Jumlah baris (negara × tahun)", f"{EXPECTED_ROWS:,}", f"{raw_rows:,}", raw_rows == EXPECTED_ROWS),
            ("Jumlah negara unik", f"{EXPECTED_COUNTRIES:,}", f"{df['country_name'].nunique():,}", df["country_name"].nunique() == EXPECTED_COUNTRIES),
            ("Rentang tahun", f"{EXPECTED_YEAR_MIN}–{EXPECTED_YEAR_MAX}", f"{year_min_v}–{year_max_v}", (year_min_v, year_max_v) == (EXPECTED_YEAR_MIN, EXPECTED_YEAR_MAX)),
            ("Tahun 2013 tidak ada di sumber WHR", "Tidak ada", "Tidak ada" if 2013 not in years_present else "Ada", 2013 not in years_present),
            ("Baris tanpa negara/tahun/skor valid", "0", f"{raw_rows - len(df):,}", raw_rows - len(df) == 0),
            ("Duplikat pasangan negara-tahun", "0", f"{int(df.duplicated(['country_name', 'year']).sum()):,}", int(df.duplicated(['country_name', 'year']).sum()) == 0),
        ],
        columns=["Pemeriksaan", "Nilai acuan sumber", "Nilai di dasbor", "ok"],
    )
    validation["Status"] = validation["ok"].map({True: "✅ Sesuai", False: "⚠️ Berbeda"})
    n_ok = int(validation["ok"].sum())
    with st.container(border=True):
        chart_heading(
            "Rekonsiliasi Source → DWH → Dasbor",
            "Nilai acuan berasal dari berkas WHR 2026 dan laporan UTS. Status Berbeda berarti perlu ditelusuri sebelum angka dipakai.",
        )
        st.dataframe(validation.drop(columns=["ok"]), width="stretch", hide_index=True)
    if n_ok == len(validation):
        insight_box(
            f"Semua {len(validation)} pemeriksaan sesuai: jumlah baris, negara, rentang tahun, dan keunikan data di dasbor sama dengan sumber. "
            "Artinya tidak ada baris yang hilang atau ganda sepanjang jalur sumber ke gudang data ke dasbor. "
            "Rekomendasi: jalankan ulang pemeriksaan ini setiap kali ETL dijalankan dan simpan hasilnya sebagai bukti audit."
        )
    else:
        beda = validation.loc[~validation["ok"], "Pemeriksaan"].tolist()
        insight_box(
            f"{len(validation) - n_ok} dari {len(validation)} pemeriksaan berbeda dari acuan: {'; '.join(beda)}. "
            "Kemungkinan penyebabnya ETL belum dijalankan penuh, view memfilter data, atau nilai acuan perlu diperbarui. "
            "Rekomendasi: bandingkan dengan jumlah baris di tabel fakta dan tabel staging sebelum memakai angka dasbor."
        )

    # --- 2. Kelengkapan data ---
    comp = pd.DataFrame(
        {
            "Kolom": df.columns,
            "Kelengkapan (%)": [round(float(df[c].notna().mean() * 100), 1) for c in df.columns],
            "Nilai kosong": [int(df[c].isna().sum()) for c in df.columns],
        }
    ).sort_values("Kelengkapan (%)", ascending=True)
    incomplete = comp[comp["Kelengkapan (%)"] < 100]
    with st.container(border=True):
        chart_heading("Kolom dengan nilai kosong", "Nilai kosong dipertahankan sebagai NULL (tidak diimputasi), sesuai desain UTS. Hanya kolom yang tidak lengkap yang ditampilkan.")
        if incomplete.empty:
            st.success("Semua kolom pada view terisi lengkap.")
        else:
            fig_comp = px.bar(
                incomplete.sort_values("Kelengkapan (%)", ascending=False),
                x="Kelengkapan (%)", y="Kolom", orientation="h", text="Kelengkapan (%)",
                hover_data={"Nilai kosong": True},
            )
            fig_comp.update_traces(marker_color="#C28A48", texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
            fig_comp.update_yaxes(automargin=True)
            fig_comp.update_layout(showlegend=False, xaxis_title="Kelengkapan (%)", yaxis_title="", margin=dict(l=10, r=50, t=12, b=12))
            fig_comp.update_xaxes(range=[0, 112])
            show_chart(fig_comp, height=max(240, 34 * len(incomplete) + 70))
    if not incomplete.empty:
        worst = incomplete.iloc[0]
        insight_box(
            f"{len(comp[comp['Kelengkapan (%)'] < 100])} dari {len(comp)} kolom memiliki nilai kosong; yang paling jarang terisi adalah "
            f"{worst['Kolom']} ({worst['Kelengkapan (%)']:.1f}% terisi). Ini wajar karena faktor penjelas WHR dan indikator World Bank "
            "tidak tersedia untuk semua negara dan tahun. Rekomendasi: tampilkan jumlah observasi di setiap analisis (seperti pada kartu faktor) "
            "dan jangan menafsirkan nilai kosong sebagai nol."
        )

    # --- 3. Lineage ---
    lineage = pd.DataFrame(
        [
            ("1. Sumber", "WHR26_Data_Figure_2_1.xlsx; World Bank Indicators API", "Skor kebahagiaan, enam faktor penjelas; GDP per kapita, pengangguran, inflasi, populasi", "Berkas asli tidak diubah"),
            ("2. Staging", "stg_schema", "Salinan mentah hasil Extract", "Salinan apa adanya, tanpa transformasi"),
            ("3. Integrasi", "int_schema", "Pembersihan dan standardisasi (ISO3, nama negara, Swaziland = Eswatini)", "Nilai kosong dipertahankan sebagai NULL"),
            ("4. Data warehouse", "edw_schema", "6 dimensi dan 4 fakta (Galaxy Schema Kimball)", "Kunci surrogate; relasi dimensi-fakta"),
            ("5. Data mart", "mart_schema.vw_global_happiness_dashboard", "View yang dibaca dasbor", "Akses hanya baca (SELECT)"),
            ("6. Dasbor", "Streamlit + Plotly (app.py)", "KPI, peta, tren, analisis faktor", "Tidak mengubah data; hanya membaca view"),
        ],
        columns=["Lapisan", "Objek", "Isi", "Aturan kualitas"],
    )
    with st.container(border=True):
        chart_heading("Lineage: dari sumber sampai dasbor", "Alur Extract → Staging → Transform → Load sesuai laporan UTS.")
        st.dataframe(lineage, width="stretch", hide_index=True)
    st.caption(
        "Tabel lineage mengikuti rancangan UTS. Pastikan nama skema dan objek sama dengan database yang berjalan setelah migrasi dilakukan."
    )

    # --- 4. Akses (RBAC) ---
    db_user = os.getenv("DB_USER", "postgres")
    with st.container(border=True):
        chart_heading("Akses database (RBAC)", "Prinsip least privilege: dasbor memakai akun yang hanya boleh membaca data mart.")
        rbac_ok = db_user != "postgres"
        st.markdown(
            f"**Akun koneksi saat ini:** `{db_user}`  \n"
            + ("✅ Bukan akun superuser; dasbor berjalan dengan hak minimal." if rbac_ok
               else "⚠️ Dasbor masih memakai akun `postgres` (superuser). Ganti `DB_USER` di `.env` ke akun khusus baca, mis. `dashboard_ro`.")
        )
    insight_box(
        ("Dasbor terhubung dengan akun khusus baca, sehingga kebocoran kredensial tidak memberi akses ubah atau hapus data. "
         if rbac_ok else
         "Dasbor terhubung dengan akun superuser, sehingga kredensial yang bocor bisa dipakai mengubah atau menghapus data. ")
        + "Rekomendasi: simpan kredensial hanya di .env atau pengelola rahasia (bukan di GitHub) dan tinjau hak akses secara berkala."
    )


# ============================================================
# 11. FOOTER
# ============================================================
st.divider()
st.markdown(
    '<div class="footer-note">GLOBAL HAPPINESS INTELLIGENCE · WORLD HAPPINESS REPORT & WORLD BANK · ACADEMIC BUSINESS INTELLIGENCE PROJECT</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="footer-note">Nilai kosong menunjukkan data yang tidak tersedia pada sumber. Hubungan antarindikator tidak otomatis menunjukkan hubungan sebab-akibat.</div>',
    unsafe_allow_html=True,
)
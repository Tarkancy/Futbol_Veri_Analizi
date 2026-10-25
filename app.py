import io
import urllib.parse
from datetime import datetime
import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import re
import unicodedata
from sklearn.metrics.pairwise import cosine_similarity
from statsbombpy import sb
import streamlit as st

# --- STREAMLIT SAYFA YAPILANDIRMASI ---
st.set_page_config(
    page_title='Futbol Analiz Stüdyosu',
    layout='wide',
    page_icon='⚽',
    initial_sidebar_state='collapsed',
)

# --- AÇIK VERİ TURNUVA HARİTASI (GÜNCEL VE ÇALIŞANLAR) ---
COMPETITIONS = {
    '🏆 FIFA Dünya Kupası 2022': {'comp_id': 43, 'season_id': 106},
    '🏆 FIFA Dünya Kupası 2018': {'comp_id': 43, 'season_id': 3},
    '🇪🇺 UEFA EURO 2024': {'comp_id': 55, 'season_id': 282},
    '🇪🇺 UEFA EURO 2020': {'comp_id': 55, 'season_id': 43},
    '🌎 CONMEBOL Copa América 2024': {'comp_id': 223, 'season_id': 282},
    '🌎 CONMEBOL Copa América 2021': {'comp_id': 223, 'season_id': 102},
}

# --- TURNUVA TANITIM BİLGİLERİ ---
TOURNAMENT_INFO = {
    '🏆 FIFA Dünya Kupası 2022': {
        'title': 'FIFA Dünya Kupası 2022', 'subtitle': 'Katar', 'tag': 'FIFA WORLD CUP',
        'date': '20 Kasım – 18 Aralık 2022', 'teams': '32 takım', 'matches': '64 maç',
        'champion': 'Argentina', 'champion_display': 'Arjantin',
        'description': 'Katar’da düzenlenen 22. FIFA Dünya Kupası. Arjantin finalde Fransa’yı geçerek turnuvayı kazandı.',
        'image': 'https://commons.wikimedia.org/wiki/Special:FilePath/Lusail_Stadium_2022.jpg',
    },
    '🏆 FIFA Dünya Kupası 2018': {
        'title': 'FIFA Dünya Kupası 2018', 'subtitle': 'Rusya', 'tag': 'FIFA WORLD CUP',
        'date': '14 Haziran – 15 Temmuz 2018', 'teams': '32 takım', 'matches': '64 maç',
        'champion': 'France', 'champion_display': 'Fransa',
        'description': 'Rusya’nın ev sahipliği yaptığı 21. FIFA Dünya Kupası. Fransa finalde Hırvatistan’ı yenerek şampiyon oldu.',
        'image': 'https://commons.wikimedia.org/wiki/Special:FilePath/Luzhniki_Stadium_2018.jpg',
    },
    '🇪🇺 UEFA EURO 2024': {
        'title': 'UEFA EURO 2024', 'subtitle': 'Almanya', 'tag': 'UEFA EURO',
        'date': '14 Haziran – 14 Temmuz 2024', 'teams': '24 takım', 'matches': '51 maç',
        'champion': 'Spain', 'champion_display': 'İspanya',
        'description': 'Almanya’da düzenlenen Avrupa Şampiyonası. İspanya finalde İngiltere’yi yenerek şampiyon oldu.',
        'image': 'https://commons.wikimedia.org/wiki/Special:FilePath/Olympiastadion_Berlin_2024.jpg',
    },
    '🇪🇺 UEFA EURO 2020': {
        'title': 'UEFA EURO 2020', 'subtitle': 'Avrupa’nın farklı şehirleri', 'tag': 'UEFA EURO',
        'date': '11 Haziran – 11 Temmuz 2021', 'teams': '24 takım', 'matches': '51 maç',
        'champion': 'Italy', 'champion_display': 'İtalya',
        'description': 'EURO 2020 farklı şehirlerde düzenlenen özel edisyondu. İtalya finalde İngiltere’yi penaltılarla geçti.',
        'image': 'https://commons.wikimedia.org/wiki/Special:FilePath/Wembley_Stadium_interior_2021.jpg',
    },
    '🌎 CONMEBOL Copa América 2024': {
        'title': 'CONMEBOL Copa América 2024', 'subtitle': 'ABD', 'tag': 'COPA AMÉRICA',
        'date': '20 Haziran – 14 Temmuz 2024', 'teams': '16 takım', 'matches': '32 maç',
        'champion': 'Argentina', 'champion_display': 'Arjantin',
        'description': 'ABD’de düzenlenen Copa América 2024. Arjantin finalde Kolombiya’yı geçerek kupayı kazandı.',
        'image': 'https://commons.wikimedia.org/wiki/Special:FilePath/Hard_Rock_Stadium_2024.jpg',
    },
    '🌎 CONMEBOL Copa América 2021': {
        'title': 'CONMEBOL Copa América 2021', 'subtitle': 'Brezilya', 'tag': 'COPA AMÉRICA',
        'date': '13 Haziran – 10 Temmuz 2021', 'teams': '10 takım', 'matches': '28 maç',
        'champion': 'Argentina', 'champion_display': 'Arjantin',
        'description': 'Brezilya’da oynanan Copa América 2021. Arjantin finalde Brezilya’yı 1-0 yenerek şampiyon oldu.',
        'image': 'https://commons.wikimedia.org/wiki/Special:FilePath/Maracana_Stadium_2014.jpg',
    },
}

# --- ÜLKE BAYRAK URL HARİTASI ---
TEAM_FLAGS = {
    'Argentina': 'https://flagcdn.com/w80/ar.png',
    'France': 'https://flagcdn.com/w80/fr.png',
    'Croatia': 'https://flagcdn.com/w80/hr.png',
    'Morocco': 'https://flagcdn.com/w80/ma.png',
    'Netherlands': 'https://flagcdn.com/w80/nl.png',
    'Brazil': 'https://flagcdn.com/w80/br.png',
    'England': 'https://flagcdn.com/w80/gb-eng.png',
    'Portugal': 'https://flagcdn.com/w80/pt.png',
    'Japan': 'https://flagcdn.com/w80/jp.png',
    'Senegal': 'https://flagcdn.com/w80/sn.png',
    'United States': 'https://flagcdn.com/w80/us.png',
    'USA': 'https://flagcdn.com/w80/us.png',
    'Australia': 'https://flagcdn.com/w80/au.png',
    'Spain': 'https://flagcdn.com/w80/es.png',
    'Poland': 'https://flagcdn.com/w80/pl.png',
    'South Korea': 'https://flagcdn.com/w80/kr.png',
    'Switzerland': 'https://flagcdn.com/w80/ch.png',
    'Germany': 'https://flagcdn.com/w80/de.png',
    'Uruguay': 'https://flagcdn.com/w80/uy.png',
    'Ghana': 'https://flagcdn.com/w80/gh.png',
    'Cameroon': 'https://flagcdn.com/w80/cm.png',
    'Belgium': 'https://flagcdn.com/w80/be.png',
    'Canada': 'https://flagcdn.com/w80/ca.png',
    'Mexico': 'https://flagcdn.com/w80/mx.png',
    'Saudi Arabia': 'https://flagcdn.com/w80/sa.png',
    'Costa Rica': 'https://flagcdn.com/w80/cr.png',
    'Denmark': 'https://flagcdn.com/w80/dk.png',
    'Tunisia': 'https://flagcdn.com/w80/tn.png',
    'Iran': 'https://flagcdn.com/w80/ir.png',
    'IR Iran': 'https://flagcdn.com/w80/ir.png',
    'Wales': 'https://flagcdn.com/w80/gb-wls.png',
    'Serbia': 'https://flagcdn.com/w80/rs.png',
    'Ecuador': 'https://flagcdn.com/w80/ec.png',
    'Qatar': 'https://flagcdn.com/w80/qa.png',
    'Turkey': 'https://flagcdn.com/w80/tr.png',
    'Italy': 'https://flagcdn.com/w80/it.png',
    'Colombia': 'https://flagcdn.com/w80/co.png',
}

POSITION_ROLES = {
    'GK': {
        'title': '🧤 Kaleci (GK) — Süpürücü & İlk Oyun Kurucu',
        'desc': 'Geleneksel refleks kaleciliğinin ötesinde modern oyun kurucu.',
        'pillars': ['Ayak Kullanımı', 'PSxG', 'Süpürücü Kaleci Aksiyonları'],
    },
    'CB': {
        'title': '🛡️ Stoper (CB) — Oyun Kurucu & Savunmacı',
        'desc': 'Geriden oyun kurma ve hat savunma lideri.',
        'pillars': ['İlerletici Pas', 'Hava Topu', 'Rest Defense'],
    },
    'FB': {
        'title': '⚡ Bek / Kanat Bek — Koridor Dinamosu',
        'desc': 'Kenar koridorları domine eden dinamik rol.',
        'pillars': ['İnverted Koşular', 'xA Üretimi', '1v1 Savunma'],
    },
    'DM': {
        'title': '🔒 Defansif Orta Saha (6 Numara) — Çapa',
        'desc': 'Temponun kontrolü ve pres direnci.',
        'pillars': ['Press Resistance', 'Top Kazanma', 'Half-Space Kapama'],
    },
    'CM': {
        'title': '⚙️ Merkez Orta Saha (8 Numara) — Motor',
        'desc': 'İki ceza sahası arası mekik dokuyan güç.',
        'pillars': ['Progressive Carries', 'Ön Pres', 'Bağlantı Pasları'],
    },
    'AM': {
        'title': '🎯 Ofansif Orta Saha (10 Numara) — Kilit Kırıcı',
        'desc': 'Zone 14 hakimiyeti ve son pas ustası.',
        'pillars': ['Half-Space', 'Kilit Pas', 'Skor Tehdidi'],
    },
    'WG': {
        'title': '⚡ Kanat Forvet — Skor & İzolasyon',
        'desc': 'Birebirde etkili kenar hücumcusu.',
        'pillars': ['1v1 Dribling', 'Inverted Runs', 'xG Üretimi'],
    },
    'ST': {
        'title': '⚽ Santrafor (9 Numara) — Skor & Baskı',
        'desc': 'İlk pres hattı ve bitirici golcü.',
        'pillars': ['Link-Up Play', 'xG Verimliliği', 'Kör Nokta Koşuları'],
    },
}

# --- FUTURE FOOTBALL ANALYTICS DESIGN SYSTEM ---
st.markdown(
    '''<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
    --bg:#070d18;
    --surface:#0d1726;
    --surface2:#111f33;
    --border:rgba(148,163,184,.10);
    --text:#f8fafc;
    --muted:#8fa3bc;
    --primary:#3b82f6;
    --primary2:#60a5fa;
    --success:#22c55e;
    --warning:#f59e0b;
    --danger:#ef4444;
    --accent:#8b5cf6;
}

html,body,[class*="css"] {
    font-family:'Inter',sans-serif !important;
    background:var(--bg) !important;
    color:var(--text) !important;
}

.stApp {
    background:
        radial-gradient(circle at 18% -5%,rgba(59,130,246,.10),transparent 28%),
        radial-gradient(circle at 85% 8%,rgba(139,92,246,.07),transparent 22%),
        linear-gradient(180deg,#070d18 0%,#09111f 100%) !important;
}

[data-testid="stSidebar"] { display:none !important; }

.block-container {
    max-width:1240px !important;
    padding-top:1.2rem !important;
    padding-bottom:4rem !important;
}

.studio-brand {
    text-align:center;
    margin:6px auto 18px;
}

.studio-brand h1 {
    margin:0 !important;
    font-family:'Space Grotesk',sans-serif !important;
    font-size:2.05rem !important;
    font-weight:700 !important;
    letter-spacing:-.9px;
    color:var(--text) !important;
}

.studio-brand p {
    margin:6px 0 0;
    color:#657895;
    font-size:.83rem;
}

.status-row {
    display:flex;
    justify-content:center;
    gap:8px;
    flex-wrap:wrap;
    margin:10px auto 0;
}

.status-chip {
    display:inline-flex;
    align-items:center;
    gap:7px;
    padding:6px 10px;
    border-radius:999px;
    background:rgba(255,255,255,.025);
    border:1px solid var(--border);
    color:#9db0c7;
    font-size:.69rem;
    font-weight:700;
    letter-spacing:.4px;
}

.status-dot {
    width:7px;
    height:7px;
    border-radius:50%;
    background:var(--success);
    box-shadow:0 0 12px rgba(34,197,94,.65);
}

.tournament-shell {
    max-width:620px;
    margin:0 auto 16px;
    padding:14px 16px 9px;
    border:1px solid var(--border);
    border-radius:16px;
    background:rgba(13,23,38,.76);
    box-shadow:0 14px 40px rgba(0,0,0,.17);
    backdrop-filter:blur(16px);
}

.tournament-label {
    text-align:center;
    color:#71859f;
    font-size:.68rem;
    font-weight:800;
    text-transform:uppercase;
    letter-spacing:1px;
    margin-bottom:5px;
}

.stRadio {
    position:sticky !important;
    top:8px !important;
    z-index:9999 !important;
    max-width:1120px !important;
    margin:7px auto 22px !important;
    padding:6px !important;
    border-radius:16px !important;
    border:1px solid var(--border) !important;
    background:rgba(7,13,24,.88) !important;
    box-shadow:0 12px 34px rgba(0,0,0,.22) !important;
    backdrop-filter:blur(18px);
}

.stRadio > div {
    display:flex !important;
    gap:4px !important;
    width:100% !important;
}

.stRadio div[role="radiogroup"] label {
    flex:1 1 0 !important;
    min-height:46px !important;
    display:flex !important;
    align-items:center !important;
    justify-content:center !important;
    text-align:center !important;
    padding:8px 9px !important;
    border-radius:11px !important;
    background:transparent !important;
    color:#859ab4 !important;
    border:1px solid transparent !important;
    font-size:.73rem !important;
    font-weight:700 !important;
    transition:all .18s ease !important;
}

.stRadio div[role="radiogroup"] label:hover {
    color:#e2e8f0 !important;
    background:rgba(59,130,246,.07) !important;
    border-color:rgba(59,130,246,.18) !important;
    transform:translateY(-1px);
}

.stRadio div[role="radiogroup"] label[data-checked="true"] {
    color:#fff !important;
    background:linear-gradient(135deg,#2563eb,#3b82f6) !important;
    border-color:#60a5fa !important;
    box-shadow:0 0 24px rgba(59,130,246,.15) !important;
}

.hero-panel {
    position:relative;
    overflow:hidden;
    min-height:350px;
    border:1px solid var(--border);
    border-radius:24px;
    margin:10px auto 18px;
    background:var(--surface);
    box-shadow:0 22px 55px rgba(0,0,0,.22);
}

.hero-image {
    position:absolute;
    inset:0 0 0 50%;
    background:center/cover no-repeat;
    opacity:.62;
    mask-image:linear-gradient(to right,transparent 0%,black 21%);
    -webkit-mask-image:linear-gradient(to right,transparent 0%,black 21%);
}

.hero-overlay {
    position:absolute;
    inset:0;
    background:linear-gradient(90deg,#0d1726 0%,#0d1726 43%,rgba(13,23,38,.84) 62%,rgba(13,23,38,.10) 100%);
}

.hero-content {
    position:relative;
    z-index:2;
    width:58%;
    padding:38px;
}

.eyebrow {
    display:inline-flex;
    align-items:center;
    padding:6px 10px;
    border-radius:999px;
    background:rgba(59,130,246,.09);
    border:1px solid rgba(96,165,250,.22);
    color:#a8c7fb;
    font-size:.68rem;
    font-weight:800;
    letter-spacing:.8px;
}

.hero-title {
    margin:14px 0 5px;
    font-family:'Space Grotesk',sans-serif;
    font-size:2.05rem;
    font-weight:700;
    letter-spacing:-.8px;
    color:#f8fafc;
}

.hero-subtitle {
    color:#8fb5f4;
    font-size:.84rem;
    font-weight:700;
}

.hero-description {
    margin:17px 0 20px;
    max-width:600px;
    color:#bfccdd;
    font-size:.89rem;
    line-height:1.75;
}

.hero-meta {
    display:flex;
    flex-wrap:wrap;
    gap:8px;
}

.hero-chip {
    padding:8px 11px;
    background:rgba(7,13,24,.62);
    border:1px solid var(--border);
    border-radius:10px;
    color:#cbd5e1;
    font-size:.74rem;
    font-weight:700;
}

.section-kicker {
    display:flex;
    align-items:center;
    gap:12px;
    margin:20px auto 11px;
    max-width:1120px;
    color:#607793;
    font-size:.68rem;
    letter-spacing:1.15px;
    font-weight:800;
}

.section-kicker::before,
.section-kicker::after {
    content:"";
    flex:1;
    height:1px;
    background:linear-gradient(90deg,transparent,#1a2b43,transparent);
}

.sofa-box,.leader-card,.metric-card,.scout-card {
    background:linear-gradient(145deg,rgba(13,23,38,.97),rgba(17,31,51,.97));
    border:1px solid var(--border);
    border-radius:16px;
    box-shadow:0 12px 30px rgba(0,0,0,.12);
    transition:transform .18s ease,border-color .18s ease,box-shadow .18s ease;
}

.sofa-box:hover,.leader-card:hover,.metric-card:hover,.scout-card:hover {
    transform:translateY(-2px);
    border-color:rgba(59,130,246,.22);
    box-shadow:0 16px 34px rgba(0,0,0,.18);
}

.sofa-box { padding:20px; margin-bottom:16px; }
.leader-card { padding:16px; height:100%; }
.metric-card { padding:15px 17px; min-height:100px; }
.scout-card { padding:20px; margin:12px 0; }

.match-header {
    display:grid;
    grid-template-columns:1fr auto 1fr;
    align-items:center;
    gap:20px;
    padding:16px 20px;
    margin-bottom:16px;
    border:1px solid var(--border);
    border-radius:17px;
    background:linear-gradient(145deg,#0d1726,#102039);
    box-shadow:0 12px 30px rgba(0,0,0,.16);
}

.team-title {
    display:flex;
    align-items:center;
    gap:10px;
    color:#f8fafc;
    font-size:1.08rem;
    font-weight:800;
}

.team-title:last-child { justify-content:flex-end; }

.flag-img {
    border-radius:4px;
    box-shadow:0 0 0 1px rgba(255,255,255,.05);
}

.score-pill {
    min-width:88px;
    text-align:center;
    padding:9px 13px;
    border-radius:12px;
    background:rgba(59,130,246,.09);
    border:1px solid rgba(96,165,250,.2);
    color:#f8fafc;
    font-size:1.55rem;
    font-weight:800;
    box-shadow:0 0 22px rgba(59,130,246,.08);
}

.analysis-note {
    padding:13px 15px;
    margin:11px 0 17px;
    border-radius:12px;
    border:1px solid rgba(59,130,246,.14);
    background:linear-gradient(90deg,rgba(59,130,246,.055),rgba(139,92,246,.035));
    color:#aebed0;
    font-size:.81rem;
    line-height:1.65;
}

.role-pill {
    display:inline-block;
    padding:5px 9px;
    border-radius:999px;
    background:#15243a;
    border:1px solid #243650;
    color:#c6d4e5;
    font-size:.69rem;
    font-weight:700;
}

[data-testid="stDataFrame"] {
    border:1px solid var(--border) !important;
    border-radius:14px !important;
    overflow:hidden !important;
}

div[data-baseweb="select"] > div,
div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input {
    background:#0c1727 !important;
    border:1px solid rgba(148,163,184,.12) !important;
    border-radius:10px !important;
    color:#f8fafc !important;
}

div[data-baseweb="select"] > div:hover,
div[data-testid="stTextInput"] input:focus,
div[data-testid="stNumberInput"] input:focus {
    border-color:rgba(59,130,246,.42) !important;
    box-shadow:0 0 0 3px rgba(59,130,246,.06) !important;
}

.stButton > button,
.stDownloadButton > button {
    border-radius:10px !important;
    border:1px solid rgba(148,163,184,.12) !important;
    background:linear-gradient(145deg,#122039,#162841) !important;
    color:#dbeafe !important;
    font-weight:700 !important;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    transform:translateY(-1px);
    border-color:rgba(59,130,246,.45) !important;
    box-shadow:0 0 20px rgba(59,130,246,.08) !important;
}

.stTabs [data-baseweb="tab-list"] {
    gap:4px;
    background:rgba(13,23,38,.55);
    border-bottom:1px solid var(--border);
    padding:4px;
    border-radius:12px 12px 0 0;
}

.stTabs [data-baseweb="tab"] {
    height:39px;
    padding:0 13px;
    border-radius:8px;
    font-size:.78rem;
    font-weight:700;
    color:#8195ad;
}

.stTabs [aria-selected="true"] {
    color:#fff !important;
    background:#14243a !important;
}

div[data-testid="stMetric"] {
    background:linear-gradient(145deg,#0d1726,#111f33);
    border:1px solid var(--border);
    border-radius:14px;
    padding:12px 14px;
}

div[data-testid="stMetricValue"] {
    color:#eaf2ff !important;
    font-family:'Space Grotesk',sans-serif !important;
    font-weight:700 !important;
}

div[data-testid="stMetricLabel"] {
    color:#7c91aa !important;
    font-size:.67rem !important;
    font-weight:800 !important;
    text-transform:uppercase;
    letter-spacing:.65px;
}

@media (max-width:900px) {
    .stRadio { position:relative !important; top:0 !important; }
    .stRadio > div { flex-wrap:wrap !important; }
    .stRadio div[role="radiogroup"] label { flex:1 1 30% !important; font-size:.68rem !important; }
    .hero-panel { min-height:520px; }
    .hero-image {
        inset:52% 0 0 0;
        mask-image:linear-gradient(to bottom,transparent 0%,black 24%);
        -webkit-mask-image:linear-gradient(to bottom,transparent 0%,black 24%);
    }
    .hero-overlay {
        background:linear-gradient(180deg,#0d1726 0%,#0d1726 45%,rgba(13,23,38,.34) 100%);
    }
    .hero-content { width:auto; padding:28px 23px; }
    .hero-title { font-size:1.55rem; }
    .match-header { grid-template-columns:1fr; text-align:center; }
    .team-title,.team-title:last-child { justify-content:center; }
    .score-pill { margin:auto; }
}


/* =========================================================
MODERN ANA SAYFA — FC STREAM ANALYTICS PRO
========================================================= */

.studio-brand {
position: relative;
text-align: center;
margin: 18px auto 22px;
max-width: 900px;
}

.studio-brand::before {
content: "";
position: absolute;
width: 180px;
height: 180px;
left: 50%;
top: -70px;
transform: translateX(-50%);
background: rgba(59, 130, 246, 0.13);
filter: blur(70px);
border-radius: 50%;
pointer-events: none;
}

.studio-brand h1 {
position: relative;
z-index: 2;
font-family: 'Space Grotesk', sans-serif !important;
font-size: 2.45rem !important;
font-weight: 800 !important;
letter-spacing: -1.5px;
margin: 0 !important;
background: linear-gradient(135deg, #ffffff 15%, #dbeafe 50%, #60a5fa 100%);
-webkit-background-clip: text;
-webkit-text-fill-color: transparent;
}

.studio-brand p {
position: relative;
z-index: 2;
margin-top: 9px;
color: #7186a1;
font-size: 0.88rem;
}

.tournament-shell {
position: relative;
max-width: 760px;
margin: 0 auto 26px;
padding: 16px 18px 13px;
border: 1px solid rgba(96, 165, 250, 0.14);
border-radius: 18px;
background: linear-gradient(145deg, rgba(15, 27, 45, 0.92), rgba(8, 18, 32, 0.92));
box-shadow: 0 20px 60px rgba(0, 0, 0, 0.25), inset 0 1px 0 rgba(255,255,255,0.025);
backdrop-filter: blur(20px);
}

.tournament-shell::before {
content: "";
position: absolute;
inset: 0;
border-radius: inherit;
background: linear-gradient(90deg, transparent, rgba(59,130,246,0.08), transparent);
pointer-events: none;
}

.tournament-label {
position: relative;
text-align: left;
padding-left: 3px;
margin-bottom: 8px;
color: #7790ad;
font-size: 0.65rem;
font-weight: 800;
letter-spacing: 1.3px;
text-transform: uppercase;
}

.tournament-shell div[data-baseweb="select"] > div {
min-height: 49px !important;
background: linear-gradient(145deg, rgba(19, 34, 55, 0.95), rgba(12, 25, 42, 0.95)) !important;
border: 1px solid rgba(148,163,184,0.14) !important;
border-radius: 12px !important;
transition: border-color .2s ease, box-shadow .2s ease, transform .2s ease;
}

.tournament-shell div[data-baseweb="select"] > div:hover {
border-color: rgba(59,130,246,0.42) !important;
box-shadow: 0 0 0 3px rgba(59,130,246,0.06), 0 10px 30px rgba(0,0,0,0.15);
transform: translateY(-1px);
}

.home-hero {
position: relative;
overflow: hidden;
max-width: 1120px;
min-height: 405px;
margin: 10px auto 18px;
padding: 52px 52px 44px;
border-radius: 28px;
border: 1px solid rgba(148,163,184,0.11);
background: radial-gradient(circle at 84% 22%, rgba(59,130,246,0.18), transparent 25%), radial-gradient(circle at 72% 85%, rgba(14,165,233,0.08), transparent 24%), linear-gradient(135deg, rgba(13,27,45,0.98), rgba(7,16,29,0.98));
box-shadow: 0 30px 80px rgba(0,0,0,0.28), inset 0 1px 0 rgba(255,255,255,0.025);
backdrop-filter: blur(18px);
}

.home-hero::before {
content: "";
position: absolute;
width: 520px;
height: 520px;
right: -180px;
top: -210px;
border: 1px solid rgba(96,165,250,0.09);
border-radius: 50%;
box-shadow: 0 0 0 60px rgba(96,165,250,0.015), 0 0 0 120px rgba(96,165,250,0.01);
pointer-events: none;
}

.home-hero::after {
content: "";
position: absolute;
inset: 0;
opacity: 0.25;
background-image: linear-gradient(rgba(96,165,250,0.045) 1px, transparent 1px), linear-gradient(90deg, rgba(96,165,250,0.045) 1px, transparent 1px);
background-size: 42px 42px;
mask-image: linear-gradient(90deg, transparent, black 35%, black 75%, transparent);
pointer-events: none;
}

.home-content {
position: relative;
z-index: 3;
max-width: 760px;
}

.home-badge {
display: inline-flex;
align-items: center;
gap: 8px;
padding: 7px 11px;
border-radius: 999px;
background: rgba(59,130,246,0.08);
border: 1px solid rgba(96,165,250,0.2);
color: #9fc5ff;
font-size: 0.66rem;
font-weight: 800;
letter-spacing: 1px;
}

.home-badge::before {
content: "";
width: 6px;
height: 6px;
border-radius: 50%;
background: #22c55e;
box-shadow: 0 0 0 4px rgba(34,197,94,0.08), 0 0 12px rgba(34,197,94,0.65);
}

.home-title {
margin-top: 18px;
font-family: 'Space Grotesk', sans-serif;
font-size: 3.55rem;
line-height: 1.02;
font-weight: 800;
letter-spacing: -2.4px;
max-width: 700px;
color: #f8fafc;
}

.home-title span {
background: linear-gradient(135deg, #60a5fa, #38bdf8);
-webkit-background-clip: text;
-webkit-text-fill-color: transparent;
}

.home-subtitle {
margin-top: 18px;
max-width: 650px;
color: #9eb0c5;
font-size: 0.94rem;
line-height: 1.8;
}

.home-features {
position: relative;
z-index: 3;
display: grid;
grid-template-columns: repeat(4, 1fr);
gap: 11px;
margin-top: 34px;
}

.home-feature {
min-height: 110px;
padding: 16px;
border-radius: 15px;
background: linear-gradient(145deg, rgba(22,39,63,0.76), rgba(12,25,42,0.76));
border: 1px solid rgba(148,163,184,0.10);
transition: transform .22s ease, border-color .22s ease, background .22s ease, box-shadow .22s ease;
}

.home-feature:hover {
transform: translateY(-5px);
border-color: rgba(96,165,250,0.28);
background: linear-gradient(145deg, rgba(26,47,77,0.9), rgba(13,29,49,0.9));
box-shadow: 0 15px 35px rgba(0,0,0,0.22), 0 0 25px rgba(59,130,246,0.05);
}

.home-feature-icon {
display: flex;
align-items: center;
justify-content: center;
width: 36px;
height: 36px;
margin-bottom: 12px;
border-radius: 10px;
background: rgba(59,130,246,0.10);
border: 1px solid rgba(96,165,250,0.13);
font-size: 1rem;
}

.home-feature b {
display: block;
color: #eaf2ff;
font-size: 0.78rem;
font-weight: 800;
}

.home-feature small {
display: block;
margin-top: 5px;
color: #7186a0;
font-size: 0.66rem;
line-height: 1.5;
}

.home-cta {
max-width: 1120px;
margin: 15px auto 28px;
display: flex;
align-items: center;
justify-content: center;
gap: 10px;
color: #7186a0;
font-size: 0.72rem;
font-weight: 700;
}

.home-cta strong { color: #9fc5ff; }

.home-cta-arrow {
display: inline-flex;
align-items: center;
justify-content: center;
width: 24px;
height: 24px;
border-radius: 50%;
background: rgba(59,130,246,0.08);
border: 1px solid rgba(96,165,250,0.12);
color: #60a5fa;
animation: homeArrow 1.8s infinite ease-in-out;
}

@keyframes homeArrow {
0%, 100% { transform: translateY(0); opacity: .65; }
50% { transform: translateY(4px); opacity: 1; }
}

.home-bottom {
max-width: 1120px;
margin: 0 auto;
display: grid;
grid-template-columns: 1.2fr .8fr;
gap: 14px;
}

.home-info-card {
position: relative;
padding: 22px;
border-radius: 18px;
background: linear-gradient(145deg, rgba(13,27,45,0.78), rgba(8,18,32,0.78));
border: 1px solid rgba(148,163,184,0.09);
}

.home-info-label {
color: #637a96;
font-size: .63rem;
font-weight: 800;
letter-spacing: 1.2px;
text-transform: uppercase;
}

.home-info-title {
margin-top: 7px;
color: #eaf2ff;
font-family: 'Space Grotesk', sans-serif;
font-size: 1rem;
font-weight: 700;
}

.home-info-text {
margin-top: 7px;
color: #7186a0;
font-size: .72rem;
line-height: 1.65;
}

@media (max-width: 900px) {
.home-hero { padding: 38px 28px 32px; min-height: auto; }
.home-title { font-size: 2.65rem; letter-spacing: -1.6px; }
.home-features { grid-template-columns: repeat(2, 1fr); }
.home-bottom { grid-template-columns: 1fr; }
}

@media (max-width: 600px) {
.studio-brand h1 { font-size: 1.8rem !important; }
.tournament-shell { margin-left: 4px; margin-right: 4px; }
.home-hero { padding: 30px 20px 24px; border-radius: 20px; }
.home-title { font-size: 2.15rem; letter-spacing: -1.2px; }
.home-subtitle { font-size: .82rem; }
.home-features { grid-template-columns: 1fr; }
.home-feature { min-height: auto; }
}
</style>''',
    unsafe_allow_html=True,
)


def get_position_category(primary_pos):
  pos = primary_pos.lower() if primary_pos else ''
  if 'goalkeeper' in pos or 'kaleci' in pos:
    return 'GK'
  elif 'center back' in pos or 'stoper' in pos or 'centre back' in pos:
    return 'CB'
  elif any(x in pos for x in ['back', 'wing back', 'bek']):
    return 'FB'
  elif any(
      x in pos for x in ['defensive midfield', 'ön libero', 'holding midfield']
  ):
    return 'DM'
  elif 'center midfield' in pos or 'central midfield' in pos:
    return 'CM'
  elif any(x in pos for x in ['attacking midfield', '10 numara', 'playmaker']):
    return 'AM'
  elif any(x in pos for x in ['wing', 'kanat']):
    return 'WG'
  else:
    return 'ST'


def get_flag(team_name):
  return TEAM_FLAGS.get(team_name, 'https://flagcdn.com/w80/un.png')


@st.cache_data(ttl=3600)
def get_player_image(player_name):
  if not player_name or player_name == 'Tüm Oyuncular':
    return 'https://cdn-icons-png.flaticon.com/512/166/166348.png'

  formatted_name = urllib.parse.quote(player_name)
  url = f'https://en.wikipedia.org/api/rest_v1/page/summary/{formatted_name}'
  headers = {'User-Agent': 'FCStreamAnalytics/1.0'}
  try:
    res = requests.get(url, headers=headers, timeout=1.5).json()
    if 'thumbnail' in res and 'source' in res['thumbnail']:
      return res['thumbnail']['source']
  except:
    pass
  return 'https://cdn-icons-png.flaticon.com/512/166/166348.png'



def make_safe_filename(name, suffix="Scouting_Report"):
    """Create a browser/Windows/Linux safe filename."""
    raw = str(name or "Oyuncu")
    normalized = unicodedata.normalize("NFKD", raw)
    safe = normalized.encode("ascii", "ignore").decode("ascii")
    safe = re.sub(r"[^A-Za-z0-9_-]+", "_", safe).strip("_")
    safe = safe or "Oyuncu"
    return f"{safe}_{suffix}"


def build_scouting_html_report(
    selected_p_detail,
    p_team,
    primary_pos,
    match_rating,
    p_age_display,
    p_dob_str,
    jersey_num,
    fav_foot,
    tm_market_value,
    role_info,
):
    """Build a standalone HTML report."""
    def esc(value):
        return (
            str(value)
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )

    return f"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Scouting Report - {esc(selected_p_detail)}</title>
<style>
body{{margin:0;padding:30px;background:#0b1120;color:#e5e7eb;font-family:Arial,Helvetica,sans-serif}}
.report{{max-width:850px;margin:auto;background:#111b2e;border:1px solid #2a3d5a;border-radius:18px;padding:32px}}
h1{{margin:8px 0;color:#f8fafc}}
h2{{color:#60a5fa;margin-top:24px}}
.muted{{color:#94a3b8}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:20px}}
.card{{background:#17243a;border:1px solid #2b3e5c;border-radius:12px;padding:15px}}
.value{{font-size:1.3rem;font-weight:800;color:#60a5fa;margin-top:5px}}
.role{{margin-top:20px;padding:16px;background:#132039;border-left:4px solid #3b82f6;border-radius:0 10px 10px 0}}
.footer{{margin-top:28px;color:#64748b;font-size:.8rem}}
@media(max-width:700px){{.grid{{grid-template-columns:1fr}}body{{padding:12px}}}}
</style>
</head>
<body>
<div class="report">
<div class="muted">FUTBOL ANALİZ STÜDYOSU · SCOUTING PERFORMANCE REPORT</div>
<h1>{esc(selected_p_detail)}</h1>
<div class="muted">{esc(p_team)} · {esc(primary_pos)}</div>

<div class="grid">
<div class="card"><div class="muted">Maç Rating</div><div class="value">{esc(match_rating)} / 10</div></div>
<div class="card"><div class="muted">Tahmini Model Değeri</div><div class="value">€{esc(tm_market_value)}M</div></div>
<div class="card"><div class="muted">Yaş / Doğum Tarihi</div><div class="value">{esc(p_age_display)}</div><div class="muted">{esc(p_dob_str)}</div></div>
<div class="card"><div class="muted">Forma / Ayak</div><div class="value">#{esc(jersey_num)} · {esc(fav_foot)}</div></div>
</div>

<div class="role">
<h2>Taktiksel Rol</h2>
<strong>{esc(role_info["title"])}</strong>
<p>{esc(role_info["desc"])}</p>
<div class="muted">Beklenen metrikler: {esc(", ".join(role_info["pillars"]))}</div>
</div>

<div class="footer">Bu rapor uygulamadaki olay verileri ve model hesaplamaları üzerinden oluşturulmuştur.</div>
</div>
</body>
</html>"""

def calculate_transfermarkt_value(
    player_events, p_age_str, primary_pos, stage_name, p_img
):
  if player_events.empty:
    return 3.0

  shots = player_events[player_events['type'] == 'Shot']
  goals = (
      len(shots[shots['shot_outcome'] == 'Goal'])
      if 'shot_outcome' in shots.columns
      else 0
  )

  passes = player_events[player_events['type'] == 'Pass']
  succ_passes = (
      len(passes[passes['pass_outcome'].isna()])
      if 'pass_outcome' in passes.columns
      else len(passes)
  )
  key_passes = (
      len(passes[passes['pass_shot_assist'] == True])
      if 'pass_shot_assist' in passes.columns
      else 0
  )

  defensive_actions = len(
      player_events[
          player_events['type'].isin(
              ['Duel', 'Interception', 'Clearance', 'Block', 'Ball Recovery']
          )
      ]
  )

  raw_perf = (
      (goals * 8.0)
      + (key_passes * 3.0)
      + (succ_passes * 0.15)
      + (defensive_actions * 0.4)
  )
  perf_score = np.log1p(raw_perf) * 12.5

  try:
    age = int(p_age_str.split()[0])
    if age < 21:
      age_multiplier = 1.30
    elif age <= 25:
      age_multiplier = 1.15
    elif age <= 29:
      age_multiplier = 1.05
    elif age <= 32:
      age_multiplier = 0.80
    else:
      age_multiplier = 0.55
  except:
    age_multiplier = 1.0

  pos_lower = primary_pos.lower() if primary_pos else ''
  if any(x in pos_lower for x in ['forvet', 'forward', 'striker', 'wing']):
    pos_bonus = 1.15
  elif any(x in pos_lower for x in ['midfield', 'orta saha']):
    pos_bonus = 1.05
  else:
    pos_bonus = 0.95

  marketing_bonus = (
      1.10
      if p_img != 'https://cdn-icons-png.flaticon.com/512/166/166348.png'
      else 0.95
  )

  calculated_value = (
      perf_score * age_multiplier * pos_bonus * marketing_bonus * 1.2
  )
  final_value = min(max(round(calculated_value, 1), 2.5), 180.0)

  return final_value


# --- RATING (PUANLAMA) HESAPLAMA FONKSİYONU ---
def calculate_match_rating(player_events, primary_pos):
    if player_events.empty:
        return 6.0
    
    shots = player_events[player_events['type'] == 'Shot']
    goals = len(shots[shots['shot_outcome'] == 'Goal']) if 'shot_outcome' in shots.columns else 0
    
    passes = player_events[player_events['type'] == 'Pass']
    key_passes = len(passes[passes['pass_shot_assist'] == True]) if 'pass_shot_assist' in passes.columns else 0
    assists = len(passes[passes['pass_goal_assist'] == True]) if 'pass_goal_assist' in passes.columns else 0
    
    tackles = len(player_events[player_events['type'].isin(['Duel', 'Interception'])])
    turnovers = len(player_events[player_events['type'].isin(['Dispossessed', 'Miscontrol'])])
    
    rating = 6.0 + (goals * 0.9) + (assists * 0.7) + (key_passes * 0.25) + (tackles * 0.15) - (turnovers * 0.1)
    
    pos_lower = primary_pos.lower() if primary_pos else ''
    if 'goalkeeper' in pos_lower or 'kaleci' in pos_lower:
        saves = len(player_events[player_events['goalkeeper_type'].isin(['Shot Saved', 'Saved Twice'])]) if 'goalkeeper_type' in player_events.columns else 0
        rating = 6.0 + (saves * 0.4)
        
    return min(max(round(rating, 1), 1.0), 10.0)


# --- TURNUVA BAZLI DİNAMİK VERİ YÜKLEME FONKSİYONLARI ---
@st.cache_data
def load_matches_by_competition(comp_name):
  c_info = COMPETITIONS[comp_name]
  matches = sb.matches(
      competition_id=c_info['comp_id'], season_id=c_info['season_id']
  )
  stage_mapping = {
      'Group Stage': 'Grup Aşaması',
      'Round of 16': 'Son 16 Turu',
      'Quarter-finals': 'Çeyrek Final',
      'Semi-finals': 'Yarı Final',
      '3rd Place Final': 'Üçüncülük Maçı',
      'Final': 'Final',
  }
  matches['stage_tr'] = matches['competition_stage'].map(
      lambda x: stage_mapping.get(x, x)
  )
  matches['match_label'] = (
      matches['home_team']
      + ' '
      + matches['home_score'].astype(str)
      + ' - '
      + matches['away_score'].astype(str)
      + ' '
      + matches['away_team']
  )
  return matches


@st.cache_data
def load_match_events(match_id):
  return sb.events(match_id=match_id)


try:
  model = joblib.load('xg_model.pkl')
except:
  model = None


# --- PPDA YARDIMCI FONKSİYONU ---
def compute_ppda_for_match(events_df, team, opponent, press_zone_x=40):
  if events_df is None or events_df.empty:
    return 0, 0

  def _in_zone(loc):
    return isinstance(loc, (list, tuple)) and len(loc) >= 2 and loc[0] >= press_zone_x

  opp_passes = events_df[
      (events_df['team'] == opponent)
      & (events_df['type'] == 'Pass')
      & (events_df['location'].apply(_in_zone))
  ]
  def_actions = events_df[
      (events_df['team'] == team)
      & (
          events_df['type'].isin(
              ['Pressure', 'Duel', 'Interception', 'Foul Committed']
          )
      )
      & (events_df['location'].apply(_in_zone))
  ]
  return len(opp_passes), len(def_actions)


def calc_ppda_value(opp_passes_cnt, def_actions_cnt):
  return round(opp_passes_cnt / max(def_actions_cnt, 1), 2)


# --- MAÇ AKIŞI (TIMELINE) - SOFASCORE TARZI DİKEY AKIŞ ---
def render_match_timeline(events, home_team, away_team):
    st.markdown("""<style>
.timeline-box {
    background: #1a2234;
    border: 1px solid #283548;
    border-radius: 14px;
    padding: 24px;
    max-width: 750px;
    margin: 0 auto;
    color: #f8fafc;
}
.timeline-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 14px;
    font-size: 0.95rem;
}
.timeline-home {
    flex: 1;
    text-align: right;
    padding-right: 16px;
}
.timeline-away {
    flex: 1;
    text-align: left;
    padding-left: 16px;
}
.timeline-min {
    background: #222e44;
    border: 1px solid #33435d;
    padding: 6px 12px;
    border-radius: 8px;
    font-weight: 700;
    min-width: 60px;
    text-align: center;
    color: #38bdf8;
    font-size: 0.88rem;
}
.timeline-min-goal {
    background: #22c55e !important;
    color: #ffffff !important;
    border: none;
}
</style>
<div class="timeline-box">
<div style="text-align: center; font-weight: 700; font-size: 1.1rem; color: #94a3b8; margin-bottom: 18px; border-bottom: 1px solid #283548; padding-bottom: 10px;">
⏱️ Maç Akışı & Önemli Olaylar
</div>""", unsafe_allow_html=True)

    if events is None or events.empty:
        st.info("Bu maç için olay verisi bulunamadı.")
        st.markdown('</div>', unsafe_allow_html=True)
        return

    valid_types = ['Goal', 'Substitution', 'Foul Committed', 'Bad Behaviour']
    timeline_events = events[events['type'].isin(valid_types)].copy()
    
    if timeline_events.empty:
        st.info("Görüntülenecek maç olayı yok.")
        st.markdown('</div>', unsafe_allow_html=True)
        return

    timeline_events = timeline_events.sort_values(by=['minute', 'second'], ascending=False)

    for _, ev in timeline_events.iterrows():
        minute = ev.get('minute', 0)
        team = ev.get('team', '')
        player = ev.get('player', '')
        ev_type = ev.get('type', '')
        
        is_home = (team == home_team)
        text_desc = ""
        badge_style = "timeline-min"

        if ev_type == 'Goal':
            outcome = ev.get('shot_outcome', {}).get('name', 'Gol')
            text_desc = f"⚽ <b>GOL!</b> {player} <span style='color: #94a3b8;'>({outcome})</span>"
            badge_style = "timeline-min timeline-min-goal"
        elif ev_type == 'Substitution':
            sub_info = ev.get('substitution', {}).get('replacement', {}).get('name', 'Giren')
            text_desc = f"🔄 {player} <span style='color: #ef4444;'>▲ Çıkan</span> / <span style='color: #22c55e;'>▼ Giren: {sub_info}</span>"
        elif ev_type == 'Foul Committed' or ev_type == 'Bad Behaviour':
            card = ev.get('foul_committed', {}).get('card', {})
            card_name = card.get('name', '') if isinstance(card, dict) else str(card)
            if 'Yellow' in card_name:
                text_desc = f"🟨 Sarı Kart: {player}"
            elif 'Red' in card_name:
                text_desc = f"🟥 Kırmızı Kart: {player}"
            else:
                text_desc = f"Faul: {player}"
        else:
            continue

        home_content = text_desc if is_home else ""
        away_content = text_desc if not is_home else ""
        min_label = f"{minute}'"

        st.markdown(f"""<div class="timeline-row">
<div class="timeline-home">{home_content}</div>
<div class="{badge_style}">{min_label}</div>
<div class="timeline-away">{away_content}</div>
</div>""", unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


@st.cache_data
def load_tournament_player_stats(comp_name):
  matches = load_matches_by_competition(comp_name)
  all_events_list = []

  for m_id in matches['match_id']:
    try:
      ev = sb.events(match_id=m_id)
      all_events_list.append(ev)
    except:
      pass

  if not all_events_list:
    return pd.DataFrame()

  df_all = pd.concat(all_events_list, ignore_index=True)

  shots_df = df_all[df_all['type'] == 'Shot'].copy()
  if not shots_df.empty:
    shots_df['x'] = shots_df['location'].apply(
        lambda l: l[0] if isinstance(l, (list, tuple)) else 0
    )
    shots_df['y'] = shots_df['location'].apply(
        lambda l: l[1] if isinstance(l, (list, tuple)) else 0
    )
    shots_df['distance'] = np.sqrt(
        (120 - shots_df['x']) ** 2 + (40 - shots_df['y']) ** 2
    )
    shots_df['angle_deg'] = np.degrees(
        np.arctan2(
            8 * (120 - shots_df['x']),
            ((120 - shots_df['x']) ** 2 + (40 - shots_df['y']) ** 2 - 16),
        )
    )
    if model:
      shots_df['xg'] = model.predict_proba(
          shots_df[['distance', 'angle_deg']]
      )[:, 1]
    else:
      shots_df['xg'] = 0.1
    df_all = df_all.merge(
        shots_df[['xg']], left_index=True, right_index=True, how='left'
    )
    df_all['xg'] = df_all['xg'].fillna(0.0)
  else:
    df_all['xg'] = 0.0

  df_p = df_all.dropna(subset=['player']).copy()
  player_stats = []

  for p_name, group in df_p.groupby('player'):
    p_team = group['team'].iloc[0] if 'team' in group.columns else 'Bilinmiyor'
    matches_played = group['match_id'].nunique()

    positions = group['position'].dropna().tolist() if 'position' in group else []
    primary_pos = positions[0] if positions else 'Alan Oyuncusu'
    pos_cat = get_position_category(primary_pos)

    gk_saves, gk_punches, gk_conceded, psxg_prevented = 0, 0, 0, 0.0
    long_passes, succ_long_passes = 0, 0

    if pos_cat == 'GK':
      gk_ev = group[group['type'] == 'Goal Keeper']
      if not gk_ev.empty and 'goalkeeper_type' in gk_ev.columns:
        gk_saves = len(
            gk_ev[
                gk_ev['goalkeeper_type'].isin(['Shot Saved', 'Saved Twice'])
            ]
        )
        gk_punches = len(gk_ev[gk_ev['goalkeeper_type'] == 'Punch'])
        gk_conceded = len(
            gk_ev[
                gk_ev['goalkeeper_type'].isin(
                    ['Goal Conceded', 'Penalty Conceded']
                )
            ]
        )

      psxg_prevented = max(round((gk_saves * 0.35) - gk_conceded, 2), 0.0)

    shots = group[group['type'] == 'Shot']
    goals = (
        len(shots[shots['shot_outcome'] == 'Goal'])
        if 'shot_outcome' in shots.columns
        else 0
    )
    tot_shots = len(shots)
    tot_xg = group['xg'].sum()

    passes = group[group['type'] == 'Pass']
    tot_passes = len(passes)
    succ_passes = (
        len(passes[passes['pass_outcome'].isna()])
        if 'pass_outcome' in passes.columns
        else tot_passes
    )
    pass_acc = round((succ_passes / tot_passes * 100), 1) if tot_passes > 0 else 0.0

    if not passes.empty and 'pass_length' in passes.columns:
      lp_df = passes[passes['pass_length'] > 30]
      long_passes = len(lp_df)
      succ_long_passes = (
          len(lp_df[lp_df['pass_outcome'].isna()])
          if 'pass_outcome' in lp_df.columns
          else long_passes
      )

    key_passes = (
        len(passes[passes['pass_shot_assist'] == True])
        if 'pass_shot_assist' in passes.columns
        else 0
    )
    assists = (
        len(passes[passes['pass_goal_assist'] == True])
        if 'pass_goal_assist' in passes.columns
        else 0
    )
    tot_xa = key_passes * 0.12

    # --- xG / xA VERİMLİLİK ORANLARI ---
    xg_efficiency = round((goals / tot_xg) * 100, 1) if tot_xg > 0 else 0.0
    xa_efficiency = round((assists / tot_xa) * 100, 1) if tot_xa > 0 else 0.0

    # --- TURNUVA ORTALAMA RATING HESABI ---
    tournament_rating = calculate_match_rating(group, primary_pos)

    prog_passes, into_box_passes, final_third_passes = 0, 0, 0
    box_touches = 0
    if not passes.empty and 'pass_end_location' in passes.columns:
      for _, pr in passes.iterrows():
        is_succ = pd.isna(pr['pass_outcome']) if 'pass_outcome' in pr else True
        if is_succ:
          st_loc = pr.get('location', [0, 0])
          end_loc = pr.get('pass_end_location', [0, 0])
          if (
              isinstance(st_loc, (list, tuple))
              and isinstance(end_loc, (list, tuple))
              and len(st_loc) >= 2
              and len(end_loc) >= 2
          ):
            if end_loc[0] - st_loc[0] >= 10:
              prog_passes += 1
            if st_loc[0] < 80 and end_loc[0] >= 80:
              final_third_passes += 1
            if end_loc[0] >= 102 and 18 <= end_loc[1] <= 62:
              into_box_passes += 1

    box_touches = len(
        group[
            group['location'].apply(
                lambda l: (
                    isinstance(l, (list, tuple))
                    and len(l) >= 2
                    and l[0] >= 102
                    and 18 <= l[1] <= 62
                )
            )
        ]
    )

    dribbles = group[group['type'] == 'Dribble']
    tot_dribbles = len(dribbles)
    succ_dribbles = (
        len(dribbles[dribbles['dribble_outcome'] == 'Complete'])
        if not dribbles.empty and 'dribble_outcome' in dribbles.columns
        else 0
    )
    dribble_acc = (
        round((succ_dribbles / tot_dribbles * 100), 1) if tot_dribbles > 0 else 0.0
    )

    duels = group[group['type'] == 'Duel']
    tot_duels = len(duels)
    won_duels = (
        len(duels[duels['duel_outcome'].isin(['Won', 'Success'])])
        if not duels.empty and 'duel_outcome' in duels.columns
        else 0
    )
    duel_acc = round((won_duels / tot_duels * 100), 1) if tot_duels > 0 else 0.0

    dispossessed = len(group[group['type'] == 'Dispossessed'])
    miscontrols = len(group[group['type'] == 'Miscontrol'])
    turnovers = dispossessed + miscontrols

    fouls_won = len(group[group['type'] == 'Foul Won'])
    fouls_committed = len(group[group['type'] == 'Foul Committed'])

    pressures = len(group[group['type'] == 'Pressure'])
    interceptions = len(group[group['type'] == 'Interception'])
    recoveries = len(group[group['type'] == 'Ball Recovery'])
    clearances = len(group[group['type'] == 'Clearance'])
    blocks = len(group[group['type'] == 'Block'])

    player_stats.append({
        'Oyuncu': p_name,
        'Takım': p_team,
        'Mevki': primary_pos,
        'Mevki_Kat': pos_cat,
        'Maç Sayısı': matches_played,
        'Turnuva Puanı': tournament_rating,
        'Kurtarış': gk_saves,
        'Yumruklama': gk_punches,
        'Yenen Gol': gk_conceded,
        'Engellenen Gol (PSxG-GA)': psxg_prevented,
        'Uzun Top İsabeti': (
            f'{succ_long_passes}/{long_passes}' if long_passes > 0 else '0/0'
        ),
        'Gol': goals,
        'Asist': assists,
        'Beklenen Gol (xG)': round(tot_xg, 2),
        'Beklenen Asist (xA)': round(tot_xa, 2),
        'xG Verimliliği (%)': xg_efficiency,
        'xA Verimliliği (%)': xa_efficiency,
        'Toplam Şut': tot_shots,
        'Başarılı Pas': succ_passes,
        'Pas İsabet Yüzdesi (%)': pass_acc,
        'Kilit Pas': key_passes,
        'İlerletici Pas': prog_passes,
        '3. Bölgeye Pas': final_third_passes,
        'Ceza Sahasına Pas': into_box_passes,
        'Ceza Sahasında Dokunuş': box_touches,
        'Başarılı Dribbling': succ_dribbles,
        'Dribbling Başarısı (%)': dribble_acc,
        'Kazanılan İkili Mücadele': won_duels,
        'İkili Mücadele Başarısı (%)': duel_acc,
        'Top Kaybı': turnovers,
        'Kazanılan Faul': fouls_won,
        'Yapılan Faul': fouls_committed,
        'Pres / Baskı': pressures,
        'Pas Kesme (Interception)': interceptions,
        'Sahipsiz Top Kazanımı': recoveries,
        'Uzaklaştırma & Blok': clearances + blocks,
    })

  return pd.DataFrame(player_stats)


@st.cache_data
def load_tournament_team_stats(comp_name):
  df_p = load_tournament_player_stats(comp_name)
  if df_p.empty:
    return pd.DataFrame()

  matches = load_matches_by_competition(comp_name)

  # --- TÜM TURNUVA İÇİN TAKIM BAZLI PPDA TOPLAMA ---
  ppda_rows = []
  for _, m_row in matches.iterrows():
    try:
      ev = load_match_events(m_row['match_id'])
    except Exception:
      continue
    if ev is None or ev.empty:
      continue
    home_t, away_t = m_row['home_team'], m_row['away_team']
    for team, opponent in [(home_t, away_t), (away_t, home_t)]:
      opp_p_cnt, def_a_cnt = compute_ppda_for_match(ev, team, opponent)
      ppda_rows.append({
          'Takım': team,
          'rakip_pas': opp_p_cnt,
          'def_aksiyon': def_a_cnt,
      })

  df_ppda_raw = pd.DataFrame(ppda_rows)
  if not df_ppda_raw.empty:
    df_ppda_agg = df_ppda_raw.groupby('Takım', as_index=False)[
        ['rakip_pas', 'def_aksiyon']
    ].sum()
    df_ppda_agg['PPDA'] = df_ppda_agg.apply(
        lambda r: calc_ppda_value(r['rakip_pas'], r['def_aksiyon']), axis=1
    )
    df_ppda_agg = df_ppda_agg[['Takım', 'PPDA']]
  else:
    df_ppda_agg = pd.DataFrame(columns=['Takım', 'PPDA'])

  team_stats = []
  for team_name, group in df_p.groupby('Takım'):
    matches_cnt = group['Maç Sayısı'].max()

    tot_goals = group['Gol'].sum()
    tot_xg = group['Beklenen Gol (xG)'].sum()
    tot_assists = group['Asist'].sum()
    tot_xa = group['Beklenen Asist (xA)'].sum()
    tot_shots = group['Toplam Şut'].sum()
    tot_passes = group['Başarılı Pas'].sum()
    tot_key_passes = group['Kilit Pas'].sum()
    tot_3rd_passes = group['3. Bölgeye Pas'].sum()
    tot_box_passes = group['Ceza Sahasına Pas'].sum()

    tot_recoveries = group['Sahipsiz Top Kazanımı'].sum()
    tot_pressures = group['Pres / Baskı'].sum()
    tot_interceptions = group['Pas Kesme (Interception)'].sum()
    tot_fouls = group['Yapılan Faul'].sum()
    tot_clearances = group['Uzaklaştırma & Blok'].sum()

    # --- TAKIM SEVİYESİNDE xG / xA VERİMLİLİĞİ ---
    team_xg_efficiency = round((tot_goals / tot_xg) * 100, 1) if tot_xg > 0 else 0.0
    team_xa_efficiency = (
        round((tot_assists / tot_xa) * 100, 1) if tot_xa > 0 else 0.0
    )

    team_ppda_match = df_ppda_agg[df_ppda_agg['Takım'] == team_name]
    ppda_val = (
        team_ppda_match.iloc[0]['PPDA'] if not team_ppda_match.empty else 0.0
    )

    team_stats.append({
        'Takım': team_name,
        'Maç Sayısı': matches_cnt,
        'Maç Başı Attığı Gol': round(tot_goals / matches_cnt, 2),
        'Maç Başı xG': round(tot_xg / matches_cnt, 2),
        'xG Verimliliği (%)': team_xg_efficiency,
        'Maç Başı Asist': round(tot_assists / matches_cnt, 2),
        'Maç Başı xA': round(tot_xa / matches_cnt, 2),
        'xA Verimliliği (%)': team_xa_efficiency,
        'Maç Başı Şut': round(tot_shots / matches_cnt, 2),
        'Maç Başı Pas': round(tot_passes / matches_cnt, 2),
        'Maç Başı Kilit Pas': round(tot_key_passes / matches_cnt, 2),
        'Maç Başı 3. Bölgeye Pas': round(tot_3rd_passes / matches_cnt, 2),
        'Maç Başı Ceza Sahasına Pas': round(tot_box_passes / matches_cnt, 2),
        'Maç Başı Top Kazanma (Recovery)': round(
            tot_recoveries / matches_cnt, 2
        ),
        'Maç Başı Pres / Baskı': round(tot_pressures / matches_cnt, 2),
        'Maç Başı Pas Kesme': round(tot_interceptions / matches_cnt, 2),
        'Maç Başı Yapılan Faul': round(tot_fouls / matches_cnt, 2),
        'Maç Başı Uzaklaştırma': round(tot_clearances / matches_cnt, 2),
        'PPDA': ppda_val,
    })

  return pd.DataFrame(team_stats)



# ==============================================================================
# İLERİ ANALİTİK YARDIMCI FONKSİYONLAR
# ============================================================================

def _num(row, col):
    try:
        return float(row.get(col, 0) or 0)
    except Exception:
        return 0.0


def player_radar_values(row):
    attack = min(100, 30 + _num(row,'Gol')*18 + _num(row,'Beklenen Gol (xG)')*8 + _num(row,'Toplam Şut')*1.6)
    creativity = min(100, 25 + _num(row,'Asist')*22 + _num(row,'Kilit Pas')*4 + _num(row,'Beklenen Asist (xA)')*10 + _num(row,'İlerletici Pas')*.8)
    defense = min(100, 20 + _num(row,'Pas Kesme (Interception)')*8 + _num(row,'Sahipsiz Top Kazanımı')*2.2 + _num(row,'Uzaklaştırma & Blok')*1.8)
    technique = min(100, 25 + _num(row,'Pas İsabet Yüzdesi (%)')*.45 + _num(row,'Başarılı Dribbling')*7)
    intensity = min(100, 20 + _num(row,'Pres / Baskı')*2.5 + _num(row,'Kazanılan İkili Mücadele')*2.2)
    return [round(v,1) for v in [attack,creativity,defense,technique,intensity]]


def render_player_radar(df_players, player_names, title='Oyuncu Profil Radarı'):
    categories = ['Hücum','Yaratıcılık','Savunma','Teknik','Yoğunluk']
    colors = ['#38bdf8','#a78bfa','#22c55e']
    fills = ['rgba(56,189,248,.16)','rgba(167,139,250,.14)','rgba(34,197,94,.13)']
    fig = go.Figure()
    for idx, name in enumerate(player_names):
        row = df_players[df_players['Oyuncu'] == name]
        if row.empty:
            continue
        values = player_radar_values(row.iloc[0])
        fig.add_trace(go.Scatterpolar(
            r=values+[values[0]], theta=categories+[categories[0]], fill='toself',
            fillcolor=fills[idx % len(fills)], line=dict(color=colors[idx % len(colors)],width=2.5), name=name
        ))
    fig.update_layout(
        polar=dict(bgcolor='#101b2d', radialaxis=dict(visible=True,range=[0,100],showticklabels=False,gridcolor='#2b3e5c'), angularaxis=dict(gridcolor='#2b3e5c',color='#cbd5e1')),
        paper_bgcolor='#101b2d', plot_bgcolor='#101b2d', font=dict(color='#dbe4ef',size=11),
        title=dict(text=title,font=dict(size=14,color='#f8fafc')), height=410, margin=dict(l=25,r=25,t=55,b=20)
    )
    st.plotly_chart(fig,use_container_width=True)


def render_scouting_report(row):
    pos_cat = row.get('Mevki_Kat','CM')
    role = POSITION_ROLES.get(pos_cat, POSITION_ROLES['CM'])
    scores = {
        'Hücum': _num(row,'Gol')*20 + _num(row,'Beklenen Gol (xG)')*5 + _num(row,'Toplam Şut')*1.2,
        'Yaratıcılık': _num(row,'Asist')*18 + _num(row,'Kilit Pas')*3 + _num(row,'Beklenen Asist (xA)')*7,
        'Pas & Oyun': _num(row,'Pas İsabet Yüzdesi (%)')*.7 + _num(row,'İlerletici Pas')*1.8,
        'Savunma': _num(row,'Pas Kesme (Interception)')*4 + _num(row,'Sahipsiz Top Kazanımı')*1.4 + _num(row,'Uzaklaştırma & Blok')*1.2,
        'Pres': _num(row,'Pres / Baskı')*1.8 + _num(row,'Kazanılan İkili Mücadele')*1.7,
    }
    strong = ', '.join(k for k,_ in sorted(scores.items(),key=lambda x:x[1],reverse=True)[:2])
    weak = sorted(scores.items(),key=lambda x:x[1])[0][0]
    gap = _num(row,'Gol') - _num(row,'Beklenen Gol (xG)')
    finishing = 'Beklenen golün üzerinde bitiricilik gösteriyor.' if gap>.4 else 'Pozisyon kalitesine göre skor üretimi şu ana kadar daha düşük.' if gap<-.4 else 'Gol üretimi ile xG seviyesi genel olarak dengeli.'
    st.markdown(
        f"""<div class="scout-card">
<div style="display:flex;align-items:center;gap:16px;">
<img src="{get_player_image(row['Oyuncu'])}" style="width:72px;height:72px;border-radius:50%;object-fit:cover;border:2px solid #3b82f6;">
<div><div style="font-size:1.25rem;font-weight:800;color:#f8fafc;">{row['Oyuncu']}</div>
<div style="color:#94a3b8;font-size:.84rem;margin-top:4px;">{row['Takım']} · {row['Mevki']}</div>
<div class="role-pill" style="margin-top:8px;">{role['title']}</div></div>
</div>
<div class="analysis-note"><b>Otomatik scouting özeti:</b> {finishing} Profilde öne çıkan alanlar <b>{strong}</b>, en düşük göreli alan <b>{weak}</b>. Bu bölüm istatistik bazlı yorum üretir.</div>
<div style="color:#cbd5e1;font-size:.86rem;line-height:1.7;"><b>Rol:</b> {role['desc']}<br><b>Öne çıkan metrikler:</b> {', '.join(role['pillars'])}<br><b>Turnuva puanı:</b> {_num(row,'Turnuva Puanı'):.1f}/10</div>
</div>""",
        unsafe_allow_html=True,
    )


@st.cache_data
def load_player_match_trends(comp_name):
    matches = load_matches_by_competition(comp_name)
    rows=[]
    for _, match in matches.iterrows():
        try:
            ev = load_match_events(match['match_id'])
        except Exception:
            continue
        if ev is None or ev.empty or 'player' not in ev.columns:
            continue
        for player, group in ev.dropna(subset=['player']).groupby('player'):
            shots = group[group['type']=='Shot'].copy()
            xg=0.0; goals=0
            if not shots.empty and 'location' in shots.columns:
                shots = shots[shots['location'].apply(lambda x:isinstance(x,(list,tuple)) and len(x)>=2)].copy()
                if not shots.empty:
                    shots['x']=shots['location'].apply(lambda x:x[0]); shots['y']=shots['location'].apply(lambda x:x[1])
                    shots['distance']=np.sqrt((120-shots['x'])**2+(40-shots['y'])**2)
                    shots['angle_deg']=np.degrees(np.arctan2(8*(120-shots['x']),((120-shots['x'])**2+(40-shots['y'])**2-16)))
                    shots['xg']=model.predict_proba(shots[['distance','angle_deg']])[:,1] if model else .1
                    xg=float(shots['xg'].sum()); goals=int((shots['shot_outcome']=='Goal').sum()) if 'shot_outcome' in shots.columns else 0
            passes=group[group['type']=='Pass']
            assists=int((passes['pass_goal_assist']==True).sum()) if 'pass_goal_assist' in passes.columns else 0
            pos=group['position'].dropna().iloc[0] if 'position' in group.columns and not group['position'].dropna().empty else 'Alan Oyuncusu'
            team=group['team'].dropna().iloc[0] if 'team' in group.columns and not group['team'].dropna().empty else 'Bilinmiyor'
            rows.append({'Oyuncu':player,'Maç':match['match_label'],'Takım':team,'Rating':calculate_match_rating(group,pos),'xG':round(xg,2),'Gol':goals,'Asist':assists})
    return pd.DataFrame(rows)


def render_match_story(events, home_team, away_team, home_score, away_score, home_xg, away_xg, home_shots, away_shots):
    goals = events[events['type']=='Goal'] if 'type' in events.columns else pd.DataFrame()
    result = home_team if home_score>away_score else away_team if away_score>home_score else 'Berabere'
    xg_edge = home_team if home_xg>away_xg else away_team if away_xg>home_xg else 'Dengede'
    note = 'xG üretimi dengeli.' if abs(home_xg-away_xg)<.35 else f'{xg_edge}, pozisyon kalitesi tarafında öne çıktı.'
    if len(goals)>=3: note += ' Yüksek gol sayısı maçın akışının birkaç kez değiştiğini gösteriyor.'
    st.markdown(f"""<div class="scout-card"><div style="display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap;">
<div><div style="color:#64748b;font-size:.72rem;font-weight:800;letter-spacing:.8px;">MAÇIN HİKAYESİ</div>
<div style="font-size:1.25rem;font-weight:800;color:#f8fafc;margin-top:5px;">{home_team} {home_score} — {away_score} {away_team}</div></div>
<div style="text-align:right;color:#94a3b8;font-size:.82rem;">Sonuç: <b style="color:#60a5fa;">{result}</b><br>xG üstünlüğü: <b style="color:#22c55e;">{xg_edge}</b></div>
</div><div class="analysis-note" style="margin-bottom:0;"><b>Temel sinyal:</b> {note}<br><b>Şutlar:</b> {home_team} {home_shots} — {away_shots} {away_team} · <b>xG:</b> {home_xg:.2f} — {away_xg:.2f}</div></div>""",unsafe_allow_html=True)


def team_profile_indices(row):
    return {
        'Hücum': float(np.mean([_num(row,'Maç Başı Attığı Gol'),_num(row,'Maç Başı xG'),_num(row,'Maç Başı Şut')])),
        'Üretim': float(np.mean([_num(row,'Maç Başı Kilit Pas'),_num(row,'Maç Başı 3. Bölgeye Pas'),_num(row,'Maç Başı Ceza Sahasına Pas')])),
        'Pres': float(np.mean([_num(row,'Maç Başı Pres / Baskı'),_num(row,'Maç Başı Pas Kesme')])),
        'Kontrol': float(np.mean([_num(row,'Maç Başı Pas'),_num(row,'xA Verimliliği (%)')/10])),
    }


def render_team_profile(df_teams, team_name):
    row=df_teams[df_teams['Takım']==team_name].iloc[0]
    idx=team_profile_indices(row)
    strongest=max(idx.items(),key=lambda x:x[1])[0]
    st.markdown(f"""<div class="scout-card"><div style="display:flex;justify-content:space-between;align-items:center;"><div><div style="font-size:1.25rem;font-weight:800;color:#f8fafc;">{team_name}</div><div style="color:#94a3b8;font-size:.82rem;">Takım oyun profili</div></div><div class="role-pill">Öne çıkan: {strongest}</div></div><div class="analysis-note">Bu profil, takımın maç başı üretim ve savunma metriklerinden türetilen hızlı bir özet olarak düşünülmelidir.</div></div>""",unsafe_allow_html=True)
    cols=st.columns(4)
    for c,(label,val) in zip(cols,idx.items()):
        with c: st.metric(label,f'{val:.1f}')




def apply_premium_plotly(fig, height=None, title=None):
    fig.update_layout(
        paper_bgcolor='#101b2d',
        plot_bgcolor='#101b2d',
        font=dict(color='#cbd5e1', family='Inter, sans-serif', size=11),
        margin=dict(l=28, r=28, t=52 if title or fig.layout.title.text else 22, b=24),
        height=height or 360,
        hoverlabel=dict(bgcolor='#0b1525', font_color='#f8fafc', bordercolor='#304765'),
        legend=dict(bgcolor='rgba(0,0,0,0)', font=dict(color='#cbd5e1')),
    )
    if title:
        fig.update_layout(title=dict(text=title, font=dict(size=15, color='#f8fafc'), x=.02))
    return fig

# ==============================================================================

# ==============================================================================
# SCOUT BOARD
# ==============================================================================
SCOUT_BOARD_KEY = "scout_board"

if SCOUT_BOARD_KEY not in st.session_state:
    st.session_state[SCOUT_BOARD_KEY] = []

def toggle_scout_player(player_name):
    board = st.session_state[SCOUT_BOARD_KEY]
    if player_name in board:
        board.remove(player_name)
    else:
        board.append(player_name)

def is_scouted(player_name):
    return player_name in st.session_state[SCOUT_BOARD_KEY]


# ==============================================================================
# GELİŞMİŞ SCOUTING YARDIMCILARI
# ==============================================================================

def scouting_profile_text(row):
    def n(col):
        try:
            return float(row.get(col, 0) or 0)
        except Exception:
            return 0.0

    key_pass = n("Kilit Pas")
    xg = n("Beklenen Gol (xG)")
    goals = n("Gol")
    dribbles = n("Başarılı Dribbling")
    pressure = n("Pres / Baskı")

    if key_pass >= 10:
        archetype = "Yaratıcı oyun kurucu"
    elif xg >= 2 and goals >= 2:
        archetype = "Skor odaklı hücumcu"
    elif dribbles >= 5:
        archetype = "1v1 odaklı taşıyıcı"
    elif pressure >= 10:
        archetype = "Pres ve yoğunluk oyuncusu"
    else:
        archetype = "Dengeli profil"

    strengths = {
        "Gol": goals,
        "xG": xg,
        "Asist": n("Asist"),
        "Kilit Pas": key_pass,
        "İlerletici Pas": n("İlerletici Pas"),
        "Dribbling": dribbles,
        "Pres": pressure,
        "Top Kazanma": n("Sahipsiz Top Kazanımı"),
    }
    top = ", ".join(k for k, _ in sorted(strengths.items(), key=lambda x: x[1], reverse=True)[:3])

    return (
        f"{archetype} profiline yakın. Öne çıkan alanlar: {top}. "
        f"Turnuva puanı {n('Turnuva Puanı'):.1f}/10. "
        f"Gol ({goals:.0f}) ve xG ({xg:.2f}) birlikte değerlendirildiğinde bitiricilik seviyesi ayrıca incelenebilir."
    )


def build_player_compare_table(df, p1_name, p2_name):
    r1 = df[df["Oyuncu"] == p1_name].iloc[0]
    r2 = df[df["Oyuncu"] == p2_name].iloc[0]
    mapping = [
        ("Turnuva Puanı", "Turnuva Puanı"),
        ("Gol", "Gol"),
        ("xG", "Beklenen Gol (xG)"),
        ("Asist", "Asist"),
        ("xA", "Beklenen Asist (xA)"),
        ("Kilit Pas", "Kilit Pas"),
        ("İlerletici Pas", "İlerletici Pas"),
        ("Pas %", "Pas İsabet Yüzdesi (%)"),
        ("Dribbling", "Başarılı Dribbling"),
        ("Pres", "Pres / Baskı"),
        ("Interception", "Pas Kesme (Interception)"),
    ]
    rows = []
    for label, key in mapping:
        try:
            v1 = float(r1.get(key, 0) or 0)
        except Exception:
            v1 = 0
        try:
            v2 = float(r2.get(key, 0) or 0)
        except Exception:
            v2 = 0
        rows.append({
            "Metrik": label,
            p1_name: round(v1, 2),
            p2_name: round(v2, 2),
            "Üstün": p1_name if v1 > v2 else p2_name if v2 > v1 else "Eşit",
        })
    return pd.DataFrame(rows)


def render_scout_board(df):
    board = [p for p in st.session_state.get(SCOUT_BOARD_KEY, []) if p in set(df["Oyuncu"])]
    st.session_state[SCOUT_BOARD_KEY] = board

    if not board:
        st.markdown(
            '<div class="analysis-note">⭐ Scout Board boş. Oyuncu kartlarındaki butonla oyuncu ekleyebilirsiniz.</div>',
            unsafe_allow_html=True,
        )
        return

    cols = st.columns(min(4, len(board)))
    for c, player in zip(cols, board[:4]):
        row = df[df["Oyuncu"] == player].iloc[0]
        with c:
            st.markdown(
                f"""<div class="leader-card">
<div style="font-weight:800;color:#f8fafc;">⭐ {player}</div>
<div style="color:#94a3b8;font-size:.78rem;">{row['Takım']} · {row['Mevki']}</div>
<div style="font-size:1.4rem;font-weight:800;color:#60a5fa;margin-top:7px;">
{row['Turnuva Puanı']:.1f}
</div>
</div>""",
                unsafe_allow_html=True,
            )

    if len(board) >= 2:
        selected_metric = st.selectbox(
            "Scout Board metriği",
            ["Turnuva Puanı", "Gol", "Beklenen Gol (xG)", "Asist", "Kilit Pas", "Pres / Baskı"],
            key="scout_board_metric",
        )
        chart_df = df[df["Oyuncu"].isin(board)].sort_values(selected_metric, ascending=True)
        fig = px.bar(
            chart_df,
            x=selected_metric,
            y="Oyuncu",
            orientation="h",
            title=f"⭐ Scout Board — {selected_metric}",
        )
        apply_premium_plotly(fig, 330)
        st.plotly_chart(fig, use_container_width=True)

# GLOBAL ÜST ALAN — TURNUVA → DASHBOARD → ANALİZ
# ==============================================================================

st.markdown('<div class="top-progress"></div>', unsafe_allow_html=True)

st.markdown("""<div class="studio-brand">
<h1>⚽ Futbol Analiz Stüdyosu</h1>
<p>Data-driven football intelligence platform</p>
</div>""", unsafe_allow_html=True)

st.markdown('<div class="tournament-shell"><div class="tournament-label">🏆 İncelenecek Turnuva</div>', unsafe_allow_html=True)
selected_comp = st.selectbox(
    'İncelenecek Turnuva',
    list(COMPETITIONS.keys()),
    index=None,
    placeholder='Analiz etmek istediğiniz turnuvayı seçin...',
    label_visibility='collapsed',
)
st.markdown('</div>', unsafe_allow_html=True)

if selected_comp is None:
    st.markdown(
        """<div class="home-hero">
<div class="home-content">
<div class="home-badge">⚽ FUTBOL ANALİZ PLATFORMU</div>
<div class="home-title">
Oyunu verilerle<br>
<span>keşfet.</span>
</div>
<div class="home-subtitle">
Futbolu yalnızca izleme.
Verilerin arkasındaki hikâyeyi keşfet.
Maçları, oyuncuları, takımları ve taktikleri
tek bir analiz stüdyosunda incele.
</div>
<div class="home-features">
<div class="home-feature">
<div class="home-feature-icon">🏟️</div>
<b>Maç Analizi</b>
<small>xG · Şut · Pas · Momentum</small>
</div>
<div class="home-feature">
<div class="home-feature-icon">👤</div>
<b>Oyuncu Scouting</b>
<small>Rating · Radar · Benzerlik</small>
</div>
<div class="home-feature">
<div class="home-feature-icon">🛡️</div>
<b>Takım Analizi</b>
<small>PPDA · Radar · Oyun Profili</small>
</div>
<div class="home-feature">
<div class="home-feature-icon">🎯</div>
<b>Taktik Haritalar</b>
<small>Zone 14 · Çeyrekler · Isı Haritası</small>
</div>
</div>
</div>
</div>""",
        unsafe_allow_html=True
    )

    st.markdown(
        """<div class="home-cta">
<strong>Başlamak için yukarıdan bir turnuva seçin</strong>
<span class="home-cta-arrow">↓</span>
</div>""",
        unsafe_allow_html=True
    )

    st.markdown(
        """<div class="home-bottom">
<div class="home-info-card">
<div class="home-info-label">ANALİZ MOTORU</div>
<div class="home-info-title">Veriden içgörüye.</div>
<div class="home-info-text">
StatsBomb olay verileri üzerinden maç,
oyuncu ve takım performansını farklı
perspektiflerden inceleyin.
</div>
</div>
<div class="home-info-card">
<div class="home-info-label">WORKFLOW</div>
<div class="home-info-title">Turnuva → Analiz → İçgörü</div>
<div class="home-info-text">
Bir turnuva seçin ve analiz merkezine
geçerek oyunun detaylarına inin.
</div>
</div>
</div>""",
        unsafe_allow_html=True
    )

    st.stop()

tour = TOURNAMENT_INFO[selected_comp]
st.markdown(f"""<div class="hero-panel"><div class="hero-image" style="background-image:url('{tour['image']}');"></div><div class="hero-overlay"></div><div class="hero-content">
<div class="eyebrow">🏆 {tour['tag']}</div><div class="hero-title">{tour['title']}</div>
<div class="hero-subtitle">📍 {tour['subtitle']} · 🏆 Şampiyon: {tour['champion_display']}</div>
<div class="hero-description">{tour['description']}</div>
<div class="hero-meta"><div class="hero-chip">📅 {tour['date']}</div><div class="hero-chip">👥 {tour['teams']}</div><div class="hero-chip">⚽ {tour['matches']}</div></div>
</div></div>""", unsafe_allow_html=True)

st.markdown(f'<div class="breadcrumb">Futbol Analiz Stüdyosu <span>›</span> <b>{tour["title"]}</b> <span>›</span> <b>Analiz Merkezi</b></div>', unsafe_allow_html=True)
st.markdown('<div class="section-kicker">ANALİZ MERKEZİ</div>', unsafe_allow_html=True)
app_mode = st.radio('Navigasyon', [
    '🏠 Ana Sayfa',
    '🏟 Maç',
    '👤 Oyuncular',
    '🎯 Taktik',
    '🛡 Takımlar',
], label_visibility='collapsed')

# ==============================================================================
# MOD 0: TURNUVA DASHBOARD
# ==============================================================================
if app_mode == '🏠 Ana Sayfa':
    st.markdown(f'<div class="analysis-note"><b>{tour["title"]}</b> için turnuvanın genel fotoğrafı aşağıda. Liderleri, takım profillerini ve performans eğilimlerini keşfedin.</div>', unsafe_allow_html=True)
    with st.spinner('Turnuva dashboardu hazırlanıyor...'):
        df_dash_players = load_tournament_player_stats(selected_comp)
        df_dash_teams = load_tournament_team_stats(selected_comp)
    if not df_dash_players.empty:
        total_goals=int(df_dash_players['Gol'].sum())
        total_xg=float(df_dash_players['Beklenen Gol (xG)'].sum())
        total_assists=int(df_dash_players['Asist'].sum())
        pool=int(df_dash_players['Oyuncu'].nunique())
        st.markdown(f'''<div class="kpi-grid">
<div class="kpi-card"><div class="kpi-icon">⚽</div><div class="kpi-label">Toplam Gol</div><div class="kpi-value">{total_goals}</div><div class="kpi-caption">Turnuva genelinde</div></div>
<div class="kpi-card"><div class="kpi-icon">🎯</div><div class="kpi-label">Toplam xG</div><div class="kpi-value">{total_xg:.1f}</div><div class="kpi-caption">Pozisyon kalitesi</div></div>
<div class="kpi-card"><div class="kpi-icon">🅰️</div><div class="kpi-label">Toplam Asist</div><div class="kpi-value">{total_assists}</div><div class="kpi-caption">Son pas katkısı</div></div>
<div class="kpi-card"><div class="kpi-icon">👥</div><div class="kpi-label">Oyuncu Havuzu</div><div class="kpi-value">{pool}</div><div class="kpi-caption">Analiz edilebilir oyuncu</div></div>
</div>''', unsafe_allow_html=True)

        st.markdown('<div class="section-kicker">TURNUVANIN EN İYİLERİ</div>', unsafe_allow_html=True)
        top_rating=df_dash_players.sort_values('Turnuva Puanı',ascending=False).head(5)
        top_goals=df_dash_players.sort_values(['Gol','Beklenen Gol (xG)'],ascending=False).head(5)
        top_key=df_dash_players.sort_values('Kilit Pas',ascending=False).head(5)
        c1,c2,c3=st.columns(3)
        with c1:
            st.markdown('<div class="leader-card"><b>⭐ Rating Liderleri</b>',unsafe_allow_html=True)
            for i,(_,r) in enumerate(top_rating.iterrows(),1): st.markdown(f'<div style="padding:9px 0;border-bottom:1px solid #213149;display:flex;justify-content:space-between;"><span>{i}. {r["Oyuncu"]}</span><b style="color:#60a5fa;">{r["Turnuva Puanı"]:.1f}</b></div>',unsafe_allow_html=True)
            st.markdown('</div>',unsafe_allow_html=True)
        with c2:
            st.markdown('<div class="leader-card"><b>⚽ Golcü Liderleri</b>',unsafe_allow_html=True)
            for i,(_,r) in enumerate(top_goals.iterrows(),1): st.markdown(f'<div style="padding:9px 0;border-bottom:1px solid #213149;display:flex;justify-content:space-between;"><span>{i}. {r["Oyuncu"]}</span><b style="color:#22c55e;">{int(r["Gol"])} gol</b></div>',unsafe_allow_html=True)
            st.markdown('</div>',unsafe_allow_html=True)
        with c3:
            st.markdown('<div class="leader-card"><b>🎯 Kilit Pas Liderleri</b>',unsafe_allow_html=True)
            for i,(_,r) in enumerate(top_key.iterrows(),1): st.markdown(f'<div style="padding:9px 0;border-bottom:1px solid #213149;display:flex;justify-content:space-between;"><span>{i}. {r["Oyuncu"]}</span><b style="color:#a78bfa;">{int(r["Kilit Pas"])}</b></div>',unsafe_allow_html=True)
            st.markdown('</div>',unsafe_allow_html=True)

        st.markdown('<div class="section-kicker">PERFORMANS GRAFİKLERİ</div>',unsafe_allow_html=True)
        g1,g2=st.columns(2)
        with g1:
            rplot=top_rating.sort_values('Turnuva Puanı')
            fig=px.bar(rplot,x='Turnuva Puanı',y='Oyuncu',orientation='h',title='⭐ En Yüksek Turnuva Puanları')
            apply_premium_plotly(fig, 360)
            st.plotly_chart(fig,use_container_width=True)
        with g2:
            if not df_dash_teams.empty:
                tplot=df_dash_teams.sort_values('Maç Başı xG',ascending=False).head(10)
                fig=px.bar(tplot,x='Maç Başı xG',y='Takım',orientation='h',title='🎯 Takım Başına xG')
                apply_premium_plotly(fig, 360)
                st.plotly_chart(fig,use_container_width=True)

        if not df_dash_teams.empty:
            st.markdown('<div class="section-kicker">OYUN PROFİLLERİ</div>',unsafe_allow_html=True)
            team_dash=st.selectbox('Hızlı takım profili:',sorted(df_dash_teams['Takım'].tolist()),key='dash_team_profile')
            render_team_profile(df_dash_teams,team_dash)
    else:
        st.warning('Bu turnuva için analiz verisi oluşturulamadı.')

# ==============================================================================
# MOD 1: TEK MAÇ ANALİZİ
# ==============================================================================
elif app_mode == '🏟 Maç':
  st.markdown(f'<div class="breadcrumb">Futbol Analiz Stüdyosu › <b>{tour["title"]}</b> › <b>Maç Analizi</b></div>', unsafe_allow_html=True)
  matches_df = load_matches_by_competition(selected_comp)

  col_s1, col_s2 = st.columns([1, 2])
  with col_s1:
    stages = ['Tüm Maçlar'] + matches_df['stage_tr'].dropna().unique().tolist()
    selected_stage = st.selectbox('Turnuva Aşaması:', stages)
  with col_s2:
    search_query = st.text_input('🔍 Takım Ara:', '')

  filtered_by_stage = (
      matches_df[matches_df['stage_tr'] == selected_stage]
      if selected_stage != 'Tüm Maçlar'
      else matches_df
  )
  final_matches = (
      filtered_by_stage[
          filtered_by_stage['match_label']
          .str.lower()
          .str.contains(search_query.lower())
      ]
      if search_query
      else filtered_by_stage
  )

  if final_matches.empty:
    final_matches = matches_df

  match_options = final_matches['match_label'].tolist()
  selected_match_name = st.selectbox(
      'Karşılaşma Seçiniz:',
      match_options,
      format_func=lambda x: (
          f"{x} ({final_matches[final_matches['match_label'] == x].iloc[0]['stage_tr']})"
      ),
  )

  match_row = matches_df[
      matches_df['match_label'] == selected_match_name
  ].iloc[0]
  events = load_match_events(match_row['match_id'])

  home_team = match_row['home_team']
  away_team = match_row['away_team']

  col_f1, col_f2 = st.columns(2)
  with col_f1:
    selected_team = st.radio(
        'İncelenecek Takım:', [f'{home_team}', f'{away_team}']
    )
    selected_team_clean = home_team if home_team in selected_team else away_team
  with col_f2:
    team_events_all = events[events['team'] == selected_team_clean]
    all_players = (
        ['Tüm Oyuncular']
        + team_events_all['player'].dropna().unique().tolist()
        if 'player' in team_events_all.columns
        else ['Tüm Oyuncular']
    )
    selected_player = st.selectbox('Oyuncu Filtresi:', all_players)

  col_k1, col_k2, col_k3, col_k4 = st.columns(4)
  with col_k1:
    show_shots = st.checkbox('Şutlar & Goller', value=True)
  with col_k2:
    show_passes = st.checkbox('Paslar & Oyuncular', value=True)
  with col_k3:
    show_heatmap = st.checkbox('Aksiyon Isı Haritası', value=False)
  with col_k4:
    show_tactical = st.checkbox('Taktik Bölge (Zone 14)', value=True)

  # Metrik Hesaplamaları
  shots_all = events[events['type'] == 'Shot'].copy()
  if not shots_all.empty:
    shots_all['x'] = shots_all['location'].apply(lambda l: l[0])
    shots_all['y'] = shots_all['location'].apply(lambda l: l[1])
    shots_all['distance'] = np.sqrt(
        (120 - shots_all['x']) ** 2 + (40 - shots_all['y']) ** 2
    )
    shots_all['angle_deg'] = np.degrees(
        np.arctan2(
            8 * (120 - shots_all['x']),
            ((120 - shots_all['x']) ** 2 + (40 - shots_all['y']) ** 2 - 16),
        )
    )
    if model:
      shots_all['xg'] = model.predict_proba(
          shots_all[['distance', 'angle_deg']]
      )[:, 1]
    else:
      shots_all['xg'] = 0.1
    home_xg = shots_all[shots_all['team'] == home_team]['xg'].sum()
    away_xg = shots_all[shots_all['team'] == away_team]['xg'].sum()
  else:
    home_xg, away_xg = 0.0, 0.0

  home_shots_cnt = len(
      events[(events['team'] == home_team) & (events['type'] == 'Shot')]
  )
  away_shots_cnt = len(
      events[(events['team'] == away_team) & (events['type'] == 'Shot')]
  )

  passes_all = events[events['type'] == 'Pass']
  home_passes_cnt = len(passes_all[passes_all['team'] == home_team])
  away_passes_cnt = len(passes_all[passes_all['team'] == away_team])
  tot_passes = max(home_passes_cnt + away_passes_cnt, 1)
  home_possession = int((home_passes_cnt / tot_passes) * 100)
  away_possession = 100 - home_possession

  # --- TEK MAÇ İÇİN PPDA HESABI ---
  home_opp_p, home_def_a = compute_ppda_for_match(events, home_team, away_team)
  away_opp_p, away_def_a = compute_ppda_for_match(events, away_team, home_team)
  home_ppda = calc_ppda_value(home_opp_p, home_def_a)
  away_ppda = calc_ppda_value(away_opp_p, away_def_a)

  home_goals_match = int(match_row['home_score'])
  away_goals_match = int(match_row['away_score'])
  home_xg_eff_match = (
      round((home_goals_match / home_xg) * 100, 1) if home_xg > 0 else 0.0
  )
  away_xg_eff_match = (
      round((away_goals_match / away_xg) * 100, 1) if away_xg > 0 else 0.0
  )

  home_flag = get_flag(home_team)
  away_flag = get_flag(away_team)

  st.markdown(
      f"""<div class="match-hero">
<div class="match-hero-row">
<div class="match-team"><img src="{home_flag}"><div class="match-team-name">{home_team}</div></div>
<div class="score-block">
<div class="score-main">{match_row['home_score']} — {match_row['away_score']}</div>
<div class="score-caption">{match_row.get('competition_stage', 'Match')}</div>
<div class="score-xg">xG {home_xg:.2f} — {away_xg:.2f}</div>
</div>
<div class="match-team"><img src="{away_flag}"><div class="match-team-name">{away_team}</div></div>
</div>
<div class="match-substats">
<span class="match-pill">⚽ Şut {home_shots_cnt} — {away_shots_cnt}</span>
<span class="match-pill">📊 Topla Oynama %{home_possession} — %{away_possession}</span>
<span class="match-pill">🧠 PPDA {home_ppda:.2f} — {away_ppda:.2f}</span>
</div>
</div>""",
      unsafe_allow_html=True,
  )

  tab_pitch, tab_stats, tab_events, tab_lineups, tab_players, tab_network = st.tabs([
      '🏟️ Saha & Taktik Harita',
      '📊 Maç İstatistikleri',
      '⏱️ Maç Akışı & Olaylar',
      '📋 Saha İçi Kadrolar',
      '🌟 Oyuncu Hub',
      '🔗 Pas Ağı',
  ])

  # 1. SEKME: SAHA HARİTASI
  with tab_pitch:
    fig = go.Figure()

    def get_pitch_shapes():
      shapes = [
          dict(
              type='rect',
              x0=0,
              y0=0,
              x1=120,
              y1=80,
              line=dict(color='#33435d', width=2),
          ),
          dict(
              type='line',
              x0=60,
              y0=0,
              x1=60,
              y1=80,
              line=dict(color='#33435d', width=1.5),
          ),
          dict(
              type='rect',
              x0=0,
              y0=18,
              x1=18,
              y1=62,
              line=dict(color='#33435d', width=1.5),
          ),
          dict(
              type='rect',
              x0=102,
              y0=18,
              x1=120,
              y1=62,
              line=dict(color='#33435d', width=1.5),
          ),
          dict(
              type='rect',
              x0=0,
              y0=30,
              x1=6,
              y1=50,
              line=dict(color='#33435d', width=1),
          ),
          dict(
              type='rect',
              x0=114,
              y0=30,
              x1=120,
              y1=50,
              line=dict(color='#33435d', width=1),
          ),
      ]
      theta = np.linspace(0, 2 * np.pi, 100)
      cx, cy = 60 + 9.15 * np.cos(theta), 40 + 9.15 * np.sin(theta)
      path_center = (
          f'M {cx[0]},{cy[0]} '
          + ' '.join([f'L {x},{y}' for x, y in zip(cx[1:], cy[1:])])
          + ' Z'
      )
      shapes.append(
          dict(
              type='path',
              path=path_center,
              line=dict(color='#33435d', width=1.5),
          )
      )

      arc_theta = np.linspace(-0.92, 0.92, 50)
      arc_x_left = 12 + 9.15 * np.cos(arc_theta)
      arc_y_left = 40 + 9.15 * np.sin(arc_theta)
      shapes.append(
          dict(
              type='path',
              path=(
                  'M '
                  + ' '.join(
                      [f'{x},{y}' for x, y in zip(arc_x_left, arc_y_left)]
                  )
              ),
              line=dict(color='#33435d', width=1.5),
          )
      )

      arc_x_right = 108 - 9.15 * np.cos(arc_theta)
      arc_y_right = 40 + 9.15 * np.sin(arc_theta)
      shapes.append(
          dict(
              type='path',
              path=(
                  'M '
                  + ' '.join(
                      [f'{x},{y}' for x, y in zip(arc_x_right, arc_y_right)]
                  )
              ),
              line=dict(color='#33435d', width=1.5),
          )
      )
      return shapes

    def get_tactical_shapes():
      return [
          dict(
              type='line',
              x0=0,
              y0=18,
              x1=120,
              y1=18,
              line=dict(color='#38bdf8', width=1, dash='dot'),
          ),
          dict(
              type='line',
              x0=0,
              y0=30,
              x1=120,
              y1=30,
              line=dict(color='#38bdf8', width=1, dash='dot'),
          ),
          dict(
              type='line',
              x0=0,
              y0=50,
              x1=120,
              y1=50,
              line=dict(color='#38bdf8', width=1, dash='dot'),
          ),
          dict(
              type='line',
              x0=0,
              y0=62,
              x1=120,
              y1=62,
              line=dict(color='#38bdf8', width=1, dash='dot'),
          ),
          dict(
              type='rect',
              x0=80,
              y0=18,
              x1=102,
              y1=30,
              fillcolor='rgba(56, 189, 248, 0.08)',
              line=dict(width=0),
          ),
          dict(
              type='rect',
              x0=80,
              y0=50,
              x1=102,
              y1=62,
              fillcolor='rgba(56, 189, 248, 0.08)',
              line=dict(width=0),
          ),
          dict(
              type='rect',
              x0=80,
              y0=30,
              x1=100,
              y1=50,
              fillcolor='rgba(250, 204, 21, 0.18)',
              line=dict(color='#facc15', width=1.5, dash='dash'),
          ),
      ]

    for shape in get_pitch_shapes():
      fig.add_shape(shape)
    if show_tactical:
      for shape in get_tactical_shapes():
        fig.add_shape(shape)

    team_events = events[events['team'] == selected_team_clean].copy()
    if selected_player != 'Tüm Oyuncular':
      team_events = team_events[team_events['player'] == selected_player]

    if show_heatmap:
      loc_events = team_events.dropna(subset=['location'])
      if not loc_events.empty:
        fig.add_trace(
            go.Histogram2dContour(
                x=loc_events['location'].apply(lambda l: l[0]),
                y=loc_events['location'].apply(lambda l: l[1]),
                colorscale='Hot',
                reversescale=True,
                opacity=0.35,
                showscale=False,
                ncontours=15,
            )
        )

    if show_passes:
      passes = team_events[team_events['type'] == 'Pass'].dropna(
          subset=['pass_end_location']
      )
      for _, p in passes.head(30).iterrows():
        x0, y0 = p['location'][0], p['location'][1]
        x1, y1 = p['pass_end_location'][0], p['pass_end_location'][1]
        hover_text = (
            f"<b>Pas Atan:</b> {p.get('player', 'Bilinmiyor')}<br><b>Pas"
            f" Alan:</b> {p.get('pass_recipient', 'Bilinmiyor')}<br><b>Dakika:</b>"
            f" {p['minute']}'"
        )
        fig.add_trace(
            go.Scatter(
                x=[x0, x1],
                y=[y0, y1],
                mode='lines+markers',
                line=dict(color='#38bdf8', width=1.5),
                marker=dict(size=[3, 5], color='#38bdf8'),
                hoverinfo='text',
                hovertext=hover_text,
                showlegend=False,
            )
        )

    if show_shots:
      shots = team_events[team_events['type'] == 'Shot'].copy()
      if not shots.empty:
        shots['x'] = shots['location'].apply(lambda l: l[0])
        shots['y'] = shots['location'].apply(lambda l: l[1])
        shots['distance'] = np.sqrt(
            (120 - shots['x']) ** 2 + (40 - shots['y']) ** 2
        )
        shots['angle_deg'] = np.degrees(
            np.arctan2(
                8 * (120 - shots['x']),
                ((120 - shots['x']) ** 2 + (40 - shots['y']) ** 2 - 16),
            )
        )
        if model:
          shots['xg'] = model.predict_proba(shots[['distance', 'angle_deg']])[
              :, 1
          ]
        else:
          shots['xg'] = 0.1

        for _, s in shots.iterrows():
          is_goal = s['shot_outcome'] == 'Goal'
          color = '#22c55e' if is_goal else '#ef4444'
          end_x = (
              s['shot_end_location'][0]
              if (
                  'shot_end_location' in s
                  and isinstance(s['shot_end_location'], (list, tuple))
              )
              else 120
          )
          end_y = (
              s['shot_end_location'][1]
              if (
                  'shot_end_location' in s
                  and isinstance(s['shot_end_location'], (list, tuple))
              )
              else 40
          )

          fig.add_annotation(
              x=end_x,
              y=end_y,
              ax=s['x'],
              ay=s['y'],
              xref='x',
              yref='y',
              axref='x',
              ayref='y',
              showarrow=True,
              arrowhead=3,
              arrowsize=1.2,
              arrowwidth=1.5,
              arrowcolor=color,
              opacity=0.85,
          )

          hover_info = (
              f"<b>Oyuncu:</b> {s['player']}<br><b>Dakika:</b>"
              f" {s['minute']}'<br><b>Sonuç:</b> {'⚽ GOL!' if is_goal else '❌ Kaçtı'}<br><b>xG:</b>"
              f' {s["xg"]:.2f}'
          )
          fig.add_trace(
              go.Scatter(
                  x=[s['x']],
                  y=[s['y']],
                  mode='markers',
                  marker=dict(
                      size=s['xg'] * 28 + 8,
                      color=color,
                      line=dict(color='white', width=1),
                  ),
                  hoverinfo='text',
                  hovertext=hover_info,
                  showlegend=False,
              )
          )

    fig.update_xaxes(
        range=[-3, 123], showgrid=False, zeroline=False, visible=False
    )
    fig.update_yaxes(
        range=[-3, 83],
        showgrid=False,
        zeroline=False,
        visible=False,
        scaleanchor='x',
        scaleratio=1,
        autorange='reversed',
    )
    fig.update_layout(
        width=1000,
        height=520,
        paper_bgcolor='#121826',
        plot_bgcolor='#121826',
        margin=dict(l=10, r=10, t=10, b=10),
    )

    st.plotly_chart(fig, use_container_width=True)

    # Zone 14 & Half-Space Kartları
    all_act_cnt = max(len(team_events), 1)
    z14_cnt = len(
        team_events[
            team_events['location'].apply(
                lambda l: (
                    isinstance(l, (list, tuple))
                    and len(l) >= 2
                    and 80 <= l[0] <= 100
                    and 30 <= l[1] <= 50
                )
            )
        ]
    )
    hs_left_cnt = len(
        team_events[
            team_events['location'].apply(
                lambda l: (
                    isinstance(l, (list, tuple))
                    and len(l) >= 2
                    and 80 <= l[0] <= 102
                    and 18 <= l[1] <= 30
                )
            )
        ]
    )
    hs_right_cnt = len(
        team_events[
            team_events['location'].apply(
                lambda l: (
                    isinstance(l, (list, tuple))
                    and len(l) >= 2
                    and 80 <= l[0] <= 102
                    and 50 <= l[1] <= 62
                )
            )
        ]
    )

    st.markdown(
        '<div class="sofa-box"><div class="sofa-box-title">🎯 Zone 14 &'
        ' Half-Space Taktik Üretkenlik Karnesi</div>',
        unsafe_allow_html=True,
    )
    z1, z2, z3 = st.columns(3)
    with z1:
      st.metric(
          'Zone 14 Aksiyonu (Ceza Sahası Yayı)',
          f'{z14_cnt}',
          f'%{(z14_cnt/all_act_cnt)*100:.1f} Toplam Pay',
      )
    with z2:
      st.metric(
          'Sol Half-Space Üretkenliği',
          f'{hs_left_cnt}',
          f'%{(hs_left_cnt/all_act_cnt)*100:.1f} Toplam Pay',
      )
    with z3:
      st.metric(
          'Sağ Half-Space Üretkenliği',
          f'{hs_right_cnt}',
          f'%{(hs_right_cnt/all_act_cnt)*100:.1f} Toplam Pay',
      )
    st.markdown('</div>', unsafe_allow_html=True)

  # 2. SEKME: SOFASCORE DETAYLI MAÇ İSTATİSTİKLERİ & xG MOMENTUM GRAPH
  with tab_stats:
    st.markdown(
        f"""<div style="display: flex; justify-content: center; align-items: center; gap: 12px; margin-bottom: 20px;">
<img class="flag-img" src="{home_flag}" width="32"> <span style="font-size: 1.15rem; font-weight: 700;">{home_team}</span>
<span style="color: #64748b; font-size: 0.9rem;">VS</span>
<span style="font-size: 1.15rem; font-weight: 700;">{away_team}</span> <img class="flag-img" src="{away_flag}" width="32">
</div>""",
        unsafe_allow_html=True,
    )

    shots_match = events[events['type'] == 'Shot'].copy()
    if not shots_match.empty:
      shots_match['x'] = shots_match['location'].apply(
          lambda l: l[0] if isinstance(l, (list, tuple)) else 0
      )
      shots_match['y'] = shots_match['location'].apply(
          lambda l: l[1] if isinstance(l, (list, tuple)) else 0
      )
      shots_match['distance'] = np.sqrt(
          (120 - shots_match['x']) ** 2 + (40 - shots_match['y']) ** 2
      )
      shots_match['angle_deg'] = np.degrees(
          np.arctan2(
              8 * (120 - shots_match['x']),
              ((120 - shots_match['x']) ** 2 + (40 - shots_match['y']) ** 2 - 16),
          )
      )
      shots_match['xg'] = (
          model.predict_proba(shots_match[['distance', 'angle_deg']])[:, 1]
          if model
          else 0.1
      )

      df_home_xg = pd.DataFrame({'minute': [0], 'cum_xg': [0.0]})
      df_away_xg = pd.DataFrame({'minute': [0], 'cum_xg': [0.0]})

      h_s = shots_match[shots_match['team'] == home_team].sort_values(
          'minute'
      )
      if not h_s.empty:
        h_s['cum_xg'] = h_s['xg'].cumsum()
        df_home_xg = pd.concat(
            [df_home_xg, h_s[['minute', 'cum_xg']]], ignore_index=True
        )

      a_s = shots_match[shots_match['team'] == away_team].sort_values(
          'minute'
      )
      if not a_s.empty:
        a_s['cum_xg'] = a_s['xg'].cumsum()
        df_away_xg = pd.concat(
            [df_away_xg, a_s[['minute', 'cum_xg']]], ignore_index=True
        )

      fig_xg_flow = go.Figure()
      fig_xg_flow.add_trace(
          go.Scatter(
              x=df_home_xg['minute'],
              y=df_home_xg['cum_xg'],
              mode='lines',
              line=dict(color='#38bdf8', width=3, shape='hv'),
              name=home_team,
          )
      )
      fig_xg_flow.add_trace(
          go.Scatter(
              x=df_away_xg['minute'],
              y=df_away_xg['cum_xg'],
              mode='lines',
              line=dict(color='#ef4444', width=3, shape='hv'),
              name=away_team,
          )
      )

      fig_xg_flow.update_layout(
          title='⏱️ Birikimli xG Flow & Maç Momentum Grafiği',
          xaxis_title='Dakika',
          yaxis_title='Toplam xG',
          paper_bgcolor='#1a2234',
          plot_bgcolor='#1a2234',
          font=dict(color='#cbd5e1'),
          height=300,
          margin=dict(l=20, r=20, t=40, b=20),
      )

      st.markdown('<div class="sofa-box">', unsafe_allow_html=True)
      st.plotly_chart(fig_xg_flow, use_container_width=True)
      st.markdown('</div>', unsafe_allow_html=True)

    def render_stat_bar(title, home_val, away_val):
      try:
        h_num = float(str(home_val).replace('%', ''))
        a_num = float(str(away_val).replace('%', ''))
        tot = max(h_num + a_num, 0.01)
        h_pct = (h_num / tot) * 100
        a_pct = (a_num / tot) * 100
      except:
        h_pct, a_pct = 50, 50

      st.markdown(
          f"""<div style="margin-bottom: 12px; background: #1a2234; padding: 10px 16px; border-radius: 10px; border: 1px solid #283548;">
<div style="display: flex; justify-content: space-between; margin-bottom: 5px;">
<span style="font-weight: 700; color: #38bdf8; font-size: 0.95rem;">{home_val}</span>
<span style="font-weight: 600; color: #cbd5e1; font-size: 0.88rem;">{title}</span>
<span style="font-weight: 700; color: #ef4444; font-size: 0.95rem;">{away_val}</span>
</div>
<div class="bar-bg">
<div class="bar-home" style="width: {h_pct}%;"></div>
<div class="bar-away" style="width: {a_pct}%;"></div>
</div>
</div>""",
          unsafe_allow_html=True,
      )

    h_shots = events[(events['team'] == home_team) & (events['type'] == 'Shot')]
    a_shots = events[(events['team'] == away_team) & (events['type'] == 'Shot')]

    h_on_target = (
        len(h_shots[h_shots['shot_outcome'].isin(['Goal', 'Saved', 'Post'])])
        if not h_shots.empty and 'shot_outcome' in h_shots.columns
        else 0
    )
    a_on_target = (
        len(a_shots[a_shots['shot_outcome'].isin(['Goal', 'Saved', 'Post'])])
        if not a_shots.empty and 'shot_outcome' in a_shots.columns
        else 0
    )

    h_off_target = len(h_shots) - h_on_target
    a_off_target = len(a_shots) - a_on_target

    h_box_shots = (
        len(h_shots[h_shots['location'].apply(lambda l: l[0] >= 102)])
        if not h_shots.empty
        else 0
    )
    a_box_shots = (
        len(a_shots[a_shots['location'].apply(lambda l: l[0] >= 102)])
        if not a_shots.empty
        else 0
    )

    h_out_box_shots = len(h_shots) - h_box_shots
    a_out_box_shots = len(a_shots) - a_box_shots

    h_passes = events[(events['team'] == home_team) & (events['type'] == 'Pass')]
    a_passes = events[(events['team'] == away_team) & (events['type'] == 'Pass')]

    h_succ_p = (
        len(h_passes[h_passes['pass_outcome'].isna()])
        if 'pass_outcome' in h_passes.columns
        else len(h_passes)
    )
    a_succ_p = (
        len(a_passes[a_passes['pass_outcome'].isna()])
        if 'pass_outcome' in a_passes.columns
        else len(a_passes)
    )

    h_fouls = len(
        events[
            (events['team'] == home_team) & (events['type'] == 'Foul Committed')
        ]
    )
    a_fouls = len(
        events[
            (events['team'] == away_team) & (events['type'] == 'Foul Committed')
        ]
    )

    h_corners = len(
        events[
            (events['team'] == home_team)
            & (events['type'] == 'Pass')
            & (events.get('pass_type') == 'Corner')
        ]
    )
    a_corners = len(
        events[
            (events['team'] == away_team)
            & (events['type'] == 'Pass')
            & (events.get('pass_type') == 'Corner')
        ]
    )

    h_duels = len(
        events[(events['team'] == home_team) & (events['type'] == 'Duel')]
    )
    a_duels = len(
        events[(events['team'] == away_team) & (events['type'] == 'Duel')]
    )

    h_tackles = len(
        events[
            (events['team'] == home_team)
            & (events['type'].isin(['Duel', 'Interception']))
        ]
    )
    a_tackles = len(
        events[
            (events['team'] == away_team)
            & (events['type'].isin(['Duel', 'Interception']))
        ]
    )

    h_gk = len(
        events[
            (events['team'] == home_team) & (events['type'] == 'Goal Keeper')
        ]
    )
    a_gk = len(
        events[
            (events['team'] == away_team) & (events['type'] == 'Goal Keeper')
        ]
    )

    h_recoveries = len(
        events[
            (events['team'] == home_team) & (events['type'] == 'Ball Recovery')
        ]
    )
    a_recoveries = len(
        events[
            (events['team'] == away_team) & (events['type'] == 'Ball Recovery')
        ]
    )

    h_clearances = len(
        events[
            (events['team'] == home_team)
            & (events['type'].isin(['Clearance', 'Block']))
        ]
    )
    a_clearances = len(
        events[
            (events['team'] == away_team)
            & (events['type'].isin(['Clearance', 'Block']))
        ]
    )

    st.markdown(
        '<div class="sofa-box"><div class="sofa-box-title">📊 Maça Genel'
        ' Bakış</div>',
        unsafe_allow_html=True,
    )
    render_stat_bar('Topla Oynama', f'%{home_possession}', f'%{away_possession}')
    render_stat_bar('Gol Beklentisi (xG)', f'{home_xg:.2f}', f'{away_xg:.2f}')
    render_stat_bar(
        'xG Verimliliği (Gol/xG %)', f'%{home_xg_eff_match}', f'%{away_xg_eff_match}'
    )
    render_stat_bar('Toplam Şut', home_shots_cnt, away_shots_cnt)
    render_stat_bar('Kaleci Kurtarışı', h_gk, a_gk)
    render_stat_bar('Korner', h_corners, a_corners)
    render_stat_bar('Faul', h_fouls, a_fouls)
    render_stat_bar('Pas', home_passes_cnt, away_passes_cnt)
    render_stat_bar('Top Çalma & Müdahale', h_tackles, a_tackles)
    render_stat_bar('PPDA (Baskı Yoğunluğu)', home_ppda, away_ppda)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="sofa-box"><div class="sofa-box-title">⚽ Şutlar</div>',
        unsafe_allow_html=True,
    )
    render_stat_bar('Toplam Şut', home_shots_cnt, away_shots_cnt)
    render_stat_bar('İsabetli Şut', h_on_target, a_on_target)
    render_stat_bar('İsabetsiz Şut', h_off_target, a_off_target)
    render_stat_bar('Ceza Sahası İçi Şut', h_box_shots, a_box_shots)
    render_stat_bar('Ceza Sahası Dışı Şut', h_out_box_shots, a_out_box_shots)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="sofa-box"><div class="sofa-box-title">🎯 Pas & Oyun'
        ' Kurulumu</div>',
        unsafe_allow_html=True,
    )
    render_stat_bar('Toplam Pas', home_passes_cnt, away_passes_cnt)
    render_stat_bar('İsabetli Pas', h_succ_p, a_succ_p)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="sofa-box"><div class="sofa-box-title">🛡️ İkili Mücadele &'
        ' Savunma</div>',
        unsafe_allow_html=True,
    )
    render_stat_bar('İkili Mücadele Aksiyonu', h_duels, a_duels)
    render_stat_bar('Top Çalma & Müdahele', h_tackles, a_tackles)
    render_stat_bar('Geri Kazanma (Recovery)', h_recoveries, a_recoveries)
    render_stat_bar('Tehlike Engelleme & Blok', h_clearances, a_clearances)
    render_stat_bar('PPDA (Baskı Yoğunluğu — Düşük = Daha Agresif)', home_ppda, away_ppda)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="sofa-box"><div class="sofa-box-title">🧤 Kaleci'
        ' Performansı</div>',
        unsafe_allow_html=True,
    )
    render_stat_bar('Kaleci Aksiyonları', h_gk, a_gk)
    st.markdown('</div>', unsafe_allow_html=True)

  # 3. SEKME: MAÇ HİKAYESİ + TIMELINE
  with tab_events:
    render_match_story(events, home_team, away_team, home_goals_match, away_goals_match, home_xg, away_xg, home_shots_cnt, away_shots_cnt)
    render_match_timeline(events, home_team, away_team)

  # 4. SEKME: DİZİLİŞ
  with tab_lineups:
    st.subheader('📋 Takımların Saha İçi Diziliş ve Kadroları')

    lineup_fig = go.Figure()
    for shape in get_pitch_shapes():
      lineup_fig.add_shape(shape)

    starter_events = events[events['type'] == 'Starting XI']

    for _, s_row in starter_events.iterrows():
      t_name = s_row['team']
      is_home = t_name == home_team
      tactics = s_row.get('tactics', {})
      lineup_list = tactics.get('lineup', [])

      for p_item in lineup_list:
        p_name = p_item.get('player', {}).get('name', '')
        jersey = p_item.get('jersey_number', '')
        pos_name = p_item.get('position', {}).get('name', '')

        pos_map = {
            'Goalkeeper': (5, 40),
            'Right Back': (25, 12),
            'Right Center Back': (20, 28),
            'Center Back': (18, 40),
            'Left Center Back': (20, 52),
            'Left Back': (25, 68),
            'Right Wing Back': (35, 12),
            'Left Wing Back': (35, 68),
            'Right Defensive Midfield': (40, 28),
            'Center Defensive Midfield': (38, 40),
            'Left Defensive Midfield': (40, 52),
            'Right Midfield': (50, 15),
            'Right Center Midfield': (48, 30),
            'Center Midfield': (48, 40),
            'Left Center Midfield': (48, 50),
            'Left Midfield': (50, 65),
            'Right Attacking Midfield': (54, 25),
            'Center Attacking Midfield': (54, 40),
            'Left Attacking Midfield': (54, 55),
            'Right Wing': (55, 12),
            'Left Wing': (55, 68),
            'Second Striker': (55, 40),
            'Center Forward': (57, 40),
            'Right Center Forward': (57, 30),
            'Left Center Forward': (57, 50),
        }

        base_x, base_y = pos_map.get(pos_name, (30, 40))

        if is_home:
          final_x, final_y = base_x, base_y
          node_color = '#0284c7'
        else:
          final_x, final_y = 120 - base_x, 80 - base_y
          node_color = '#ef4444'

        short_name = p_name.split()[-1] if p_name else ''
        display_label = f'<b>#{jersey} {short_name}</b>'

        lineup_fig.add_trace(
            go.Scatter(
                x=[final_x],
                y=[final_y],
                mode='markers+text',
                marker=dict(
                    size=20,
                    color=node_color,
                    line=dict(color='white', width=1.5),
                ),
                text=[display_label],
                textposition='bottom center',
                textfont=dict(color='#f8fafc', size=10),
                hoverinfo='text',
                hovertext=(
                    f'<b>{p_name}</b> (#{jersey})<br><b>Takım:</b>'
                    f' {t_name}<br><b>Mevki:</b> {pos_name}'
                ),
                showlegend=False,
            )
        )

    lineup_fig.update_xaxes(
        range=[-3, 123], showgrid=False, zeroline=False, visible=False
    )
    lineup_fig.update_yaxes(
        range=[-3, 83],
        showgrid=False,
        zeroline=False,
        visible=False,
        scaleanchor='x',
        scaleratio=1,
        autorange='reversed',
    )
    lineup_fig.update_layout(
        width=1000,
        height=520,
        paper_bgcolor='#121826',
        plot_bgcolor='#121826',
        margin=dict(l=10, r=10, t=10, b=10),
    )

    st.plotly_chart(lineup_fig, use_container_width=True)

  # 5. SEKME: OYUNCU HUB KARNESİ & PDF RAPORU
  with tab_players:
    st.subheader('🌟 Transfermarkt Oyuncu Hub & Detay Karnesi')

    lineups = sb.lineups(match_id=match_row['match_id'])
    all_match_players = []

    for t_n in [home_team, away_team]:
      t_lineup = lineups.get(t_n, pd.DataFrame())
      if not t_lineup.empty and 'player_name' in t_lineup.columns:
        for _, p_r in t_lineup.iterrows():
          all_match_players.append(p_r.get('player_name'))

    event_players = events['player'].dropna().unique().tolist()
    combined_players = sorted(list(set(all_match_players + event_players)))

    col_p_select, col_pdf_btn = st.columns([2, 1])
    with col_p_select:
      selected_p_detail = st.selectbox(
          'İncelenecek Oyuncuyu Seçin:', combined_players
      )

    if selected_p_detail:
      p_events = events[events['player'] == selected_p_detail].copy()
      p_team = p_events['team'].iloc[0] if not p_events.empty else 'Bilinmiyor'
      p_img = get_player_image(selected_p_detail)
      flag_url = get_flag(p_team)

      team_lineup = lineups.get(p_team, pd.DataFrame())
      p_info = {}
      if not team_lineup.empty and 'player_name' in team_lineup.columns:
        match_p = team_lineup[team_lineup['player_name'] == selected_p_detail]
        if not match_p.empty:
          p_info = match_p.iloc[0].to_dict()

      jersey_num = p_info.get('jersey_number', '-')

      p_dob = p_info.get('birth_date', None)
      if not p_dob:
        for _, ev_row in events[events['type'] == 'Starting XI'].iterrows():
          tact = ev_row.get('tactics', {})
          if isinstance(tact, dict) and 'lineup' in tact:
            for item in tact['lineup']:
              if (
                  item.get('player', {}).get('name') == selected_p_detail
                  and 'birth_date' in item
              ):
                p_dob = item.get('birth_date')
                break

      match_dt_str = match_row.get('match_date', '2022-12-01')
      p_age_display = 'Bilinmiyor'
      p_dob_str = ''

      if p_dob and isinstance(p_dob, str):
        try:
          b_date = datetime.strptime(p_dob, '%Y-%m-%d')
          m_date = datetime.strptime(match_dt_str, '%Y-%m-%d')
          calc_age = (
              m_date.year
              - b_date.year
              - ((m_date.month, m_date.day) < (b_date.month, b_date.day))
          )
          p_age_display = f'{calc_age} Yaş'
          p_dob_str = b_date.strftime('%d %b %Y')
        except:
          pass

      positions = p_info.get('positions', [])
      primary_pos = positions[0].get('position', None) if positions else None

      if not primary_pos:
        if not p_events.empty and 'location' in p_events.columns:
          locs = p_events.dropna(subset=['location'])['location'].tolist()
          if locs:
            avg_x = np.mean([
                l[0] for l in locs if isinstance(l, (list, tuple))
            ])
            if avg_x < 20:
              primary_pos = 'Kaleci / Stoper'
            elif avg_x < 45:
              primary_pos = 'Defans'
            elif avg_x < 75:
              primary_pos = 'Orta Saha'
            else:
              primary_pos = 'Forvet / Hücum'
          else:
            primary_pos = 'Alan Oyuncusu'
        else:
          primary_pos = 'Alan Oyuncusu'

      pos_cat = get_position_category(primary_pos)
      role_info = POSITION_ROLES.get(pos_cat, POSITION_ROLES['CM'])
      is_goalkeeper = pos_cat == 'GK'

      fav_foot = 'Sol' if 'left' in primary_pos.lower() else 'Sağ'
      if not p_events.empty and 'body_part' in p_events.columns:
        feet_counts = p_events['body_part'].value_counts()
        if 'Right Foot' in feet_counts and 'Left Foot' in feet_counts:
          fav_foot = (
              'Sağ'
              if feet_counts['Right Foot'] >= feet_counts['Left Foot']
              else 'Sol'
          )
        elif 'Left Foot' in feet_counts:
          fav_foot = 'Sol'

      tm_market_value = calculate_transfermarkt_value(
          p_events, p_age_display, primary_pos, match_row['stage_tr'], p_img
      )
      
      match_rating = calculate_match_rating(p_events, primary_pos)

      report_text = f"""
=================================================================
FUTBOL ANALİZ STÜDYOSU — SCOUTING PERFORMANCE REPORT
=================================================================
Tarih: {datetime.now().strftime('%Y-%m-%d %H:%M')}
Oyuncu Adı: {selected_p_detail}
Takım: {p_team}
Mevki: {primary_pos}
Maç Puanı (Rating): {match_rating} / 10
Yaş / Doğum Tarihi: {p_age_display} ({p_dob_str})
Forma Numarası: #{jersey_num}
Tercih Edilen Ayak: {fav_foot}
Tahmini Piyasa Değeri: €{tm_market_value}M

Taktiksel Rol: {role_info['title']}
Rol Açıklaması: {role_info['desc']}
=================================================================
"""
      # --- GÜVENLİ SCOUTING RAPORU İNDİRME ---
      safe_base = make_safe_filename(selected_p_detail)
      txt_bytes = report_text.encode('utf-8-sig')

      html_report = build_scouting_html_report(
          selected_p_detail=selected_p_detail,
          p_team=p_team,
          primary_pos=primary_pos,
          match_rating=match_rating,
          p_age_display=p_age_display,
          p_dob_str=p_dob_str,
          jersey_num=jersey_num,
          fav_foot=fav_foot,
          tm_market_value=tm_market_value,
          role_info=role_info,
      )
      html_bytes = html_report.encode('utf-8')

      with col_pdf_btn:
        st.markdown(
            '<div style="margin-top:25px;">',
            unsafe_allow_html=True,
        )
        st.download_button(
            label='📄 TXT Raporu İndir',
            data=txt_bytes,
            file_name=f"{safe_base}.txt",
            mime='text/plain; charset=utf-8',
            key=f"scout_txt_{safe_base}",
            use_container_width=True,
        )
        st.download_button(
            label='🌐 HTML Raporu İndir',
            data=html_bytes,
            file_name=f"{safe_base}.html",
            mime='text/html; charset=utf-8',
            key=f"scout_html_{safe_base}",
            use_container_width=True,
        )
        st.caption('TXT hızlı veri raporudur; HTML raporu tarayıcıda daha düzenli görünür.')
        st.markdown('</div>', unsafe_allow_html=True)

      st.markdown(
          f"""<div style="background: #1a2234; border: 1px solid #283548; border-radius: 14px; padding: 22px; margin-bottom: 18px;">
<div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 18px;">
<div style="display: flex; align-items: center; gap: 20px;">
<img src="{p_img}" style="width: 80px; height: 80px; border-radius: 50%; object-fit: cover; border: 2px solid #38bdf8;">
<div>
<div style="font-size: 1.4rem; font-weight: 700; color: #f8fafc; margin-bottom: 6px;">{selected_p_detail}</div>
<div style="display: flex; align-items: center; gap: 8px; margin-bottom: 10px;">
<img src="{flag_url}" width="20" style="border-radius: 2px;">
<span style="font-weight: 600; color: #e2e8f0; font-size: 0.95rem;">{p_team}</span>
</div>
<div>
<span class="sofa-meta-badge">🎂 {p_dob_str} ({p_age_display})</span>
<span class="sofa-meta-badge">🛡️ {primary_pos}</span>
<span class="sofa-meta-badge">🦶 {fav_foot} Ayak</span>
<span class="sofa-meta-badge">👕 #{jersey_num}</span>
</div>
</div>
</div>
<div style="text-align: center; background: #222e44; padding: 12px 24px; border-radius: 12px; border: 1px solid #33435d;">
<div style="font-size: 0.8rem; color: #94a3b8; font-weight: 600;">MAÇ PUANI</div>
<div style="font-size: 2rem; font-weight: 800; color: {'#22c55e' if match_rating >= 7.5 else '#38bdf8' if match_rating >= 6.5 else '#facc15'};">{match_rating}</div>
</div>
</div>
</div>""",
          unsafe_allow_html=True,
      )

      pillars_html = ''.join(
          [f'<li>{pillar}</li>' for pillar in role_info['pillars']]
      )
      st.markdown(
          f"""<div class="role-box">
<div style="font-weight: 700; color: #38bdf8; font-size: 1rem;">{role_info['title']}</div>
<div style="color: #cbd5e1; font-size: 0.9rem; margin-top: 6px; margin-bottom: 10px;">{role_info['desc']}</div>
<div style="font-size: 0.82rem; color: #94a3b8; font-weight: 600;">Modern Taktiksel Metrik Beklentileri:</div>
<ul style="font-size: 0.88rem; color: #f1f5f9; margin-top: 6px; padding-left: 20px;">
{pillars_html}
</ul>
</div>""",
          unsafe_allow_html=True,
      )

      col_radar_l, col_radar_r = st.columns([1, 2])

      with col_radar_l:
        st.markdown(
            f"""<div class="sofa-box">
<div class="sofa-box-title">Transfermarkt Piyasa Değeri (Model)</div>
<div class="val-price">€{tm_market_value}M</div>
<div style="color: #22c55e; font-size: 0.82rem; font-weight: 600; margin-top: 6px;">
▲ Logaritmik Yaş, Performans & Vitrin Modeli
</div>
</div>""",
            unsafe_allow_html=True,
        )

        p_shots_cnt = len(p_events[p_events['type'] == 'Shot'])
        p_pass_cnt = len(p_events[p_events['type'] == 'Pass'])
        p_def_cnt = len(
            p_events[
                p_events['type'].isin(['Duel', 'Interception', 'Clearance'])
            ]
        )

        att_score = min(int(p_shots_cnt * 25 + 35), 95)
        cre_score = min(int(p_pass_cnt * 1.5 + 40), 95)
        tec_score = min(int(p_pass_cnt * 1.2 + 30), 95)
        def_score = min(int(p_def_cnt * 15 + 30), 95)
        phy_score = min(int(len(p_events) * 0.8 + 40), 95)

        radar_categories = ['ATT', 'TEC', 'DEF', 'PHY', 'CRE']
        radar_values = [att_score, tec_score, def_score, phy_score, cre_score]

        fig_radar = go.Figure()
        fig_radar.add_trace(
            go.Scatterpolar(
                r=radar_values + [radar_values[0]],
                theta=radar_categories + [radar_categories[0]],
                fill='toself',
                fillcolor='rgba(34, 197, 94, 0.25)',
                line=dict(color='#22c55e', width=2),
                name='Yetenek Profili',
            )
        )
        fig_radar.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True, range=[0, 100], showticklabels=False
                ),
                bgcolor='#1a2234',
            ),
            paper_bgcolor='#1a2234',
            plot_bgcolor='#1a2234',
            font=dict(color='#94a3b8', size=11),
            margin=dict(l=20, r=20, t=20, b=20),
            height=240,
        )

        st.markdown(
            '<div class="sofa-box"><div class="sofa-box-title">Özelliklere'
            ' Bakış</div>',
            unsafe_allow_html=True,
        )
        st.plotly_chart(fig_radar, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

      with col_radar_r:
        if is_goalkeeper:
          gk_events = events[events['type'] == 'Goal Keeper']
          p_gk_events = gk_events[gk_events['player'] == selected_p_detail]

          saves = (
              len(p_gk_events[p_gk_events['goalkeeper_type'] == 'Shot Saved'])
              if 'goalkeeper_type' in p_gk_events.columns
              else 0
          )
          punches = (
              len(p_gk_events[p_gk_events['goalkeeper_type'] == 'Punch'])
              if 'goalkeeper_type' in p_gk_events.columns
              else 0
          )

          p_passes = p_events[p_events['type'] == 'Pass'].copy()
          tot_passes = len(p_passes)
          succ_passes = (
              len(p_passes[p_passes['pass_outcome'].isna()])
              if 'pass_outcome' in p_passes.columns
              else tot_passes
          )
          pass_acc = (
              int((succ_passes / tot_passes) * 100) if tot_passes > 0 else 0
          )

          long_passes, succ_long_passes = 0, 0
          if not p_passes.empty and 'pass_length' in p_passes.columns:
            lp_df = p_passes[p_passes['pass_length'] > 30]
            long_passes = len(lp_df)
            succ_long_passes = (
                len(lp_df[lp_df['pass_outcome'].isna()])
                if 'pass_outcome' in lp_df.columns
                else long_passes
            )

          st.subheader('🧤 Kaleci Performans Karnesi')
          k1, k2, k3, k4 = st.columns(4)
          with k1:
            st.metric('Kurtarış Sayısı', f'{saves}')
          with k2:
            st.metric('Yumruklama / Aksiyon', f'{punches}')
          with k3:
            st.metric(
                'Pas İsabeti', f'%{pass_acc} ({succ_passes}/{tot_passes})'
            )
          with k4:
            st.metric(
                'Uzun Top İsabeti (>30m)', f'{succ_long_passes}/{long_passes}'
            )

        else:
          p_shots = p_events[p_events['type'] == 'Shot'].copy()
          tot_shots = len(p_shots)

          if not p_shots.empty:
            p_shots['x'] = p_shots['location'].apply(lambda l: l[0])
            p_shots['y'] = p_shots['location'].apply(lambda l: l[1])
            p_shots['distance'] = np.sqrt(
                (120 - p_shots['x']) ** 2 + (40 - p_shots['y']) ** 2
            )
            p_shots['angle_deg'] = np.degrees(
                np.arctan2(
                    8 * (120 - p_shots['x']),
                    ((120 - p_shots['x']) ** 2 + (40 - p_shots['y']) ** 2 - 16),
                )
            )

            if model:
              p_shots['xg'] = model.predict_proba(
                  p_shots[['distance', 'angle_deg']]
              )[:, 1]
            else:
              p_shots['xg'] = 0.1

            tot_xg = p_shots['xg'].sum()
            goals = len(p_shots[p_shots['shot_outcome'] == 'Goal'])
            shots_on_target = len(
                p_shots[
                    p_shots['shot_outcome'].isin(['Goal', 'Saved', 'Post'])
                ]
            )
            xg_per_shot = (tot_xg / tot_shots) if tot_shots > 0 else 0.0
            box_shots = len(p_shots[p_shots['x'] >= 102])
          else:
            tot_xg, goals, shots_on_target, xg_per_shot, box_shots = (
                0.0,
                0,
                0,
                0.0,
                0,
            )

          p_passes = p_events[p_events['type'] == 'Pass'].copy()
          tot_passes = len(p_passes)
          succ_passes = (
              len(p_passes[p_passes['pass_outcome'].isna()])
              if 'pass_outcome' in p_passes.columns
              else tot_passes
          )
          pass_acc = (
              int((succ_passes / tot_passes) * 100) if tot_passes > 0 else 0
          )

          assists = (
              len(p_passes[p_passes['pass_goal_assist'] == True])
              if 'pass_goal_assist' in p_passes.columns
              else 0
          )
          key_passes = (
              len(p_passes[p_passes['pass_shot_assist'] == True])
              if 'pass_shot_assist' in p_passes.columns
              else 0
          )

          prog_passes, into_box_passes, final_third_passes = 0, 0, 0
          tot_pass_dist = 0.0

          if not p_passes.empty and 'pass_end_location' in p_passes.columns:
            for _, pr in p_passes.iterrows():
              is_succ = (
                  pd.isna(pr['pass_outcome']) if 'pass_outcome' in pr else True
              )
              if is_succ:
                st_loc = pr.get('location', [0, 0])
                end_loc = pr.get('pass_end_location', [0, 0])
                if (
                    isinstance(st_loc, (list, tuple))
                    and isinstance(end_loc, (list, tuple))
                    and len(st_loc) >= 2
                    and len(end_loc) >= 2
                ):
                  tot_pass_dist += np.sqrt(
                      (end_loc[0] - st_loc[0]) ** 2
                      + (end_loc[1] - st_loc[1]) ** 2
                  )
                  if end_loc[0] - st_loc[0] >= 10:
                    prog_passes += 1
                  if st_loc[0] < 80 and end_loc[0] >= 80:
                    final_third_passes += 1
                  if end_loc[0] >= 102 and 18 <= end_loc[1] <= 62:
                    into_box_passes += 1

          tot_xa = key_passes * 0.12

          p_xg_eff = round((goals / tot_xg) * 100, 1) if tot_xg > 0 else 0.0
          p_xa_eff = round((assists / tot_xa) * 100, 1) if tot_xa > 0 else 0.0

          dribbles = p_events[p_events['type'] == 'Dribble']
          tot_dribbles = len(dribbles)
          succ_dribbles = (
              len(dribbles[dribbles['dribble_outcome'] == 'Complete'])
              if not dribbles.empty and 'dribble_outcome' in dribbles.columns
              else 0
          )

          duels = p_events[p_events['type'] == 'Duel']
          tot_duels = len(duels)
          won_duels = (
              len(duels[duels['duel_outcome'].isin(['Won', 'Success'])])
              if not duels.empty and 'duel_outcome' in duels.columns
              else 0
          )
          duel_acc = int((won_duels / tot_duels) * 100) if tot_duels > 0 else 0

          dispossessed = len(p_events[p_events['type'] == 'Dispossessed'])
          miscontrols = len(p_events[p_events['type'] == 'Miscontrol'])
          tot_turnovers = dispossessed + miscontrols

          pressures = len(p_events[p_events['type'] == 'Pressure'])
          interceptions = len(p_events[p_events['type'] == 'Interception'])
          recoveries = len(p_events[p_events['type'] == 'Ball Recovery'])
          clearances = len(p_events[p_events['type'] == 'Clearance'])
          blocks = len(p_events[p_events['type'] == 'Block'])

          fouls_committed = len(p_events[p_events['type'] == 'Foul Committed'])
          fouls_won = len(p_events[p_events['type'] == 'Foul Won'])

          st.subheader('⚽ 1. Hücum & Şut Tehdidi')
          f1, f2, f3, f4, f5 = st.columns(5)
          with f1:
            st.metric('Gol / Asist', f'{goals} / {assists}')
          with f2:
            st.metric('Toplam xG', f'{tot_xg:.2f}')
          with f3:
            st.metric(
                'İsabetli / Toplam Şut', f'{shots_on_target} / {tot_shots}'
            )
          with f4:
            st.metric('xG / Şut Kalitesi', f'{xg_per_shot:.2f}')
          with f5:
            st.metric('Ceza Sahası İçi Şut', f'{box_shots}')

          st.markdown('---')

          st.subheader('🎯 2. Pas & Oyun Kuruculuk')
          p1, p2, p3, p4, p5, p6 = st.columns(6)
          with p1:
            st.metric(
                'Pas İsabeti', f'%{pass_acc} ({succ_passes}/{tot_passes})'
            )
          with p2:
            st.metric('Beklenen Asist (xA)', f'{tot_xa:.2f}')
          with p3:
            st.metric('Kilit Pas (Şut Pası)', f'{key_passes}')
          with p4:
            st.metric('İlerletici Pas', f'{prog_passes}')
          with p5:
            st.metric('3. Bölgeye Pas', f'{final_third_passes}')
          with p6:
            st.metric('Topl. Pas Mesafesi', f'{tot_pass_dist:.0f} m')

          st.markdown('---')

          st.subheader('📈 3. Verimlilik (xG / xA Efficiency)')
          v1, v2, v3, v4 = st.columns(4)
          with v1:
            st.metric(
                'xG Verimliliği',
                f'%{p_xg_eff}',
                'Beklenenin Üstü' if p_xg_eff > 100 else (
                    'Beklenenin Altı' if tot_xg > 0 else 'Veri Yok'
                ),
            )
          with v2:
            st.metric(
                'xA Verimliliği',
                f'%{p_xa_eff}',
                'Beklenenin Üstü' if p_xa_eff > 100 else (
                    'Beklenenin Altı' if tot_xa > 0 else 'Veri Yok'
                ),
            )
          with v3:
            st.metric('Gol - xG Farkı', f'{(goals - tot_xg):+.2f}')
          with v4:
            st.metric('Asist - xA Farkı', f'{(assists - tot_xa):+.2f}')

          st.markdown('---')

          st.subheader('🏃 4. Top Sürme & Birebir Mücadele')
          a1, a2, a3, a4, a5 = st.columns(5)
          with a1:
            st.metric(
                'Dribbling (Başarılı/Toplam)', f'{succ_dribbles}/{tot_dribbles}'
            )
          with a2:
            st.metric(
                'İkili Mücadele Başarısı',
                f'%{duel_acc} ({won_duels}/{tot_duels})',
            )
          with a3:
            st.metric('Top Kaybı', f'{tot_turnovers}')
          with a4:
            st.metric('Kazanılan Faul', f'{fouls_won}')
          with a5:
            st.metric('Yapılan Faul', f'{fouls_committed}')

          st.markdown('---')

          st.subheader('🛡️ 5. Pres & Savunma Katkısı')
          d1, d2, d3, d4 = st.columns(4)
          with d1:
            st.metric('Baskı / Pres Sayısı', f'{pressures}')
          with d2:
            st.metric('Pas Kesme (Interception)', f'{interceptions}')
          with d3:
            st.metric('Sahipsiz Top Kazanımı', f'{recoveries}')
          with d4:
            st.metric('Uzaklaştırma & Blok', f'{clearances + blocks}')

# ==============================================================================


  # 6. SEKME: PAS AĞI
  with tab_network:
    st.subheader('🔗 Pas Ağı & Oyun Kurulum Haritası')
    st.markdown('<div class="analysis-note">Pas alıcısı bilgisi mevcutsa oyuncular arasındaki en sık bağlantılar gösterilir.</div>',unsafe_allow_html=True)
    network_team=st.radio('Pas ağı için takım:',[home_team,away_team],horizontal=True,key='pass_network_team')
    net_events=events[events['team']==network_team].copy()
    passes_net=net_events[net_events['type']=='Pass'].copy()
    if 'pass_recipient' in passes_net.columns:
        passes_net=passes_net.dropna(subset=['player','pass_recipient','location'])
    if passes_net.empty or 'pass_recipient' not in passes_net.columns:
        st.info('Bu maç için oyuncu → pas alıcısı verisi bulunamadı.')
    else:
        edges=passes_net.groupby(['player','pass_recipient']).size().reset_index(name='count').sort_values('count',ascending=False).head(28)
        nodes={}
        for _,r in passes_net.iterrows():
            loc=r['location']
            if isinstance(loc,(list,tuple)) and len(loc)>=2: nodes.setdefault(r['player'],[]).append((loc[0],loc[1]))
        node_rows=[{'player':p,'x':np.mean([x for x,_ in locs]),'y':np.mean([y for _,y in locs]),'activity':len(locs)} for p,locs in nodes.items()]
        node_df=pd.DataFrame(node_rows)
        lookup={r['player']:(r['x'],r['y']) for _,r in node_df.iterrows()}
        fig_net=go.Figure()
        for _,e in edges.iterrows():
            if e['player'] not in lookup or e['pass_recipient'] not in lookup: continue
            x0,y0=lookup[e['player']]; x1,y1=lookup[e['pass_recipient']]
            fig_net.add_trace(go.Scatter(x=[x0,x1],y=[y0,y1],mode='lines',line=dict(color='rgba(96,165,250,.38)',width=max(1,min(7,1+float(e['count'])/3))),hoverinfo='text',hovertext=f"{e['player']} → {e['pass_recipient']}<br>Pas: {int(e['count'])}",showlegend=False))
        if not node_df.empty:
            fig_net.add_trace(go.Scatter(x=node_df['x'],y=node_df['y'],mode='markers+text',marker=dict(size=np.clip(node_df['activity']*1.2+10,12,34),color='#3b82f6',line=dict(color='white',width=1.3)),text=node_df['player'].apply(lambda x:x.split()[-1]),textposition='top center',textfont=dict(color='#f8fafc',size=10),hovertext=node_df.apply(lambda r:f"<b>{r['player']}</b><br>Aksiyon: {int(r['activity'])}",axis=1),hoverinfo='text',showlegend=False))
        fig_net.update_xaxes(range=[0,120],visible=False)
        fig_net.update_yaxes(range=[0,80],visible=False,autorange='reversed',scaleanchor='x',scaleratio=1)
        fig_net.update_layout(height=560,paper_bgcolor='#101b2d',plot_bgcolor='#101b2d',margin=dict(l=10,r=10,t=20,b=10))
        st.plotly_chart(fig_net,use_container_width=True)

# MOD 2: TURNUVA GENELİ İSTATİSTİKLER & BENZER OYUNCU MOTORU
# ==============================================================================
elif app_mode == '👤 Oyuncular':
  st.markdown(f'<div class="breadcrumb">Futbol Analiz Stüdyosu › <b>{tour["title"]}</b> › <b>Oyuncular</b></div>', unsafe_allow_html=True)
  st.title('🏆 Turnuva Oyuncu Performans Hub & Kıyaslama')

  with st.spinner(
      'Seçilen turnuvadaki tüm oyuncuların verileri hesaplanıyor, lütfen bekleyin...'
  ):
    df_tourney = load_tournament_player_stats(selected_comp)

  if not df_tourney.empty:
    t_tab1, t_tab2, t_tab3, t_tab4, t_tab5 = st.tabs([
        '📊 Liderlik & Scouting',
        '⚔️ Oyuncu Karşılaştırma',
        '🔍 Benzer Oyuncu',
        '🧠 Scout & Form',
        '⭐ Scout Board',
    ])

    with t_tab1:
      st.subheader('📋 Oyuncu Liderlik Tablosu & Scout Filtresi')
      f1,f2,f3,f4=st.columns(4)
      with f1: search_p=st.text_input('🔍 Oyuncu / Takım Ara:','')
      with f2: pos_options=['Tümü']+sorted(df_tourney['Mevki_Kat'].dropna().unique().tolist()); pos_filter=st.selectbox('Mevki:',pos_options)
      with f3: team_options=['Tümü']+sorted(df_tourney['Takım'].dropna().unique().tolist()); team_filter=st.selectbox('Takım:',team_options)
      with f4: min_rating=st.slider('Minimum Rating',1.0,10.0,6.0,.1)

      g1,g2,g3=st.columns(3)
      with g1: min_xg=st.number_input('Minimum xG',0.0,20.0,0.0,0.1)
      with g2: min_key=st.number_input('Minimum Kilit Pas',0,100,0,1)
      with g3: min_pass=st.number_input('Minimum Pas İsabeti %',0,100,0,1)

      sort_option=st.selectbox(
          'Sıralama',
          ['Turnuva Puanı','Gol','Beklenen Gol (xG)','Asist','Kilit Pas','Pres / Baskı']
      )
      df_show=df_tourney.copy()
      if search_p:
          q=search_p.lower(); df_show=df_show[df_show['Oyuncu'].str.lower().str.contains(q)|df_show['Takım'].str.lower().str.contains(q)]
      if pos_filter!='Tümü': df_show=df_show[df_show['Mevki_Kat']==pos_filter]
      if team_filter!='Tümü': df_show=df_show[df_show['Takım']==team_filter]
      df_show=df_show[
          (df_show['Turnuva Puanı']>=min_rating)
          & (df_show['Beklenen Gol (xG)']>=min_xg)
          & (df_show['Kilit Pas']>=min_key)
          & (df_show['Pas İsabet Yüzdesi (%)']>=min_pass)
      ].sort_values(sort_option,ascending=False)
      k1,k2,k3=st.columns(3)
      with k1: st.metric('Filtrelenen Oyuncu',len(df_show))
      with k2: st.metric('Ortalama Rating',f"{df_show['Turnuva Puanı'].mean():.2f}" if not df_show.empty else '—')
      with k3: st.metric('En Yüksek Puan',f"{df_show['Turnuva Puanı'].max():.1f}" if not df_show.empty else '—')
      st.dataframe(df_show,use_container_width=True,height=470)

    with t_tab2:
      st.subheader('⚔️ Sofascore Tarzı İki Oyuncu Visual Radar Karşılaştırması')

      team_list = sorted(df_tourney['Takım'].dropna().unique().tolist())
      col_sel1, col_sel2 = st.columns(2)

      with col_sel1:
        st.markdown('### 🟢 1. Oyuncu Seçimi')
        default_team1 = 'Argentina' if 'Argentina' in team_list else team_list[0]
        team1 = st.selectbox(
            '1. Takımı Seçin:', team_list, index=team_list.index(default_team1)
        )

        df_p1 = df_tourney[df_tourney['Takım'] == team1].copy()
        p1_options = df_p1['Oyuncu'].tolist()

        p1_name = st.selectbox(
            '1. Oyuncuyu Seçin:',
            p1_options,
            format_func=lambda x: (
                f"{x} ({df_p1[df_p1['Oyuncu'] == x]['Mevki'].values[0]})"
            ),
        )

      with col_sel2:
        st.markdown('### 🟣 2. Oyuncu Seçimi')
        default_team2 = (
            'France'
            if 'France' in team_list
            else (team_list[1] if len(team_list) > 1 else team_list[0])
        )
        team2 = st.selectbox(
            '2. Takımı Seçin:', team_list, index=team_list.index(default_team2)
        )

        df_p2 = df_tourney[df_tourney['Takım'] == team2].copy()
        p2_options = df_p2['Oyuncu'].tolist()

        p2_name = st.selectbox(
            '2. Oyuncuyu Seçin:',
            p2_options,
            format_func=lambda x: (
                f"{x} ({df_p2[df_p2['Oyuncu'] == x]['Mevki'].values[0]})"
            ),
        )

      if p1_name and p2_name:
        p1 = df_tourney[df_tourney['Oyuncu'] == p1_name].iloc[0]
        p2 = df_tourney[df_tourney['Oyuncu'] == p2_name].iloc[0]

        img1, img2 = get_player_image(p1_name), get_player_image(p2_name)

        pos_cat1 = get_position_category(p1['Mevki'])
        pos_cat2 = get_position_category(p2['Mevki'])
        r1 = POSITION_ROLES.get(pos_cat1, POSITION_ROLES['CM'])
        r2 = POSITION_ROLES.get(pos_cat2, POSITION_ROLES['CM'])

        card_col1, card_col2 = st.columns(2)
        with card_col1:
          st.markdown(
              f"""<div class="player-card-premium" style="text-align:center;border-color:#22c55e;">
<img src="{img1}" style="width: 80px; height: 80px; border-radius: 50%; object-fit: cover; border: 2px solid #22c55e;">
<h3 style="margin-top: 8px;">{p1_name}</h3>
<p style="color: #94a3b8; font-weight: 600;">{p1['Takım']} — {p1['Mevki']}</p>
<div style="font-size: 0.85rem; color: #22c55e; background: #121826; padding: 6px; border-radius: 6px; margin-top: 6px;">
<b>Turnuva Puanı:</b> {p1['Turnuva Puanı']} / 10
</div>
</div>""",
              unsafe_allow_html=True,
          )

        with card_col2:
          st.markdown(
              f"""<div class="player-card-premium" style="text-align:center;border-color:#8b5cf6;">
<img src="{img2}" style="width: 80px; height: 80px; border-radius: 50%; object-fit: cover; border: 2px solid #8b5cf6;">
<h3 style="margin-top: 8px;">{p2_name}</h3>
<p style="color: #94a3b8; font-weight: 600;">{p2['Takım']} — {p2['Mevki']}</p>
<div style="font-size: 0.85rem; color: #8b5cf6; background: #121826; padding: 6px; border-radius: 6px; margin-top: 6px;">
<b>Turnuva Puanı:</b> {p2['Turnuva Puanı']} / 10
</div>
</div>""",
              unsafe_allow_html=True,
          )

        v1_att = min(int(p1['Gol'] * 20 + p1['Toplam Şut'] * 5 + 30), 99)
        v1_cre = min(
            int(p1['Asist'] * 25 + p1['Kilit Pas'] * 4 + p1['3. Bölgeye Pas']),
            99,
        )
        v1_def = min(int(p1['Pas Kesme (Interception)'] * 12 + 25), 99)
        v1_tac = min(int(p1['Pres / Baskı'] * 2 + 30), 99)
        v1_tec = min(
            int(p1['Başarılı Pas'] * 0.3 + p1['Başarılı Dribbling'] * 10 + 35),
            99,
        )

        v2_att = min(int(p2['Gol'] * 20 + p2['Toplam Şut'] * 5 + 30), 99)
        v2_cre = min(
            int(p2['Asist'] * 25 + p2['Kilit Pas'] * 4 + p2['3. Bölgeye Pas']),
            99,
        )
        v2_def = min(int(p2['Pas Kesme (Interception)'] * 12 + 25), 99)
        v2_tac = min(int(p2['Pres / Baskı'] * 2 + 30), 99)
        v2_tec = min(
            int(p2['Başarılı Pas'] * 0.3 + p2['Başarılı Dribbling'] * 10 + 35),
            99,
        )

        categories = ['ATT', 'CRE', 'DEF', 'TAC', 'TEC']
        r1_vals = [v1_att, v1_cre, v1_def, v1_tac, v1_tec]
        r2_vals = [v2_att, v2_cre, v2_def, v2_tac, v2_tec]

        fig_vs_radar = go.Figure()
        fig_vs_radar.add_trace(
            go.Scatterpolar(
                r=r1_vals + [r1_vals[0]],
                theta=categories + [categories[0]],
                fill='toself',
                fillcolor='rgba(34, 197, 94, 0.25)',
                line=dict(color='#22c55e', width=2.5),
                name=p1_name,
            )
        )
        fig_vs_radar.add_trace(
            go.Scatterpolar(
                r=r2_vals + [r2_vals[0]],
                theta=categories + [categories[0]],
                fill='toself',
                fillcolor='rgba(139, 92, 246, 0.25)',
                line=dict(color='#8b5cf6', width=2.5),
                name=p2_name,
            )
        )
        fig_vs_radar.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True, range=[0, 100], showticklabels=False
                ),
                bgcolor='#1a2234',
            ),
            paper_bgcolor='#1a2234',
            plot_bgcolor='#1a2234',
            font=dict(color='#e2e8f0', size=12),
            height=440,
            margin=dict(l=40, r=40, t=30, b=30),
        )

        st.plotly_chart(fig_vs_radar, use_container_width=True)

        st.markdown('<div class="section-kicker">DETAYLI KARŞILAŞTIRMA</div>', unsafe_allow_html=True)
        st.dataframe(
            build_player_compare_table(df_tourney, p1_name, p2_name),
            use_container_width=True,
            hide_index=True,
        )

        summary1 = scouting_profile_text(p1)
        summary2 = scouting_profile_text(p2)
        st.markdown(
            f"""<div class="analysis-note">
<b>{p1_name}:</b> {summary1}<br><br>
<b>{p2_name}:</b> {summary2}
</div>""",
            unsafe_allow_html=True,
        )

    # ÖZELLİK 1: BENZER OYUNCU BULMA MOTORU
    with t_tab3:
      st.subheader(
          '🔍 Benzer Oyuncu Bulma Motoru (Mevki Bazlı Profil Eşleşmesi)'
      )
      target_player = st.selectbox(
          'Analiz Edilecek Oyuncuyu Seçin:',
          df_tourney['Oyuncu'].tolist(),
          key='target_sim_p',
      )

      if target_player:
        target_row = df_tourney[df_tourney['Oyuncu'] == target_player].iloc[0]
        target_pos_cat = target_row['Mevki_Kat']

        df_same_pos = df_tourney[
            df_tourney['Mevki_Kat'] == target_pos_cat
        ].copy()

        feature_cols = [
            'Gol',
            'Beklenen Gol (xG)',
            'Asist',
            'Beklenen Asist (xA)',
            'Kilit Pas',
            'İlerletici Pas',
            '3. Bölgeye Pas',
            'Başarılı Dribbling',
            'Kazanılan İkili Mücadele',
            'Pres / Baskı',
            'Pas Kesme (Interception)',
            'Sahipsiz Top Kazanımı',
        ]

        if target_pos_cat == 'GK':
          feature_cols = [
              'Kurtarış',
              'Yumruklama',
              'Yenen Gol',
              'Engellenen Gol (PSxG-GA)',
              'Başarılı Pas',
          ]

        df_matrix = df_same_pos.set_index('Oyuncu')[feature_cols].fillna(0)
        df_norm = (df_matrix - df_matrix.min()) / (
            df_matrix.max() - df_matrix.min() + 1e-6
        )

        target_vector = df_norm.loc[[target_player]]
        sim_scores = cosine_similarity(df_norm, target_vector).flatten()

        df_sim = pd.DataFrame(
            {'Oyuncu': df_matrix.index, 'Benzerlik Skoru (%)': sim_scores * 100}
        )
        df_sim = df_sim[df_sim['Oyuncu'] != target_player].sort_values(
            by='Benzerlik Skoru (%)', ascending=False
        )

        st.markdown(
            f'### 🎯 **{target_player}** ({target_row["Mevki"]}) İle En Benzer'
            ' Profile Sahip 5 Oyuncu:'
        )
        for _, sim_row in df_sim.head(5).iterrows():
          s_p_name = sim_row['Oyuncu']
          s_score = sim_row['Benzerlik Skoru (%)']
          p_data = df_tourney[df_tourney['Oyuncu'] == s_p_name].iloc[0]
          p_img_url = get_player_image(s_p_name)

          st.markdown(
              f"""<div class="sofa-box" style="display: flex; align-items: center; justify-content: space-between;">
<div style="display: flex; align-items: center; gap: 16px;">
<img src="{p_img_url}" style="width: 55px; height: 55px; border-radius: 50%; object-fit: cover; border: 2px solid #38bdf8;">
<div>
<div style="font-weight: 700; font-size: 1.05rem; color: #f8fafc;">{s_p_name}</div>
<div style="color: #94a3b8; font-size: 0.8rem;">{p_data['Takım']} — {p_data['Mevki']} (Puan: {p_data['Turnuva Puanı']})</div>
</div>
</div>
<div style="text-align: right;">
<div style="font-size: 1.3rem; font-weight: 800; color: #22c55e;">%{s_score:.1f}</div>
<div style="font-size: 0.7rem; color: #64748b;">Mevki Benzerlik İndeksi</div>
</div>
</div>""",
              unsafe_allow_html=True,
          )

# ==============================================================================


    with t_tab4:
      st.subheader('🧠 Oyuncu Scouting Raporu & Form Grafiği')
      selected_scout=st.selectbox('Detaylı scouting yapılacak oyuncu:',sorted(df_tourney['Oyuncu'].tolist()),key='scout_player_select')
      scout_row=df_tourney[df_tourney['Oyuncu']==selected_scout].iloc[0]
      render_scouting_report(scout_row)
      sc1,sc2=st.columns([1.0,1.7])
      with sc1:
          render_player_radar(df_tourney,[selected_scout],'🧭 Oyuncu Profil Radarı')
      with sc2:
          with st.spinner('Maç bazlı oyuncu formu hazırlanıyor...'):
              trend_df=load_player_match_trends(selected_comp)
          if not trend_df.empty:
              p_trend=trend_df[trend_df['Oyuncu']==selected_scout].copy()
              if not p_trend.empty:
                  p_trend['Maç No']=range(1,len(p_trend)+1)
                  fig_form=go.Figure(go.Scatter(x=p_trend['Maç No'],y=p_trend['Rating'],mode='lines+markers',line=dict(color='#60a5fa',width=3),marker=dict(size=8),text=p_trend['Maç'],hovertemplate='Maç %{x}<br>Rating %{y:.1f}<br>%{text}<extra></extra>'))
                  fig_form.update_layout(title='📈 Maçtan Maça Rating Trendi',paper_bgcolor='#101b2d',plot_bgcolor='#101b2d',font=dict(color='#cbd5e1'),height=310,xaxis_title='Maç',yaxis_title='Rating',yaxis=dict(range=[1,10]),margin=dict(l=20,r=20,t=50,b=20))
                  st.plotly_chart(fig_form,use_container_width=True)
                  fig_xg=go.Figure(go.Bar(x=p_trend['Maç No'],y=p_trend['xG'],marker_color='#22c55e',text=p_trend['Gol'].astype(str),hovertemplate='Maç %{x}<br>xG %{y:.2f}<br>Gol: %{text}<extra></extra>'))
                  fig_xg.update_layout(title='🎯 Maç Bazlı xG',paper_bgcolor='#101b2d',plot_bgcolor='#101b2d',font=dict(color='#cbd5e1'),height=250,margin=dict(l=20,r=20,t=50,b=20))
                  st.plotly_chart(fig_xg,use_container_width=True)
              else: st.info('Bu oyuncu için yeterli form verisi bulunamadı.')
          else: st.info('Maç trendi verisi oluşturulamadı.')

    with t_tab5:
      st.subheader('⭐ Kişisel Scout Board')
      render_scout_board(df_tourney)

      st.markdown('<div class="section-kicker">OYUNCU EKLE / ÇIKAR</div>', unsafe_allow_html=True)
      board_player = st.selectbox(
          "Scout Board oyuncusu",
          sorted(df_tourney["Oyuncu"].tolist()),
          key="board_player_select",
      )
      if st.button(
          "⭐ Listeden Çıkar" if is_scouted(board_player) else "⭐ Scout Board'a Ekle",
          key="board_toggle_button",
          use_container_width=True,
      ):
          toggle_scout_player(board_player)
          st.rerun()

# MOD 3: TAKTİKSEL ÇEYREK ANALİZİ (FM QUADRANTS)
# ==============================================================================
elif app_mode == '🎯 Taktik':
  st.markdown(f'<div class="breadcrumb">Futbol Analiz Stüdyosu › <b>{tour["title"]}</b> › <b>Taktik Analiz</b></div>', unsafe_allow_html=True)
  st.title('🎯 Football Manager Tarzı Taktiksel Çeyrek Analizi')

  with st.spinner('Taktiksel matrisler hesaplanıyor...'):
    df_quad = load_tournament_player_stats(selected_comp)

  if not df_quad.empty:
    col_h1, _ = st.columns([2, 1])
    with col_h1:
      highlight_player = st.selectbox(
          'Grafikte Vurgulanacak Oyuncu:',
          ['Hiçbiri'] + sorted(df_quad['Oyuncu'].tolist()),
      )

    q_tab1, q_tab2, q_tab3, q_tab4 = st.tabs([
        '🧤 Kaleciler',
        '🛡️ Defanslar',
        '⚙️ Orta Sahalar',
        '⚽ Forvetler',
    ])

    def draw_quadrant_chart(
        df_sub,
        x_col,
        y_col,
        title,
        top_left_lbl,
        top_right_lbl,
        bottom_left_lbl,
        bottom_right_lbl,
    ):
      if df_sub.empty:
        st.warning('Veri bulunamadı.')
        return

      x_mean = df_sub[x_col].mean()
      y_mean = df_sub[y_col].mean()

      fig = go.Figure()
      fig.add_trace(
          go.Scatter(
              x=df_sub[x_col],
              y=df_sub[y_col],
              mode='markers',
              marker=dict(size=8, color='#64748b', opacity=0.7),
              text=df_sub['Oyuncu'] + ' (' + df_sub['Takım'] + ')',
              hoverinfo='text+x+y',
              name='Oyuncular',
          )
      )

      if (
          highlight_player != 'Hiçbiri'
          and highlight_player in df_sub['Oyuncu'].values
      ):
        p_row = df_sub[df_sub['Oyuncu'] == highlight_player].iloc[0]
        fig.add_trace(
            go.Scatter(
                x=[p_row[x_col]],
                y=[p_row[y_col]],
                mode='markers+text',
                marker=dict(
                    size=14,
                    color='#facc15',
                    line=dict(color='white', width=2),
                ),
                text=[f"<b>{p_row['Oyuncu']}</b>"],
                textposition='top center',
                textfont=dict(color='#facc15', size=12),
                name='Vurgulanan',
            )
        )

      fig.add_vline(
          x=x_mean, line_width=1.5, line_dash='dash', line_color='#94a3b8'
      )
      fig.add_hline(
          y=y_mean, line_width=1.5, line_dash='dash', line_color='#94a3b8'
      )

      x_max = df_sub[x_col].max()
      x_min = df_sub[x_col].min()
      y_max = df_sub[y_col].max()
      y_min = df_sub[y_col].min()

      annotations = [
          dict(
              x=x_min + (x_mean - x_min) * 0.2,
              y=y_max,
              text=f'<b>{top_left_lbl}</b>',
              showarrow=False,
              font=dict(color='#22c55e', size=11),
          ),
          dict(
              x=x_mean + (x_max - x_mean) * 0.8,
              y=y_max,
              text=f'<b>{top_right_lbl}</b>',
              showarrow=False,
              font=dict(color='#38bdf8', size=11),
          ),
          dict(
              x=x_min + (x_mean - x_min) * 0.2,
              y=y_min,
              text=f'<b>{bottom_left_lbl}</b>',
              showarrow=False,
              font=dict(color='#ef4444', size=11),
          ),
          dict(
              x=x_mean + (x_max - x_mean) * 0.8,
              y=y_min,
              text=f'<b>{bottom_right_lbl}</b>',
              showarrow=False,
              font=dict(color='#f59e0b', size=11),
          ),
      ]

      fig.update_layout(
          title=dict(text=title, font=dict(size=14, color='#f8fafc')),
          xaxis_title=x_col,
          yaxis_title=y_col,
          paper_bgcolor='#1a2234',
          plot_bgcolor='#1a2234',
          margin=dict(l=30, r=30, t=40, b=30),
          height=380,
          showlegend=False,
          annotations=annotations,
      )

      st.plotly_chart(fig, use_container_width=True)

    with q_tab1:
      df_gk = df_quad[df_quad['Mevki_Kat'] == 'GK']
      draw_quadrant_chart(
          df_gk,
          'Kurtarış',
          'Engellenen Gol (PSxG-GA)',
          'KALECİLİK & ENGELENEN GOL MATRİSİ',
          'Aza Şutta Yüksek Engelleme',
          'Yüksek Kurtarış & Yüksek Engelleme',
          'Düşük Performanslı Kaleci',
          'Çok Kurtarış / Yüksek Yenen Gol',
      )

    with q_tab2:
      df_def = df_quad[df_quad['Mevki_Kat'].isin(['CB', 'FB'])]
      col_d1, col_d2 = st.columns(2)
      with col_d1:
        draw_quadrant_chart(
            df_def,
            'Top Kaybı',
            'Sahipsiz Top Kazanımı',
            'TOPA SAHİP OLMA & RECOVERY',
            'Sık Top Kazanır / Az Top Kaybeder',
            'Çok Aktivite / Riskli Pasör',
            'Düşük Etki',
            'Top Kaybı Yüksek / Az Kazanır',
        )
      with col_d2:
        draw_quadrant_chart(
            df_def,
            'İlerletici Pas',
            'Uzaklaştırma & Blok',
            'OYUN KURMA & SAVUNMA AKSİYONU',
            'Saf Süpürücü Stoper',
            'Modern Oyun Kurucu Stoper',
            'Pasif Defansör',
            'Sadece Pasör Defans',
        )

    with q_tab3:
      df_mid = df_quad[df_quad['Mevki_Kat'].isin(['DM', 'CM', 'AM'])]
      col_m1, col_m2 = st.columns(2)
      with col_m1:
        draw_quadrant_chart(
            df_mid,
            'Beklenen Asist (xA)',
            'Kilit Pas',
            'ASİST & YARATICILIK (PLAYMAKING)',
            'Az Pasla Yüksek Kalite Pozisyon',
            'Elit Oyun Kurucu',
            'Düşük Yaratıcılık',
            'Çok Pas / Düşük Kalite',
        )
      with col_m2:
        draw_quadrant_chart(
            df_mid,
            'Pres / Baskı',
            'Pas Kesme (Interception)',
            'SAVUNMA & PRES KATKISI',
            'Konumsal Akıllı',
            'Yüksek Pres Canavarı',
            'Pasif Orta Saha',
            'Çok Koşar / Az Top Keser',
        )

    with q_tab4:
      df_fwd = df_quad[df_quad['Mevki_Kat'].isin(['WG', 'ST'])]
      col_f1, col_f2 = st.columns(2)
      with col_f1:
        draw_quadrant_chart(
            df_fwd,
            'Toplam Şut',
            'Ceza Sahasında Dokunuş',
            'ŞUT & CEZA SAHASI HAREKETLİLİK',
            'Az Şut / Yüksek Etki',
            'Aktif & Tehlikeli',
            'Pasif Hücumcu',
            'Uzaktan Şutör',
        )
      with col_f2:
        draw_quadrant_chart(
            df_fwd,
            'Beklenen Gol (xG)',
            'Gol',
            'GOLCÜLÜK & BİTİRİCİLİK MATRİSİ',
            'Klinik Bitirici',
            'Elit Golcü',
            'Düşük Skor',
            'Cömert / Harcayan',
        )

# ==============================================================================
# MOD 4: TAKIM ANALİZİ & RADAR MATRİSLERİ
# ==============================================================================
elif app_mode == '🛡 Takımlar':
  st.markdown(f'<div class="breadcrumb">Futbol Analiz Stüdyosu › <b>{tour["title"]}</b> › <b>Takım Analizi</b></div>', unsafe_allow_html=True)
  st.title('🛡️ Football Manager Tarzı Takım Analizi & Radar Matrisleri')

  with st.spinner('Takım profilleri hesaplanıyor...'):
    df_teams = load_tournament_team_stats(selected_comp)

  if not df_teams.empty:
    team_list = sorted(df_teams['Takım'].tolist())
    col_t_sel1, col_t_sel2 = st.columns(2)
    with col_t_sel1:
      team1_name = st.selectbox('1. Takım:', team_list, index=0)
    with col_t_sel2:
      team2_name = st.selectbox(
          '2. Karşılaştırılacak Takım:', ['Turnuva Ortalaması'] + team_list, index=0
      )

    t1_row = df_teams[df_teams['Takım'] == team1_name].iloc[0]
    render_team_profile(df_teams, team1_name)
    avg_goals = df_teams['Maç Başı Attığı Gol'].mean()
    avg_xg = df_teams['Maç Başı xG'].mean()
    avg_xg_eff = df_teams['xG Verimliliği (%)'].mean()
    avg_shots = df_teams['Maç Başı Şut'].mean()
    avg_key_passes = df_teams['Maç Başı Kilit Pas'].mean()
    avg_3rd_passes = df_teams['Maç Başı 3. Bölgeye Pas'].mean()
    avg_box_passes = df_teams['Maç Başı Ceza Sahasına Pas'].mean()
    avg_rec = df_teams['Maç Başı Top Kazanma (Recovery)'].mean()
    avg_press = df_teams['Maç Başı Pres / Baskı'].mean()
    avg_inter = df_teams['Maç Başı Pas Kesme'].mean()
    avg_fouls = df_teams['Maç Başı Yapılan Faul'].mean()
    avg_clear = df_teams['Maç Başı Uzaklaştırma'].mean()
    avg_ppda = df_teams['PPDA'].mean()

    if team2_name != 'Turnuva Ortalaması':
      t2_row = df_teams[df_teams['Takım'] == team2_name].iloc[0]
      t2_label = team2_name
    else:
      t2_label = 'Turnuva Ortalaması'

    flag1 = get_flag(team1_name)
    flag2 = get_flag(team2_name) if team2_name != 'Turnuva Ortalaması' else ''

    st.markdown(
        f"""<div class="match-header" style="margin-top: 10px;">
<div class="team-title"><img class="flag-img" src="{flag1}" width="32"> {team1_name}</div>
<div style="color: #94a3b8; font-weight: 700; font-size: 0.95rem;">VS</div>
<div class="team-title">{team2_name} {f'<img class="flag-img" src="{flag2}" width="32">' if flag2 else ''}</div>
</div>""",
        unsafe_allow_html=True,
    )

    tr_tab1, tr_tab2 = st.tabs(['⚽ Hücum & Oyun Kuruculuk', '🛡️ Savunma & Pres'])

    def create_team_radar(
        categories, vals1, vals2, title, label1, label2, max_val_list
    ):
      fig = go.Figure()
      norm1 = [
          min(int((v / m) * 100), 100) for v, m in zip(vals1, max_val_list)
      ]
      norm2 = [
          min(int((v / m) * 100), 100) for v, m in zip(vals2, max_val_list)
      ]

      fig.add_trace(
          go.Scatterpolar(
              r=norm1 + [norm1[0]],
              theta=categories + [categories[0]],
              fill='toself',
              fillcolor='rgba(56, 189, 248, 0.3)',
              line=dict(color='#38bdf8', width=2),
              name=label1,
          )
      )
      fig.add_trace(
          go.Scatterpolar(
              r=norm2 + [norm2[0]],
              theta=categories + [categories[0]],
              fill='toself',
              fillcolor='rgba(239, 68, 68, 0.25)',
              line=dict(color='#ef4444', width=2, dash='dot'),
              name=label2,
          )
      )
      fig.update_layout(
          polar=dict(
              radialaxis=dict(
                  visible=True, range=[0, 100], showticklabels=False
              ),
              bgcolor='#1a2234',
          ),
          paper_bgcolor='#1a2234',
          plot_bgcolor='#1a2234',
          font=dict(color='#cbd5e1', size=11),
          height=420,
          title=dict(text=title, font=dict(size=14, color='#f8fafc')),
      )
      st.plotly_chart(fig, use_container_width=True)

    with tr_tab1:
      att_cats = [
          'Gol',
          'xG',
          'xG Verimlilik',
          'Şut',
          'Kilit Pas',
          '3. Bölge',
          'Ceza Sahası',
      ]
      att_vals1 = [
          t1_row['Maç Başı Attığı Gol'],
          t1_row['Maç Başı xG'],
          t1_row['xG Verimliliği (%)'],
          t1_row['Maç Başı Şut'],
          t1_row['Maç Başı Kilit Pas'],
          t1_row['Maç Başı 3. Bölgeye Pas'],
          t1_row['Maç Başı Ceza Sahasına Pas'],
      ]
      att_vals2 = (
          [
              t2_row['Maç Başı Attığı Gol'],
              t2_row['Maç Başı xG'],
              t2_row['xG Verimliliği (%)'],
              t2_row['Maç Başı Şut'],
              t2_row['Maç Başı Kilit Pas'],
              t2_row['Maç Başı 3. Bölgeye Pas'],
              t2_row['Maç Başı Ceza Sahasına Pas'],
          ]
          if team2_name != 'Turnuva Ortalaması'
          else [
              avg_goals,
              avg_xg,
              avg_xg_eff,
              avg_shots,
              avg_key_passes,
              avg_3rd_passes,
              avg_box_passes,
          ]
      )
      max_att = [
          df_teams['Maç Başı Attığı Gol'].max() * 1.1,
          df_teams['Maç Başı xG'].max() * 1.1,
          max(df_teams['xG Verimliliği (%)'].max() * 1.1, 1),
          df_teams['Maç Başı Şut'].max() * 1.1,
          df_teams['Maç Başı Kilit Pas'].max() * 1.1,
          df_teams['Maç Başı 3. Bölgeye Pas'].max() * 1.1,
          df_teams['Maç Başı Ceza Sahasına Pas'].max() * 1.1,
      ]
      create_team_radar(
          att_cats,
          att_vals1,
          att_vals2,
          '⚽ HÜCUM & OYUN KURUCULUK RADARI',
          team1_name,
          t2_label,
          max_att,
      )

    with tr_tab2:
      def_cats = ['Recovery', 'Pres', 'Pas Kesme', 'Uzaklaştırma', 'Faul', 'PPDA Yoğunluğu']
      def_vals1 = [
          t1_row['Maç Başı Top Kazanma (Recovery)'],
          t1_row['Maç Başı Pres / Baskı'],
          t1_row['Maç Başı Pas Kesme'],
          t1_row['Maç Başı Uzaklaştırma'],
          t1_row['Maç Başı Yapılan Faul'],
          round(1 / max(t1_row['PPDA'], 0.1), 3),
      ]
      def_vals2 = (
          [
              t2_row['Maç Başı Top Kazanma (Recovery)'],
              t2_row['Maç Başı Pres / Baskı'],
              t2_row['Maç Başı Pas Kesme'],
              t2_row['Maç Başı Uzaklaştırma'],
              t2_row['Maç Başı Yapılan Faul'],
              round(1 / max(t2_row['PPDA'], 0.1), 3),
          ]
          if team2_name != 'Turnuva Ortalaması'
          else [
              avg_rec,
              avg_press,
              avg_inter,
              avg_clear,
              avg_fouls,
              round(1 / max(avg_ppda, 0.1), 3),
          ]
      )
      max_def = [
          df_teams['Maç Başı Top Kazanma (Recovery)'].max() * 1.1,
          df_teams['Maç Başı Pres / Baskı'].max() * 1.1,
          df_teams['Maç Başı Pas Kesme'].max() * 1.1,
          df_teams['Maç Başı Uzaklaştırma'].max() * 1.1,
          df_teams['Maç Başı Yapılan Faul'].max() * 1.1,
          max((1 / df_teams['PPDA'].clip(lower=0.1)).max() * 1.1, 0.01),
      ]
      create_team_radar(
          def_cats,
          def_vals1,
          def_vals2,
          '🛡️ SAVUNMA & PRES RADARI',
          team1_name,
          t2_label,
          max_def,
      )
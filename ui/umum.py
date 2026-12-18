"""Bagian bersama dashboard: pemuatan data, format angka Indonesia, tema grafik, dan komponen kartu."""

import base64
import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

BASE = Path(__file__).resolve().parent.parent
DATA_KEC = BASE / "data" / "processed" / "kebakaran_kecamatan.csv"
DATA_KOTA = BASE / "data" / "processed" / "ringkasan_kota.csv"
DATA_PETA = BASE / "data" / "processed" / "batas_kecamatan.geojson"
INTERPRETASI = BASE / "analysis" / "interpretasi.md"
REPO_URL = "https://github.com/rafivahen-debug/Pola-kebakaran-di-Semarang"

# Palet: merah bata untuk kebakaran, biru untuk tertangani cepat, jingga untuk lambat
MERAH = "#B4321F"
MERAH_MUDA = "#E8A598"
BIRU = "#2F6F8F"
JINGGA = "#D9822B"
ABU = "#8C8279"
TEKS = "#1E1A17"
SKALA_MERAH = ["#FBEFE6", "#F4C9A8", "#EB9A6E", "#D9623F", "#B4321F", "#7A1E12"]
SKALA_BEDA = [[0, "#2F6F8F"], [0.5, "#F4EFE9"], [1, "#B4321F"]]

UKURAN = {
    "Jumlah kejadian": ("jumlah_kebakaran", "Jumlah kebakaran", "kejadian"),
    "Per 100 ribu penduduk": ("kebakaran_per_100rb_penduduk", "Kebakaran per 100 ribu penduduk", "per 100 ribu"),
    "Perubahan tahunan": ("perubahan_jumlah", "Perubahan dari tahun sebelumnya", "kejadian"),
}

# Template Plotly: format angka Indonesia (koma desimal, titik ribuan) dan gaya yang tenang
pio.templates["kebakaran"] = go.layout.Template(
    layout=dict(
        separators=",.",
        font=dict(family="Plus Jakarta Sans, Source Sans Pro, sans-serif", size=13, color=TEKS),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=[MERAH, BIRU, JINGGA, ABU],
        xaxis=dict(gridcolor="#E9E1D7", zerolinecolor="#D8CEC2", linecolor="#D8CEC2"),
        yaxis=dict(gridcolor="#E9E1D7", zerolinecolor="#D8CEC2", linecolor="#D8CEC2"),
        hoverlabel=dict(bgcolor="white", font_size=13),
        margin=dict(t=30, b=10, l=10, r=10),
        legend=dict(orientation="h", y=-0.2),
    )
)
pio.templates.default = "plotly_white+kebakaran"


@st.cache_data
def muat_data():
    kec = pd.read_csv(DATA_KEC)
    kota = pd.read_csv(DATA_KOTA)
    return kec, kota


@st.cache_data
def muat_peta():
    return json.loads(DATA_PETA.read_text(encoding="utf-8"))


def fmt_int(x) -> str:
    """Angka bulat gaya Indonesia: 1.406"""
    return f"{int(round(x)):,}".replace(",", ".")


def fmt_dec(x, d=1) -> str:
    """Desimal gaya Indonesia: 15,97"""
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_tanda(x, d=0) -> str:
    """Dengan tanda + / −: +10, −19"""
    teks = fmt_int(abs(x)) if d == 0 else fmt_dec(abs(x), d)
    return ("+" if x > 0 else "−" if x < 0 else "±") + teks


def persen(bagian, total) -> float:
    return bagian / total * 100 if total else 0.0


FONT_URL = "https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap"
FONT = "'Plus Jakarta Sans', 'Source Sans Pro', sans-serif"

# Warna aksen kartu (bergantian supaya tidak monoton)
AKSEN = {"merah": ("#B4321F", "#FBE7E2"), "jingga": ("#D9822B", "#FCEFDF"), "biru": ("#2F6F8F", "#E2EEF3"),
         "arang": ("#2B2420", "#ECE6E0")}

_CSS = """
<style>
:root {--kb-merah:#B4321F; --kb-bara:#E2582B; --kb-jingga:#D9822B; --kb-arang:#1E1A17; --kb-krem:#FBF8F4;}
.kb-hero, .kb-banner, .kb-kartu, .kb-temuan, .kb-pos, .kb-bagian {font-family: %(font)s;}

/* Latar: krem hangat dengan cahaya bara samar dan pola titik halus */
[data-testid="stApp"] {
  background-color: #FBF8F4;
  background-image:
    radial-gradient(1200px 500px at 100%% -5%%, rgba(226,88,43,0.10), transparent 60%%),
    radial-gradient(900px 600px at -10%% 110%%, rgba(47,111,143,0.07), transparent 60%%),
    radial-gradient(rgba(30,26,23,0.055) 1px, transparent 1px);
  background-size: auto, auto, 22px 22px;
  background-attachment: fixed;
}
[data-testid="stHeader"] {background: transparent;}
[data-testid="stMainBlockContainer"] {padding-top: 2.2rem; max-width: 1280px;}
h1, h2, h3, h4 {letter-spacing: -0.015em; font-weight: 700 !important;}

/* Sidebar gelap */
[data-testid="stSidebar"] {background: linear-gradient(180deg, #1E1814 0%%, #2A1A14 60%%, #3B1C13 100%%);}
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] {border-radius: 10px; margin: 2px 0;}
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] {
  background: linear-gradient(90deg, rgba(226,88,43,0.35), rgba(226,88,43,0.08));
  box-shadow: inset 3px 0 0 #F08A4B;}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {color: #BFAFA2 !important;}

/* Panel (st.container(border=True)) jadi kartu putih bertepi lembut */
[class*="st-key-panel"] {
  background: #FFFFFF; border-radius: 18px !important; border: 1px solid #EADFD3 !important;
  box-shadow: 0 1px 2px rgba(60,30,20,0.04), 0 10px 30px rgba(60,30,20,0.06); padding: 0.4rem 0.6rem;}

/* Hero beranda */
.kb-hero {position: relative; overflow: hidden; border-radius: 24px; padding: 2.4rem 2.6rem; color: #FFF;
  background:
    radial-gradient(600px 320px at 85%% 110%%, rgba(240,138,75,0.55), transparent 65%%),
    radial-gradient(500px 260px at 70%% -20%%, rgba(180,50,31,0.45), transparent 60%%),
    linear-gradient(125deg, #15100D 0%%, #2A1711 45%%, #5E1C11 78%%, #9A2A18 100%%);
  box-shadow: 0 20px 50px rgba(90,30,15,0.28); min-height: 300px;}
.kb-hero::after {content:""; position:absolute; inset:0; pointer-events:none;
  background-image: radial-gradient(rgba(255,255,255,0.07) 1px, transparent 1px); background-size: 18px 18px;}
.kb-hero .isi {position: relative; z-index: 2; max-width: 56%%;}
.kb-hero .alis {display:inline-flex; gap:0.5rem; align-items:center; font-size:0.78rem; letter-spacing:0.12em;
  text-transform:uppercase; color:#FFC9A6; background:rgba(255,255,255,0.08); border:1px solid rgba(255,255,255,0.14);
  padding:0.3rem 0.75rem; border-radius:999px;}
.kb-hero h1 {font-size: 3.1rem; line-height: 1.05; margin: 0.9rem 0 0.7rem 0; color:#FFF; font-weight:800 !important;}
.kb-hero h1 span {background: linear-gradient(90deg, #FFB27A, #FF6A3D); -webkit-background-clip: text;
  background-clip: text; color: transparent;}
.kb-hero p {font-size: 1.05rem; color: #EADBD0; line-height: 1.55; margin: 0;}
.kb-hero .chips {display:flex; flex-wrap:wrap; gap:0.6rem; margin-top:1.4rem;}
.kb-hero .chip {background: rgba(255,255,255,0.08); border:1px solid rgba(255,255,255,0.15); border-radius:14px;
  padding:0.5rem 0.8rem; backdrop-filter: blur(4px);}
.kb-hero .chip b {display:block; font-size:1.35rem; font-weight:800; color:#FFF;}
.kb-hero .chip span {font-size:0.78rem; color:#E6CDBF;}
.kb-hero .seni {position:absolute; right:2.5%%; top:50%%; transform:translateY(-50%%); width:40%%; max-width:520px;
  z-index:1; opacity:0.95; filter: drop-shadow(0 0 18px rgba(255,120,60,0.25));}

/* Banner halaman lain */
.kb-banner {position:relative; overflow:hidden; border-radius:20px; padding:1.5rem 1.9rem; color:#FFF; margin-bottom:0.6rem;
  background: radial-gradient(500px 200px at 95%% 120%%, rgba(240,138,75,0.45), transparent 65%%),
              linear-gradient(120deg, #1A1310 0%%, #33190F 60%%, #7A2414 100%%);
  box-shadow: 0 12px 34px rgba(90,30,15,0.20);}
.kb-banner::after {content:""; position:absolute; inset:0; pointer-events:none;
  background-image: radial-gradient(rgba(255,255,255,0.06) 1px, transparent 1px); background-size: 18px 18px;}
.kb-banner .isi {position:relative; z-index:2; max-width:70%%;}
.kb-banner .alis {font-size:0.75rem; letter-spacing:0.12em; text-transform:uppercase; color:#FFC9A6; display:flex; align-items:center; gap:0.4rem;}
.kb-banner .judul {font-size:2rem; font-weight:800; line-height:1.15; margin:0.35rem 0 0.4rem 0;}
.kb-banner .lead {font-size:0.98rem; color:#EADBD0; line-height:1.5;}
.kb-banner .seni {position:absolute; right:1.2rem; top:50%%; transform:translateY(-50%%); height:86%%; opacity:0.55; z-index:1;}
.kb-ikon {font-family:'Material Symbols Rounded' !important; font-weight:normal; font-style:normal; line-height:1;
  letter-spacing:normal; text-transform:none; white-space:nowrap; direction:ltr; -webkit-font-feature-settings:'liga';
  font-feature-settings:'liga'; -webkit-font-smoothing:antialiased; font-size:1.25rem;}

/* Kartu angka */
.kb-kartu {position:relative; background:#FFFFFF; border:1px solid #EADFD3; border-radius:18px; padding:1.05rem 1.15rem 1rem;
  height:100%%; box-shadow:0 1px 2px rgba(60,30,20,0.04), 0 10px 28px rgba(60,30,20,0.06); overflow:hidden;}
.kb-kartu::before {content:""; position:absolute; left:0; top:0; right:0; height:4px; background:var(--aksen);}
.kb-kartu .kepala {display:flex; align-items:center; gap:0.55rem; margin-bottom:0.55rem;}
.kb-kartu .lencana {width:34px; height:34px; border-radius:10px; display:grid; place-items:center; background:var(--muda); color:var(--aksen);}
.kb-kartu .label {font-size:0.86rem; color:#5A5048; font-weight:600;}
.kb-kartu .angka {font-size:2.05rem; font-weight:800; color:var(--aksen); line-height:1.05;}
.kb-kartu .sub {font-size:0.8rem; color:#8C8279; margin-top:0.4rem;}

/* Judul bagian */
.kb-bagian {display:flex; align-items:center; gap:0.7rem; margin:0.6rem 0 0.3rem 0;}
.kb-bagian .garis {width:6px; height:30px; border-radius:4px; background:linear-gradient(180deg,#FF7A45,#B4321F);}
.kb-bagian h3 {margin:0 !important; padding:0 !important; font-size:1.35rem;}
.kb-bagian .sub {color:#8C8279; font-size:0.9rem; margin-left:auto;}

/* Temuan */
.kb-temuan {position:relative; background:#FFFFFF; border:1px solid #EADFD3; border-radius:18px; padding:1.1rem 1.25rem 1rem 1.25rem;
  margin-bottom:0.35rem; box-shadow:0 1px 2px rgba(60,30,20,0.04), 0 10px 28px rgba(60,30,20,0.05); overflow:hidden;}
.kb-temuan .nomor {position:absolute; right:1rem; top:0.2rem; font-size:3.6rem; font-weight:800; color:var(--muda); line-height:1;}
.kb-temuan .no {font-size:0.74rem; color:var(--aksen); letter-spacing:0.1em; text-transform:uppercase; font-weight:700;}
.kb-temuan h4 {margin:0.2rem 0 0.45rem 0; font-size:1.12rem; position:relative;}
.kb-temuan .besar {font-size:1.8rem; font-weight:800; color:var(--aksen);}
.kb-temuan .ket {font-size:0.88rem; color:#5A5048;}
.kb-temuan p {margin:0.5rem 0 0 0; color:#2E2823; font-size:0.95rem; line-height:1.5; position:relative;}

/* Kartu pos Damkar */
.kb-pos {background:#FFFFFF; border:1px solid #EADFD3; border-radius:16px; padding:0.95rem 1.05rem; margin-bottom:0.6rem;
  box-shadow:0 6px 20px rgba(60,30,20,0.05);}
.kb-pos.kisi {min-height: 228px;}
.kb-pos.aktif {border:2px solid #E2582B; box-shadow:0 10px 28px rgba(226,88,43,0.18);}
.kb-pos .nama {font-weight:800; font-size:1.05rem; display:flex; align-items:center; gap:0.45rem;}
.kb-pos .nama .titik {width:12px; height:12px; border-radius:50%%; background:#1E1A17; box-shadow:0 0 0 3px #FFFFFF, 0 0 0 5px #E2582B;}
.kb-pos .alias {font-size:0.8rem; color:#8C8279; margin-top:0.1rem;}
.kb-pos .alamat {font-size:0.92rem; color:#2E2823; margin-top:0.45rem;}
.kb-pos .wil {display:flex; flex-wrap:wrap; gap:0.3rem; margin-top:0.55rem;}
.kb-pos .wil span {font-size:0.75rem; background:#FBE7E2; color:#8E2A17; border-radius:999px; padding:0.15rem 0.55rem;}
.kb-pos a {font-size:0.85rem; color:#B4321F; font-weight:700; text-decoration:none;}

.kb-catatan {font-size:0.85rem; color:#6B625A;}
.stPlotlyChart .main-svg {background: transparent !important;}
.kb-temuan h4 {padding-right: 3.6rem;}
[data-testid="stMetric"] {background:#FFFFFF; border:1px solid #EADFD3; border-radius:16px; padding:0.8rem 1rem;
  box-shadow:0 6px 20px rgba(60,30,20,0.05);}
[data-testid="stExpander"] details {background:#FFFFFF; border-radius:14px;}
/* Layar HP/tablet kecil: paksa kolom menumpuk ke bawah (tidak bergantung pada versi Streamlit) */
@media (max-width: 760px) {
  [data-testid="stMainBlockContainer"] {padding-top: 3.8rem !important; padding-left: 0.9rem !important;
    padding-right: 0.9rem !important;}
  [data-testid="stHorizontalBlock"] {flex-wrap: wrap !important; flex-direction: row !important; gap: 0.75rem !important;}
  [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
  [data-testid="stHorizontalBlock"] > [data-testid="column"] {
    flex: 1 1 100%% !important; width: 100%% !important; min-width: 100%% !important; max-width: 100%% !important;}
  /* baris kartu angka (container dengan key "kpi_...") dan tautan halaman: dua per baris */
  [class*="st-key-kpi"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
  [class*="st-key-kpi"] [data-testid="stHorizontalBlock"] > [data-testid="column"],
  [class*="st-key-panel_jelajahi"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
  [class*="st-key-panel_jelajahi"] [data-testid="stHorizontalBlock"] > [data-testid="column"] {
    flex: 1 1 calc(50%% - 0.5rem) !important; width: calc(50%% - 0.5rem) !important;
    min-width: calc(50%% - 0.5rem) !important; max-width: none !important;}
  [data-testid="stButtonGroup"] > div {flex-wrap: wrap !important; overflow-x: visible !important; row-gap: 0.4rem;}
  .kb-kartu {padding: 0.85rem 0.9rem;} .kb-kartu .angka {font-size: 1.55rem;} .kb-kartu .label {font-size: 0.8rem;}
  .kb-kartu .lencana {width: 28px; height: 28px;} .kb-bagian .sub {display: none;}
  .kb-temuan .nomor {font-size: 2.6rem;}
  .kb-hero {padding:1.6rem 1.3rem;} .kb-hero .isi {max-width:100%%;} .kb-hero h1 {font-size:2.2rem;}
  .kb-hero .seni {position:relative; width:100%%; transform:none; right:0; top:0; margin-top:1rem; opacity:0.9;}
  .kb-banner .isi {max-width:100%%;} .kb-banner .seni {display:none;} .kb-banner .judul {font-size:1.55rem;}
}
</style>
"""


def pasang_gaya():
    """Font Plus Jakarta Sans (Google Fonts; tanpa internet otomatis memakai font cadangan) dan CSS tampilan."""
    st.html(f"<style>@import url('{FONT_URL}');</style>" + _CSS % {"font": FONT})


def ikon(nama: str) -> str:
    """Ikon Material Symbols (font bawaan Streamlit) sebagai HTML."""
    return f'<span class="kb-ikon">{nama}</span>'


def siluet_svg(warna: dict | None = None, titik: list[tuple[float, float]] | None = None,
               garis: str = "rgba(255,255,255,0.55)", kelas: str = "seni") -> str:
    """Siluet 16 kecamatan sebagai SVG. warna: {kecamatan: warna isi}; titik: [(lon, lat)] pos Damkar."""
    fitur = muat_peta()["features"]
    xs = [c[0] for f in fitur for poly in _poligon(f) for ring in poly for c in ring]
    ys = [c[1] for f in fitur for poly in _poligon(f) for ring in poly for c in ring]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    lebar, tinggi = 600, 600 * (y1 - y0) / (x1 - x0) * 1.008

    def p(lon, lat):
        return (lon - x0) / (x1 - x0) * lebar, (y1 - lat) / (y1 - y0) * tinggi

    jalur = []
    for f in fitur:
        nama = f["properties"]["kecamatan"]
        d = ""
        for poly in _poligon(f):
            for ring in poly:
                d += "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in (p(*c) for c in ring)) + "Z"
        isi = (warna or {}).get(nama, "rgba(255,255,255,0.06)")
        jalur.append(f'<path d="{d}" fill="{isi}" stroke="{garis}" stroke-width="1.1" stroke-linejoin="round"/>')
    for lon, lat in titik or []:
        x, y = p(lon, lat)
        jalur.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="16" fill="url(#kbglow)"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="#FFF3E8" stroke="#FF6A3D" stroke-width="2.5"/>'
        )
    defs = ('<defs><radialGradient id="kbglow"><stop offset="0" stop-color="#FFB27A" stop-opacity="0.9"/>'
            '<stop offset="1" stop-color="#FF6A3D" stop-opacity="0"/></radialGradient></defs>')
    svg = (f'<svg viewBox="-10 -10 {lebar + 20:.0f} {tinggi + 20:.0f}" xmlns="http://www.w3.org/2000/svg">'
           f'{defs}{"".join(jalur)}</svg>')
    # st.html membuang tag <svg>, jadi siluet dikirim sebagai gambar data URI
    data = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f'<img class="{kelas}" src="data:image/svg+xml;base64,{data}" alt="Peta 16 kecamatan Kota Semarang">'


def _poligon(f):
    g = f["geometry"]
    return [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]


def hero(alis: str, judul: str, sorot: str, lead: str, chips: list[tuple[str, str]], seni: str = ""):
    pasang_gaya()
    isi_chip = "".join(f'<div class="chip"><b>{a}</b><span>{b}</span></div>' for a, b in chips)
    st.html(
        f'<div class="kb-hero"><div class="isi"><div class="alis">{ikon("local_fire_department")} {alis}</div>'
        f'<h1>{judul}<br><span>{sorot}</span></h1><p>{lead}</p><div class="chips">{isi_chip}</div></div>{seni}</div>'
    )


def judul_halaman(eyebrow: str, judul: str, lead: str | None = None, ikon_nama: str = "local_fire_department"):
    pasang_gaya()
    st.html(
        f'<div class="kb-banner"><div class="isi"><div class="alis">{ikon(ikon_nama)} {eyebrow}</div>'
        f'<div class="judul">{judul}</div>' + (f'<div class="lead">{lead}</div>' if lead else "")
        + f'</div>{siluet_svg(garis="rgba(255,190,150,0.55)")}</div>'
    )


def judul_bagian(teks: str, sub: str = ""):
    st.html(f'<div class="kb-bagian"><div class="garis"></div><h3>{teks}</h3>'
            + (f'<div class="sub">{sub}</div>' if sub else "") + "</div>")


def kartu(angka: str, label: str, sub: str = "", aksen: str = "merah", ikon_nama: str = "local_fire_department"):
    warna, muda = AKSEN[aksen]
    st.html(
        f'<div class="kb-kartu" style="--aksen:{warna}; --muda:{muda}"><div class="kepala">'
        f'<div class="lencana">{ikon(ikon_nama)}</div><div class="label">{label}</div></div>'
        f'<div class="angka">{angka}</div>' + (f'<div class="sub">{sub}</div>' if sub else "") + "</div>"
    )


def catatan_data():
    st.caption(
        "Sumber: BPS Kota Semarang (sumber asli Damkar Kota Semarang). Penduduk hanya tersedia untuk 2025, "
        "jadi angka per 100 ribu penduduk 2021–2024 adalah perkiraan. Angka 2021–2022 jauh lebih rendah daripada "
        "2023–2025 dan mungkin dipengaruhi perbedaan cara pencatatan, jadi kenaikannya belum tentu kenaikan murni."
    )

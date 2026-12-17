"""Bagian bersama dashboard: pemuatan data, format angka Indonesia, tema grafik, dan komponen kartu."""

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
        font=dict(family="Source Sans Pro, sans-serif", size=13, color=TEKS),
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


def pasang_gaya():
    """CSS kecil untuk kartu angka dan judul halaman."""
    st.html(
        """
        <style>
        .kb-eyebrow {font-size:0.8rem; letter-spacing:0.08em; text-transform:uppercase; color:#8C8279; margin-bottom:0.2rem;}
        .kb-judul {font-size:2.3rem; line-height:1.15; font-weight:700; margin:0 0 0.4rem 0; color:#1E1A17;}
        .kb-lead {font-size:1.08rem; color:#4A423B; max-width:46rem; margin-bottom:0.5rem;}
        .kb-kartu {background:#FFFFFF; border:1px solid #E4DBD0; border-radius:12px; padding:1rem 1.1rem; height:100%;}
        .kb-kartu .angka {font-size:2.1rem; font-weight:700; color:#B4321F; line-height:1.1;}
        .kb-kartu .label {font-size:0.92rem; color:#4A423B; margin-top:0.25rem;}
        .kb-kartu .sub {font-size:0.8rem; color:#8C8279; margin-top:0.35rem;}
        .kb-temuan {background:#FFFFFF; border-left:4px solid #B4321F; border-radius:10px; padding:1rem 1.2rem; margin-bottom:0.3rem;}
        .kb-temuan .no {font-size:0.78rem; color:#8C8279; letter-spacing:0.06em; text-transform:uppercase;}
        .kb-temuan h4 {margin:0.15rem 0 0.4rem 0; font-size:1.15rem;}
        .kb-temuan .besar {font-size:1.9rem; font-weight:700; color:#B4321F;}
        .kb-temuan .ket {font-size:0.9rem; color:#4A423B;}
        .kb-temuan p {margin:0.5rem 0 0 0; color:#2E2823;}
        .kb-catatan {font-size:0.85rem; color:#6B625A;}
        </style>
        """
    )


def judul_halaman(eyebrow: str, judul: str, lead: str | None = None):
    pasang_gaya()
    st.html(
        f'<div class="kb-eyebrow">{eyebrow}</div><div class="kb-judul">{judul}</div>'
        + (f'<div class="kb-lead">{lead}</div>' if lead else "")
    )


def kartu(angka: str, label: str, sub: str = ""):
    st.html(
        f'<div class="kb-kartu"><div class="angka">{angka}</div>'
        f'<div class="label">{label}</div>' + (f'<div class="sub">{sub}</div>' if sub else "") + "</div>"
    )


def catatan_data():
    st.caption(
        "Sumber: BPS Kota Semarang (sumber asli Damkar Kota Semarang). Penduduk hanya tersedia untuk 2025, "
        "jadi angka per 100 ribu penduduk 2021–2024 adalah perkiraan."
    )

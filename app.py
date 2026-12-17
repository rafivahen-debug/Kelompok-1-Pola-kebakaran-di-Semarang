"""Dashboard Pola Kebakaran Kota Semarang 2021-2025 (Lab Sains Data).

Data: data/processed/*.csv (diolah Rafi), interpretasi: analysis/interpretasi.md (Fandi).
Jalankan lokal: streamlit run app.py
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

BASE = Path(__file__).parent
DATA_KEC = BASE / "data" / "processed" / "kebakaran_kecamatan.csv"
DATA_KOTA = BASE / "data" / "processed" / "ringkasan_kota.csv"
INTERPRETASI = BASE / "analysis" / "interpretasi.md"
REPO_URL = "https://github.com/rafivahen-debug/Pola-kebakaran-di-Semarang"

WARNA_UTAMA = "#C0392B"
WARNA_CEPAT = "#2E86AB"
WARNA_LAMBAT = "#E67E22"

st.set_page_config(
    page_title="Pola Kebakaran Kota Semarang 2021–2025",
    page_icon="🔥",
    layout="wide",
)


@st.cache_data
def muat_data():
    kec = pd.read_csv(DATA_KEC)
    kota = pd.read_csv(DATA_KOTA)
    return kec, kota


def fmt_int(x):
    """Format angka bulat gaya Indonesia (titik sebagai pemisah ribuan)."""
    return f"{int(x):,}".replace(",", ".")


def fmt_dec(x, d=1):
    """Format desimal gaya Indonesia (koma desimal)."""
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


kec, kota = muat_data()
semua_tahun = sorted(kec["tahun"].unique())
semua_kec = sorted(kec["kecamatan"].unique())

# ---------------------------------------------------------------- Sidebar
st.sidebar.header("Filter")
tahun = st.sidebar.selectbox(
    "Tahun",
    semua_tahun,
    index=len(semua_tahun) - 1,
    help="Dipakai untuk kartu KPI, bar chart, dan scatter. Grafik tren, waktu tanggap, "
    "dan heatmap selalu menampilkan seluruh tahun.",
)
kec_pilih = st.sidebar.multiselect(
    "Kecamatan",
    semua_kec,
    default=semua_kec,
    help="Kosongkan/ubah untuk membandingkan sebagian kecamatan saja.",
)

st.title("🔥 Pola Kebakaran di Kota Semarang, 2021–2025")
st.caption("Proyek kelompok Lab Sains Data · Data: BPS Kota Semarang (sumber asli: Damkar Kota Semarang)")

if not kec_pilih:
    st.warning("Pilih minimal satu kecamatan di sidebar untuk menampilkan dashboard.")
    st.stop()

df = kec[kec["kecamatan"].isin(kec_pilih)]
df_tahun = df[df["tahun"] == tahun]
semua_dipilih = len(kec_pilih) == len(semua_kec)

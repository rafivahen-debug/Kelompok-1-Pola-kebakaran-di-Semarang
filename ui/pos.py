"""Data pos Damkar Kota Semarang dan jarak tiap kecamatan ke pos terdekat.

Daftar 7 pos mengikuti jawaban Damkar Kota Semarang di LaporGub Jateng (22 Juli 2025) dan LKJIP Damkar 2024.
Sumber koordinat tiap pos dicatat di kolom `sumber_koordinat` pada data/raw/pos_damkar.csv.
"""

import math

import numpy as np
import pandas as pd
import streamlit as st

from ui.umum import BASE, muat_peta

DATA_POS = BASE / "data" / "raw" / "pos_damkar.csv"


@st.cache_data
def muat_pos() -> pd.DataFrame:
    pos = pd.read_csv(DATA_POS)
    pos["wilayah"] = pos["wilayah_layanan"].str.split("; ")
    pos["nama_lain"] = pos["nama_lain"].fillna("")
    pos["link_peta"] = [
        f"https://www.google.com/maps/search/?api=1&query={la:.6f},{lo:.6f}" for la, lo in zip(pos["lat"], pos["lon"])
    ]
    return pos


def _haversine_km(lat1, lon1, lat2, lon2) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dlat, dlon = p2 - p1, math.radians(lon2 - lon1)
    h = math.sin(dlat / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlon / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))


@st.cache_data
def jarak_kecamatan() -> pd.DataFrame:
    """Jarak garis lurus dari titik tengah kecamatan ke pos terdekat, plus pos yang melayani kecamatan itu."""
    pos = muat_pos()
    baris = []
    for f in muat_peta()["features"]:
        p = f["properties"]
        nama, lat, lon = p["kecamatan"], p["lat_label"], p["lon_label"]
        jarak = sorted((_haversine_km(lat, lon, r.lat, r.lon), r.pos) for r in pos.itertuples())
        melayani = [r.pos for r in pos.itertuples() if nama in r.wilayah]
        baris.append({
            "kecamatan": nama,
            "pos_terdekat": jarak[0][1],
            "jarak_pos_terdekat_km": round(jarak[0][0], 2),
            "punya_pos_sendiri": bool((pos["kecamatan_lokasi"] == nama).any()),
            "dilayani_oleh": "; ".join(melayani),
        })
    return pd.DataFrame(baris).sort_values("kecamatan").reset_index(drop=True)


@st.cache_data
def uji_permutasi(x: tuple, y: tuple, n: int = 20000, seed: int = 7) -> tuple[float, float]:
    """Korelasi Pearson dan nilai p dua sisi dari uji permutasi (tanpa scipy)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    r = float(np.corrcoef(x, y)[0, 1])
    rng = np.random.default_rng(seed)
    acak = np.array([np.corrcoef(x, rng.permutation(y))[0, 1] for _ in range(n)])
    return r, float((np.abs(acak) >= abs(r) - 1e-12).mean())

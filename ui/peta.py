"""Peta choropleth kecamatan yang digambar sebagai poligon Plotly biasa.

Sengaja tidak memakai Plotly Geo / peta dasar online supaya peta tetap tampil tanpa
mengunduh apa pun dari internet (aman di jaringan kampus atau saat presentasi).
"""

import math

import pandas as pd
import plotly.graph_objects as go
from plotly.colors import sample_colorscale

from ui.umum import SKALA_BEDA, SKALA_MERAH, fmt_dec, fmt_int, fmt_tanda, muat_peta


def _bentuk():
    """{kecamatan: (xs, ys)} dengan None sebagai pemisah antar poligon, dan titik label."""
    hasil, label = {}, {}
    for f in muat_peta()["features"]:
        g = f["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        xs, ys = [], []
        for poly in polys:
            for ring in poly:
                xs += [c[0] for c in ring] + [None]
                ys += [c[1] for c in ring] + [None]
        nama = f["properties"]["kecamatan"]
        hasil[nama] = (xs, ys)
        label[nama] = (f["properties"]["lon_label"], f["properties"]["lat_label"])
    return hasil, label


# Kecamatan kecil di pusat kota: label dua baris supaya tidak bertumpuk
LABEL_PENDEK = {
    "Semarang Tengah": "Smg.<br>Tengah", "Semarang Timur": "Smg.<br>Timur", "Semarang Selatan": "Smg. Selatan",
    "Semarang Utara": "Smg. Utara", "Semarang Barat": "Smg. Barat", "Gayamsari": "Gayam-<br>sari",
    "Candisari": "Candisari", "Gajah Mungkur": "Gajah<br>Mungkur",
}


def _teks_hover(r) -> str:
    t = (
        f"<b>{r['kecamatan']}</b> · {int(r['tahun'])}<br>"
        f"Jumlah kebakaran: {fmt_int(r['jumlah_kebakaran'])}<br>"
        f"Per 100 ribu penduduk: {fmt_dec(r['kebakaran_per_100rb_penduduk'], 2)}<br>"
    )
    if int(r["tahun"]) > 2021:
        t += f"Perubahan dari tahun sebelumnya: {fmt_tanda(r['perubahan_jumlah'])}<br>"
    return t + f"Peringkat jumlah: {int(r['peringkat_jumlah'])} dari 16"


def _warna(nilai: float, kolom: str, rentang: tuple[float, float]) -> str:
    lo, hi = rentang
    t = 0.0 if hi == lo else min(max((nilai - lo) / (hi - lo), 0.0), 1.0)
    return sample_colorscale(SKALA_BEDA if kolom == "perubahan_jumlah" else SKALA_MERAH, [t])[0]


def gambar_peta(
    df: pd.DataFrame,
    kolom: str,
    label_ukuran: str,
    rentang: tuple[float, float],
    tampil_nama: bool = True,
    sorot: str | None = None,
    tinggi: int = 560,
    animasi: bool = False,
) -> go.Figure:
    """df: satu baris per kecamatan, atau per kecamatan-tahun bila animasi=True."""
    bentuk, label = _bentuk()
    urutan = sorted(bentuk)
    tahun_list = sorted(df["tahun"].unique())
    tahun_awal = tahun_list[-1] if not animasi else tahun_list[0]
    per_tahun = {t: df[df["tahun"] == t].set_index("kecamatan") for t in tahun_list}

    fig = go.Figure()
    d0 = per_tahun[tahun_awal]
    for nama in urutan:
        xs, ys = bentuk[nama]
        r = d0.loc[nama]
        fig.add_scatter(
            x=xs, y=ys, mode="lines", fill="toself", fillcolor=_warna(r[kolom], kolom, rentang),
            line=dict(color="#FFFFFF", width=1.2), hoveron="fills", hoverinfo="name",
            hoverlabel=dict(namelength=-1, bgcolor="white", font=dict(color="#1E1A17")),
            name=_teks_hover(r.to_dict() | {"kecamatan": nama}), showlegend=False,
        )
    if sorot:
        xs, ys = bentuk[sorot]
        fig.add_scatter(x=xs, y=ys, mode="lines", line=dict(color="#1E1A17", width=3),
                        hoverinfo="skip", showlegend=False)
    if tampil_nama:
        fig.add_scatter(
            x=[label[n][0] for n in urutan], y=[label[n][1] for n in urutan],
            text=[LABEL_PENDEK.get(n, n) for n in urutan], mode="text",
            textfont=dict(size=10, color="#1E1A17"), hoverinfo="skip", showlegend=False,
        )
    # skala warna (legenda) dari titik tak terlihat
    fig.add_scatter(
        x=[None], y=[None], mode="markers", hoverinfo="skip", showlegend=False,
        marker=dict(
            colorscale=SKALA_BEDA if kolom == "perubahan_jumlah" else SKALA_MERAH,
            cmin=rentang[0], cmax=rentang[1], color=[rentang[0]], showscale=True,
            colorbar=dict(title=dict(text=label_ukuran, font=dict(size=12), side="top"),
                          orientation="h", x=0.5, xanchor="center", y=-0.02, yanchor="top",
                          thickness=12, len=0.6, tickformat=",.0f"),
        ),
    )

    if animasi:
        fig.frames = [
            go.Frame(
                name=str(t),
                traces=list(range(len(urutan))),
                data=[
                    go.Scatter(
                        fillcolor=_warna(per_tahun[t].loc[n, kolom], kolom, rentang),
                        name=_teks_hover(per_tahun[t].loc[n].to_dict() | {"kecamatan": n}),
                    )
                    for n in urutan
                ],
            )
            for t in tahun_list
        ]
        langkah = [
            dict(method="animate", label=str(t),
                 args=[[str(t)], dict(mode="immediate", frame=dict(duration=0, redraw=True), transition=dict(duration=0))])
            for t in tahun_list
        ]
        fig.update_layout(
            updatemenus=[dict(
                type="buttons", direction="left", x=0, y=-0.16, xanchor="left", yanchor="top", showactive=False,
                buttons=[
                    dict(label="Putar", method="animate",
                         args=[None, dict(frame=dict(duration=1100, redraw=True), fromcurrent=True,
                                          transition=dict(duration=0))]),
                    dict(label="Jeda", method="animate",
                         args=[[None], dict(mode="immediate", frame=dict(duration=0, redraw=False))]),
                ],
            )],
            sliders=[dict(active=0, steps=langkah, x=0.18, len=0.8, y=-0.16, yanchor="top",
                          currentvalue=dict(prefix="Tahun: ", font=dict(size=14)))],
        )

    lat_tengah = sum(v[1] for v in label.values()) / len(label)
    fig.update_xaxes(visible=False, fixedrange=True)
    fig.update_yaxes(visible=False, fixedrange=True, scaleanchor="x",
                     scaleratio=1 / math.cos(math.radians(abs(lat_tengah))))
    fig.update_layout(height=tinggi, margin=dict(t=10, b=140 if animasi else 70, l=0, r=0),
                      hoverlabel=dict(align="left"))
    return fig

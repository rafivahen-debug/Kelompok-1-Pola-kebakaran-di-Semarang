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
        label[nama] = LABEL_GESER.get(nama, (f["properties"]["lon_label"], f["properties"]["lat_label"]))
    return hasil, label


# Label yang digeser (masih di dalam kecamatannya) supaya tidak menempel pada titik Pos Barito
LABEL_GESER = {"Semarang Timur": (110.43507, -6.97293), "Gayamsari": (110.44764, -6.99267)}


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


def _skala(kolom: str, skala_warna=None):
    return skala_warna or (SKALA_BEDA if kolom == "perubahan_jumlah" else SKALA_MERAH)


def _warna(nilai: float, kolom: str, rentang: tuple[float, float], skala_warna=None) -> str:
    lo, hi = rentang
    t = 0.0 if hi == lo else min(max((nilai - lo) / (hi - lo), 0.0), 1.0)
    return sample_colorscale(_skala(kolom, skala_warna), [t])[0]


def _gelap(warna: str) -> bool:
    """True bila warna isi cukup gelap sehingga label perlu putih."""
    if warna.startswith("#"):
        r, g, b = (int(warna[i:i + 2], 16) for i in (1, 3, 5))
    else:
        r, g, b = (float(v) for v in warna[warna.index("(") + 1:warna.index(")")].split(",")[:3])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b < 120


def _tambah_pos(fig: go.Figure, pos: pd.DataFrame, pos_aktif: str | None):
    """Titik pos Damkar: lingkaran gelap bertepi putih dengan cahaya jingga. Hover/klik memuat nama dan alamat."""
    teks = [
        f"<b>{r.pos}</b>" + (f" <span style='color:#8C8279'>({r.nama_lain})</span>" if r.nama_lain else "")
        + f"<br>{r.alamat}<br><span style='color:#8C8279'>Wilayah layanan:</span> {', '.join(r.wilayah)}"
        for r in pos.itertuples()
    ]
    aktif = [r.pos == pos_aktif for r in pos.itertuples()]
    fig.add_scatter(  # cahaya
        x=pos["lon"], y=pos["lat"], mode="markers", hoverinfo="skip", showlegend=False,
        marker=dict(size=[40 if a else 26 for a in aktif], color="rgba(226,88,43,0.28)", line=dict(width=0)),
    )
    fig.add_scatter(
        x=pos["lon"], y=pos["lat"], mode="markers", name="Pos Damkar", customdata=pos["pos"],
        hovertext=teks, hovertemplate="%{hovertext}<extra></extra>",
        hoverlabel=dict(bgcolor="#1E1A17", bordercolor="#E2582B", font=dict(color="#FFFFFF")),
        marker=dict(size=[19 if a else 13 for a in aktif], color=["#E2582B" if a else "#1E1A17" for a in aktif],
                    line=dict(color="#FFFFFF", width=2.5), symbol="circle"),
        selected=dict(marker=dict(opacity=1)), unselected=dict(marker=dict(opacity=1)),
        showlegend=False,
    )
    fig.add_scatter(x=[None], y=[None], mode="markers", name="Pos Damkar", hoverinfo="skip",
                    marker=dict(size=12, color="#1E1A17", line=dict(color="#FFFFFF", width=2)), showlegend=True)
    fig.update_layout(legend=dict(orientation="h", x=0.01, y=0.99, xanchor="left", yanchor="top",
                                  bgcolor="rgba(255,255,255,0.85)", bordercolor="#EADFD3", borderwidth=1,
                                  font=dict(size=12)))


def gambar_peta(
    df: pd.DataFrame,
    kolom: str,
    label_ukuran: str,
    rentang: tuple[float, float],
    tampil_nama: bool = True,
    sorot: str | None = None,
    tinggi: int = 560,
    animasi: bool = False,
    pos: pd.DataFrame | None = None,
    pos_aktif: str | None = None,
    skala_warna=None,
    teks_tambahan: dict | None = None,
) -> go.Figure:
    """df: satu baris per kecamatan, atau per kecamatan-tahun bila animasi=True.

    sorot: satu nama atau daftar kecamatan yang diberi garis tebal.
    pos: tabel pos Damkar (ui.pos.muat_pos) untuk digambar sebagai titik; pos_aktif diberi tanda lebih besar.
    """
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
            x=xs, y=ys, mode="lines", fill="toself", fillcolor=_warna(r[kolom], kolom, rentang, skala_warna),
            line=dict(color="#FFFFFF", width=1.2), hoveron="fills", hoverinfo="name",
            hoverlabel=dict(namelength=-1, bgcolor="white", font=dict(color="#1E1A17")),
            name=_teks_hover(r.to_dict() | {"kecamatan": nama}) + (teks_tambahan or {}).get(nama, ""), showlegend=False,
        )
    for nama_sorot in ([sorot] if isinstance(sorot, str) else sorot or []):
        xs, ys = bentuk[nama_sorot]
        fig.add_scatter(x=xs, y=ys, mode="lines", line=dict(color="#1E1A17", width=3),
                        hoverinfo="skip", showlegend=False)
    if tampil_nama:
        warna_teks = [
            "#FFFFFF" if _gelap(_warna(d0.loc[n, kolom], kolom, rentang, skala_warna)) else "#1E1A17" for n in urutan
        ]
        fig.add_scatter(
            x=[label[n][0] for n in urutan], y=[label[n][1] for n in urutan],
            text=[LABEL_PENDEK.get(n, n) for n in urutan], mode="text",
            textfont=dict(size=10, color=warna_teks), hoverinfo="skip", showlegend=False,
        )
    if pos is not None and len(pos):
        _tambah_pos(fig, pos, pos_aktif)
    # skala warna (legenda) dari titik tak terlihat
    fig.add_scatter(
        x=[None], y=[None], mode="markers", hoverinfo="skip", showlegend=False,
        marker=dict(
            colorscale=_skala(kolom, skala_warna),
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
                        fillcolor=_warna(per_tahun[t].loc[n, kolom], kolom, rentang, skala_warna),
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

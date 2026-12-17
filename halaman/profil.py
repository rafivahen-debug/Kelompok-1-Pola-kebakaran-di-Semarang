"""Halaman Profil Kecamatan: ringkasan satu kecamatan dibanding seluruh kota."""

import plotly.graph_objects as go
import streamlit as st

from ui.peta import gambar_peta
from ui.umum import (
    ABU, BIRU, JINGGA, MERAH, catatan_data, fmt_dec, fmt_int, fmt_tanda, judul_halaman, kartu, muat_data, persen,
)

kec, kota = muat_data()
semua_kec = sorted(kec["kecamatan"].unique())
semua_tahun = sorted(kec["tahun"].unique())

judul_halaman(
    "Profil kecamatan",
    "Bagaimana kondisi kebakaran di satu kecamatan?",
    "Pilih kecamatan untuk melihat jumlah kebakaran, peringkatnya di antara 16 kecamatan, "
    "perbandingan dengan rata-rata kota, dan waktu tanggapnya.",
)

awal = st.session_state.get("profil_kecamatan", "Tembalang")
p1, p2 = st.columns([2, 1])
nama = p1.selectbox("Kecamatan", semua_kec, index=semua_kec.index(awal) if awal in semua_kec else 0)
st.session_state["profil_kecamatan"] = nama
tahun = p2.selectbox("Tahun", semua_tahun, index=len(semua_tahun) - 1)

d = kec[kec["kecamatan"] == nama].sort_values("tahun")
r = d[d["tahun"] == tahun].iloc[0]
lima = d["jumlah_kebakaran"].sum()
lambat_lima = d["tertangani_lebih_15_menit"].sum()

# ---- Kalimat ringkasan otomatis
arah = "di atas" if r["selisih_vs_kota_per_100rb"] > 0 else "di bawah" if r["selisih_vs_kota_per_100rb"] < 0 else "sama dengan"
kalimat = (
    f"Pada {tahun}, **{nama}** mencatat **{fmt_int(r['jumlah_kebakaran'])} kebakaran** "
    f"(peringkat {int(r['peringkat_jumlah'])} dari 16 kecamatan). Dihitung per 100 ribu penduduk, angkanya "
    f"**{fmt_dec(r['kebakaran_per_100rb_penduduk'], 2)}**, {arah} angka kota ({fmt_dec(r['kota_per_100rb'], 2)})"
)
if tahun > semua_tahun[0]:
    kalimat += f", dan {'naik' if r['perubahan_jumlah'] > 0 else 'turun' if r['perubahan_jumlah'] < 0 else 'tetap'}"
    kalimat += f" {fmt_int(abs(r['perubahan_jumlah']))} kejadian dari {tahun - 1}." if r["perubahan_jumlah"] else f" dibanding {tahun - 1}."
else:
    kalimat += "."
st.markdown(kalimat)

# ---- Kartu angka
c1, c2, c3, c4 = st.columns(4)
with c1:
    kartu(fmt_int(r["jumlah_kebakaran"]), f"Kebakaran {tahun}",
          f"{fmt_tanda(r['perubahan_jumlah'])} dari {tahun - 1}" if tahun > semua_tahun[0] else "Tahun pertama data")
with c2:
    kartu(f"{int(r['peringkat_jumlah'])} / 16", "Peringkat jumlah kejadian",
          f"Peringkat per 100 ribu penduduk: {int(r['peringkat_per_100rb'])} / 16")
with c3:
    kartu(fmt_dec(r["kebakaran_per_100rb_penduduk"], 2), "Per 100 ribu penduduk",
          f"{fmt_tanda(r['selisih_vs_kota_per_100rb'], 2)} dibanding kota ({fmt_dec(r['kota_per_100rb'], 2)})")
with c4:
    kartu(f"{fmt_dec(persen(r['tertangani_lebih_15_menit'], r['jumlah_kebakaran']))}%", "Tertangani > 15 menit",
          f"{fmt_int(r['tertangani_lebih_15_menit'])} dari {fmt_int(r['jumlah_kebakaran'])} kejadian")

st.write("")
kiri, kanan = st.columns([1.6, 1], gap="large")

with kiri:
    st.subheader("Tren dibanding seluruh kota")
    fig = go.Figure()
    fig.add_scatter(x=d["tahun"], y=d["kebakaran_per_100rb_penduduk"], mode="lines+markers", name=nama,
                    line=dict(color=MERAH, width=3), marker=dict(size=8),
                    hovertemplate="%{x}: %{y:.2f} per 100 ribu<extra>" + nama + "</extra>")
    fig.add_scatter(x=d["tahun"], y=d["kota_per_100rb"], mode="lines+markers", name="Seluruh kota",
                    line=dict(color=ABU, width=2, dash="dash"),
                    hovertemplate="%{x}: %{y:.2f} per 100 ribu<extra>Seluruh kota</extra>")
    fig.add_vline(x=tahun, line_dash="dot", line_color=ABU)
    fig.update_layout(height=340, xaxis=dict(dtick=1, title="Tahun"),
                      yaxis=dict(title="Kebakaran per 100 ribu penduduk", rangemode="tozero"))
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

    st.subheader("Waktu tanggap per tahun")
    fig_wt = go.Figure()
    fig_wt.add_bar(x=d["tahun"], y=d["tertangani_kurang_15_menit"], name="< 15 menit", marker_color=BIRU,
                   hovertemplate="%{x}: %{y} kejadian<extra>< 15 menit</extra>")
    fig_wt.add_bar(x=d["tahun"], y=d["tertangani_lebih_15_menit"], name="> 15 menit", marker_color=JINGGA,
                   hovertemplate="%{x}: %{y} kejadian<extra>> 15 menit</extra>")
    fig_wt.update_layout(barmode="stack", height=300, xaxis=dict(dtick=1, title="Tahun"),
                         yaxis=dict(title="Jumlah kebakaran"))
    st.plotly_chart(fig_wt, width="stretch", config={"displayModeBar": False})
    st.caption(
        f"Selama 2021–2025: {fmt_int(lima)} kebakaran, {fmt_int(lambat_lima)} di antaranya tertangani > 15 menit "
        f"({fmt_dec(persen(lambat_lima, lima))}%). Persentase dari kasus sedikit sangat sensitif."
    )

with kanan:
    st.subheader("Lokasi")
    data_tahun = kec[kec["tahun"] == tahun]
    st.plotly_chart(
        gambar_peta(data_tahun, "jumlah_kebakaran", "Jumlah kebakaran",
                    (0.0, float(kec["jumlah_kebakaran"].max())), tampil_nama=False, sorot=nama, tinggi=330),
        width="stretch", config={"displayModeBar": False},
    )
    st.subheader("Data wilayah (2025)")
    st.markdown(
        f"- Penduduk: **{fmt_int(r['jumlah_penduduk'])} jiwa**\n"
        f"- Luas: **{fmt_dec(r['luas_km2'], 2)} km²**\n"
        f"- Kepadatan: **{fmt_int(r['kepadatan_jiwa_per_km2'])} jiwa/km²**"
    )

with st.expander(f"Tabel data {nama} 2021–2025"):
    st.dataframe(
        d[["tahun", "jumlah_kebakaran", "perubahan_jumlah", "peringkat_jumlah", "kebakaran_per_100rb_penduduk",
           "peringkat_per_100rb", "tertangani_kurang_15_menit", "tertangani_lebih_15_menit", "persen_lebih_15_menit"]],
        hide_index=True, width="stretch",
        column_config={
            "tahun": st.column_config.NumberColumn("Tahun", format="%d"),
            "jumlah_kebakaran": "Jumlah", "perubahan_jumlah": "Perubahan", "peringkat_jumlah": "Peringkat",
            "kebakaran_per_100rb_penduduk": st.column_config.NumberColumn("Per 100 ribu", format="%.2f"),
            "peringkat_per_100rb": "Peringkat per 100 ribu", "tertangani_kurang_15_menit": "< 15 menit",
            "tertangani_lebih_15_menit": "> 15 menit",
            "persen_lebih_15_menit": st.column_config.NumberColumn("% > 15 menit", format="%.1f"),
        },
    )

catatan_data()

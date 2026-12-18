"""Halaman Pos Damkar: lokasi 7 pos, wilayah layanan, jarak tiap kecamatan ke pos terdekat, dan waktu tanggap."""

import html

import plotly.graph_objects as go
import streamlit as st

from ui.peta import gambar_peta
from ui.pos import jarak_kecamatan, muat_pos, uji_permutasi
from ui.umum import (
    BIRU, JINGGA, catatan_data, fmt_dec, fmt_int, ikon, judul_bagian, judul_halaman, kartu, muat_data, persen,
)

SKALA_JARAK = ["#F3F7F9", "#C9DEE8", "#8DB9CF", "#4F8CAB", "#2F6F8F", "#1C4A61"]



def posisi_label(xs, ys, teks, ukuran, lebar_px=700, tinggi_px=380):
    """Pilih posisi label tiap titik scatter (atas/bawah/kanan/kiri) supaya label tidak menimpa label atau titik lain.

    Perkiraan kasar dalam piksel: sumbu x 0..max(x)*1.08, sumbu y 0..max(y)*1.08, huruf ±6 px per karakter.
    """
    xs, ys, teks, ukuran = list(xs), list(ys), list(teks), list(ukuran)
    sx = lebar_px / (max(xs) * 1.08)
    sy = tinggi_px / (max(ys) * 1.08)
    px = [(x * sx, tinggi_px - y * sy) for x, y in zip(xs, ys)]

    def kotak(i, posisi):
        cx, cy = px[i]
        w, h, r = 6.0 * len(teks[i]), 13.0, ukuran[i] / 2 + 3
        geser = {
            "top center": (-w / 2, -r - h), "bottom center": (-w / 2, r), "middle right": (r, -h / 2),
            "middle left": (-r - w, -h / 2), "top right": (r * 0.7, -r * 0.7 - h), "top left": (-r * 0.7 - w, -r * 0.7 - h),
        }[posisi]
        return cx + geser[0], cy + geser[1], cx + geser[0] + w, cy + geser[1] + h

    def tumpang(a, b):
        return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(0.0, min(a[3], b[3]) - max(a[1], b[1]))

    titik = [(cx - u / 2, cy - u / 2, cx + u / 2, cy + u / 2) for (cx, cy), u in zip(px, ukuran)]
    pilihan, sudah = [None] * len(xs), []
    for i in sorted(range(len(xs)), key=lambda k: -ukuran[k]):
        terbaik = None
        for posisi in ["top center", "bottom center", "middle right", "middle left", "top right", "top left"]:
            k = kotak(i, posisi)
            skor = sum(tumpang(k, b) for b in sudah) + sum(tumpang(k, t) for j, t in enumerate(titik) if j != i)
            skor += 0 if 0 <= k[0] and k[2] <= lebar_px and k[1] >= -10 else 500  # jangan keluar grafik
            if terbaik is None or skor < terbaik[0] - 1e-9:
                terbaik = (skor, posisi, k)
        pilihan[i] = terbaik[1]
        sudah.append(terbaik[2])
    return pilihan


kec, kota = muat_data()
pos = muat_pos()
jarak = jarak_kecamatan()
nama_pos = list(pos["pos"])

# gabungkan jarak dengan data kebakaran 2021-2025
lima = kec.groupby("kecamatan", as_index=False).agg(
    jumlah=("jumlah_kebakaran", "sum"), lambat=("tertangani_lebih_15_menit", "sum"))
lima["persen_lambat"] = [persen(a, b) for a, b in zip(lima["lambat"], lima["jumlah"])]
gab = jarak.merge(lima, on="kecamatan")

judul_halaman(
    "Pos Damkar Kota Semarang",
    "Seberapa dekat pos pemadam dengan tiap kecamatan?",
    "Tujuh pos Damkar melayani 16 kecamatan. Klik titik pos di peta untuk melihat alamat dan wilayah layanannya.",
    ikon_nama="fire_truck",
)

tanpa_pos = int((~jarak["punya_pos_sendiri"]).sum())
terjauh = jarak.sort_values("jarak_pos_terdekat_km").iloc[-1]
with st.container(key="kpi_pos"):
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kartu(fmt_int(len(pos)), "Pos Damkar", "Termasuk Posko Induk di Jl. Madukoro", "merah", "fire_truck")
    with c2:
        kartu(f"{tanpa_pos} dari 16", "Kecamatan tanpa pos sendiri", "Dilayani pos di kecamatan tetangga", "jingga",
              "location_off")
    with c3:
        kartu(f"{fmt_dec(jarak['jarak_pos_terdekat_km'].mean())} km", "Rata-rata jarak ke pos terdekat",
              "Garis lurus dari titik tengah kecamatan", "biru", "straighten")
    with c4:
        kartu(f"{fmt_dec(terjauh['jarak_pos_terdekat_km'])} km", f"Terjauh: {terjauh['kecamatan']}",
              f"Pos terdekat: {terjauh['pos_terdekat']}", "arang", "distance")

st.write("")


def _pilih_dari_peta():
    ev = st.session_state.get("peta_pos_damkar")
    titik = (ev or {}).get("selection", {}).get("points", [])
    for t in titik:
        if t.get("customdata") in nama_pos:
            st.session_state["pos_dipilih"] = t["customdata"]
            return


if "pos_dipilih" not in st.session_state:
    st.session_state["pos_dipilih"] = nama_pos[0]

with st.container(border=True, key="panel_peta_pos"):
    kiri, kanan = st.columns([2.1, 1], gap="large")
    with kanan:
        pilih = st.selectbox("Pilih pos", nama_pos, key="pos_dipilih")
        r = pos.set_index("pos").loc[pilih]
        wil = "".join(f"<span>{html.escape(w)}</span>" for w in r["wilayah"])
        st.html(
            f'<div class="kb-pos aktif"><div class="nama"><span class="titik"></span>{html.escape(pilih)}</div>'
            + (f'<div class="alias">{html.escape(r["nama_lain"])}</div>' if r["nama_lain"] else "")
            + f'<div class="alamat">{ikon("location_on")} {html.escape(r["alamat"])}</div>'
            f'<div class="alias" style="margin-top:0.5rem">Wilayah layanan ({len(r["wilayah"])} kecamatan)</div>'
            f'<div class="wil">{wil}</div>'
            f'<div style="margin-top:0.7rem"><a href="{r["link_peta"]}" target="_blank">Buka di Google Maps ↗</a></div>'
            "</div>"
        )
        st.caption("Garis tebal di peta menandai kecamatan yang dilayani pos ini.")
    with kiri:
        data = kec[kec["tahun"] == kec["tahun"].max()].merge(jarak, on="kecamatan")
        tambahan = {
            k: f"<br><b>Pos terdekat:</b> {p} ({fmt_dec(j)} km)<br><b>Dilayani oleh:</b> {d}"
            for k, p, j, d in zip(jarak["kecamatan"], jarak["pos_terdekat"], jarak["jarak_pos_terdekat_km"],
                                  jarak["dilayani_oleh"].str.replace("; ", ", "))
        }
        fig = gambar_peta(
            data, "jarak_pos_terdekat_km", "Jarak ke pos terdekat (km)",
            (0.0, float(jarak["jarak_pos_terdekat_km"].max())), tampil_nama=True, sorot=list(r["wilayah"]),
            tinggi=600, pos=pos, pos_aktif=pilih, skala_warna=SKALA_JARAK, teks_tambahan=tambahan,
        )
        st.plotly_chart(fig, width="stretch", key="peta_pos_damkar", on_select=_pilih_dari_peta,
                        selection_mode="points", config={"displayModeBar": False, "scrollZoom": False})
        st.caption("Warna biru makin tua berarti titik tengah kecamatan makin jauh dari pos terdekat.")

# ---- Daftar semua pos
judul_bagian("Tujuh pos Damkar", "Sumber daftar: Damkar Kota Semarang")
kolom = st.columns(4)
for i, p in enumerate(pos.itertuples()):
    with kolom[i % 4]:
        st.html(
            f'<div class="kb-pos kisi{" aktif" if p.pos == pilih else ""}"><div class="nama"><span class="titik"></span>'
            f'{html.escape(p.pos)}</div><div class="alamat">{html.escape(p.alamat)}</div>'
            f'<div class="wil">{"".join(f"<span>{html.escape(w)}</span>" for w in p.wilayah)}</div>'
            f'<div style="margin-top:0.55rem"><a href="{p.link_peta}" target="_blank">Google Maps ↗</a></div></div>'
        )

# ---- Jarak vs waktu tanggap
judul_bagian("Apakah kecamatan yang jauh dari pos lebih lambat ditangani?", "2021–2025, 16 kecamatan")
r_val, p_val = uji_permutasi(tuple(gab["jarak_pos_terdekat_km"]), tuple(gab["persen_lambat"]))
with st.container(border=True, key="panel_jarak"):
    a, b = st.columns([1.7, 1], gap="large")
    with a:
        ukuran_titik = [8 + n / 8 for n in gab["jumlah"]]
        fig_s = go.Figure(go.Scatter(
            x=gab["jarak_pos_terdekat_km"], y=gab["persen_lambat"], mode="markers+text",
            text=gab["kecamatan"], textposition=posisi_label(gab["jarak_pos_terdekat_km"], gab["persen_lambat"],
                                                             gab["kecamatan"], ukuran_titik),
            textfont=dict(size=10, color="#5A5048"),
            marker=dict(size=ukuran_titik, color=[JINGGA if s else BIRU for s in ~gab["punya_pos_sendiri"]],
                        line=dict(color="white", width=1.5), opacity=0.9),
            customdata=gab[["jumlah", "lambat", "pos_terdekat"]],
            hovertemplate="<b>%{text}</b><br>Jarak ke %{customdata[2]}: %{x:.1f} km<br>"
                          "Tertangani > 15 menit: %{y:.1f}% (%{customdata[1]} dari %{customdata[0]})<extra></extra>",
        ))
        fig_s.update_layout(height=420, xaxis=dict(title="Jarak ke pos terdekat (km)", rangemode="tozero"),
                            yaxis=dict(title="% tertangani > 15 menit", rangemode="tozero"), showlegend=False)
        st.plotly_chart(fig_s, width="stretch", config={"displayModeBar": False})
        st.caption("Ukuran titik = jumlah kebakaran 2021–2025. Biru: ada pos di kecamatan itu. Jingga: tidak ada.")
    with b:
        st.metric("Korelasi jarak vs % > 15 menit", f"r = {fmt_dec(r_val, 2)}",
                  f"p = {fmt_dec(p_val, 2)} (uji permutasi)", delta_color="off", delta_arrow="off")
        punya = gab[gab["punya_pos_sendiri"]]
        tidak = gab[~gab["punya_pos_sendiri"]]
        pct_punya = persen(punya["lambat"].sum(), punya["jumlah"].sum())
        pct_tidak = persen(tidak["lambat"].sum(), tidak["jumlah"].sum())
        st.markdown(
            f"Kecamatan yang **punya pos sendiri**: {fmt_dec(pct_punya)}% kebakaran tertangani lebih dari 15 menit. "
            f"Kecamatan **tanpa pos**: {fmt_dec(pct_tidak)}%.\n\n"
            f"Selisihnya kecil. Korelasinya positif (makin jauh, sedikit makin lambat), tetapi **lemah dan tidak "
            f"signifikan** (p = {fmt_dec(p_val, 2)}). Dengan hanya 16 kecamatan, jarak garis lurus bukan "
            "satu-satunya faktor: kemacetan, akses jalan, dan pos mana yang berangkat lebih dulu juga berpengaruh."
        )

with st.expander("Tabel jarak tiap kecamatan"):
    st.dataframe(
        gab[["kecamatan", "pos_terdekat", "jarak_pos_terdekat_km", "dilayani_oleh", "jumlah", "lambat", "persen_lambat"]]
        .sort_values("jarak_pos_terdekat_km"),
        hide_index=True, width="stretch",
        column_config={
            "kecamatan": "Kecamatan", "pos_terdekat": "Pos terdekat",
            "jarak_pos_terdekat_km": st.column_config.NumberColumn("Jarak (km)", format="%.2f"),
            "dilayani_oleh": "Dilayani oleh (menurut Damkar)", "jumlah": "Kebakaran 2021–2025",
            "lambat": "> 15 menit", "persen_lambat": st.column_config.NumberColumn("% > 15 menit", format="%.1f"),
        },
    )

st.caption(
    "Daftar pos dan wilayah layanan: jawaban Damkar Kota Semarang di LaporGub Jateng (22 Juli 2025) dan LKJIP "
    "Damkar 2024. Koordinat: peta di situs resmi Damkar, OpenStreetMap (© kontributor OpenStreetMap, ODbL), dan "
    "listing Google Maps untuk Pos Barito dan Pos Genuk. Jarak adalah garis lurus dari titik tengah kecamatan, "
    "bukan jarak tempuh jalan."
)
catatan_data()

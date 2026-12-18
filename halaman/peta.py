"""Halaman Peta Kecamatan: choropleth 16 kecamatan per tahun, peringkat, dan animasi 2021-2025."""

import html

import plotly.graph_objects as go
import streamlit as st

from ui.peta import gambar_peta
from ui.pos import muat_pos
from ui.umum import (
    ABU, BIRU, MERAH, UKURAN, catatan_data, fmt_dec, fmt_int, ikon, judul_bagian, judul_halaman, kartu, muat_data,
)

kec, kota = muat_data()
semua_tahun = sorted(kec["tahun"].unique())

judul_halaman(
    "Peta kecamatan",
    "Di kecamatan mana kebakaran paling sering terjadi?",
    "Warna menunjukkan banyaknya kebakaran di tiap kecamatan. Geser tahun untuk melihat titik panas berpindah. "
    "Titik hitam adalah pos Damkar; klik untuk melihat alamatnya. Peta menunjukkan wilayah kecamatan, bukan lokasi kejadian.",
    ikon_nama="map",
)
pos = muat_pos()

k1, k2 = st.columns([3, 2], gap="large")
pilihan = k1.segmented_control("Ukuran", list(UKURAN), default="Jumlah kejadian", key="peta_ukuran")
pilihan = pilihan or "Jumlah kejadian"
tahun = k2.select_slider("Tahun", options=semua_tahun, value=semua_tahun[-1], key="peta_tahun")
t1, t2, _ = st.columns([1.3, 1.3, 4])
tampil_nama = t1.toggle("Nama kecamatan", value=True)
tampil_pos = t2.toggle("Pos Damkar", value=True)

kolom, label, satuan = UKURAN[pilihan]
if kolom == "perubahan_jumlah":
    batas = float(kec.loc[kec["tahun"] > semua_tahun[0], kolom].abs().max())
    rentang = (-batas, batas)
else:
    rentang = (0.0, float(kec[kolom].max()))  # skala tetap untuk semua tahun supaya bisa dibandingkan

data_tahun = kec[kec["tahun"] == tahun]

panel = st.container(border=True, key="panel_peta")
kiri, kanan = panel.columns([3, 1.25], gap="large")
with kiri:
    if kolom == "perubahan_jumlah" and tahun == semua_tahun[0]:
        st.info("Perubahan tidak tersedia untuk 2021 karena tidak ada tahun pembanding. Pilih tahun 2022–2025.")
    pos_klik = st.session_state.get("pos_klik_peta")
    ev = st.plotly_chart(
        gambar_peta(data_tahun, kolom, label, rentang, tampil_nama=tampil_nama,
                    pos=pos if tampil_pos else None, pos_aktif=pos_klik),
        width="stretch", key="peta_utama", on_select="rerun", selection_mode="points",
        config={"displayModeBar": False, "scrollZoom": False},
    )
    dipilih = [t.get("customdata") for t in ev.selection.points if t.get("customdata") in set(pos["pos"])]
    if dipilih and dipilih[0] != pos_klik:
        st.session_state["pos_klik_peta"] = dipilih[0]
        st.rerun()
    if tampil_pos and pos_klik:
        r = pos.set_index("pos").loc[pos_klik]
        st.html(
            f'<div class="kb-pos aktif"><div class="nama"><span class="titik"></span>{html.escape(pos_klik)}'
            + (f' <span class="alias">· {html.escape(r["nama_lain"])}</span>' if r["nama_lain"] else "")
            + f'</div><div class="alamat">{ikon("location_on")} {html.escape(r["alamat"])}</div>'
            f'<div class="wil">{"".join(f"<span>{html.escape(w)}</span>" for w in r["wilayah"])}</div>'
            f'<div style="margin-top:0.5rem"><a href="{r["link_peta"]}" target="_blank">Buka di Google Maps ↗</a></div></div>'
        )
    st.caption(
        "Skala warna sama untuk semua tahun, jadi warna antar tahun bisa dibandingkan langsung. "
        "Arahkan kursor ke kecamatan untuk melihat angkanya; klik titik pos untuk melihat alamat dan wilayah layanannya."
    )
    st.page_link("halaman/pos_damkar.py", label="Analisis jarak ke pos Damkar", icon=":material/fire_truck:")

with kanan:
    st.markdown(f"**Peringkat {tahun}** · {label.lower()}")
    urut = data_tahun.sort_values(kolom, ascending=True)
    if kolom == "kebakaran_per_100rb_penduduk":
        teks = urut[kolom].map(lambda v: fmt_dec(v, 2))
    elif kolom == "perubahan_jumlah":
        teks = urut[kolom].map(lambda v: ("+" if v > 0 else "−" if v < 0 else "") + fmt_int(abs(v)))
    else:
        teks = urut[kolom].map(fmt_int)
    warna = [MERAH if v > 0 else BIRU if v < 0 else ABU for v in urut[kolom]] if kolom == "perubahan_jumlah" else MERAH
    fig_rank = go.Figure(go.Bar(
        x=urut[kolom], y=urut["kecamatan"], orientation="h", marker_color=warna, text=teks,
        textposition="outside", cliponaxis=False, hovertemplate="%{y}: %{text}<extra></extra>",
    ))
    fig_rank.update_layout(height=560, margin=dict(t=5, b=5, l=5, r=45), xaxis=dict(visible=False),
                           yaxis=dict(tickfont=dict(size=12)), bargap=0.25)
    st.plotly_chart(fig_rank, width="stretch", config={"displayModeBar": False})

# ---- Ringkasan singkat tahun terpilih
judul_bagian(f"Ringkasan {tahun}")
tertinggi = data_tahun.sort_values("jumlah_kebakaran", ascending=False).iloc[0]
tertinggi_kapita = data_tahun.sort_values("kebakaran_per_100rb_penduduk", ascending=False).iloc[0]
total = int(data_tahun["jumlah_kebakaran"].sum())
with st.container(key="kpi_peta"):
    r1, r2, r3 = st.columns(3)
    with r1:
        kartu(fmt_int(total), f"Total kebakaran {tahun}", "16 kecamatan", "merah", "local_fire_department")
    with r2:
        kartu(tertinggi["kecamatan"], "Kejadian terbanyak", f"{fmt_int(tertinggi['jumlah_kebakaran'])} kejadian",
              "jingga", "leaderboard")
    with r3:
        kartu(tertinggi_kapita["kecamatan"], "Tertinggi per 100 ribu penduduk",
              f"{fmt_dec(tertinggi_kapita['kebakaran_per_100rb_penduduk'], 2)} per 100 ribu penduduk", "biru", "groups")

# ---- Buka profil kecamatan
b1, b2 = st.columns([2, 1], vertical_alignment="bottom")
pilih_kec = b1.selectbox("Lihat profil lengkap kecamatan", sorted(kec["kecamatan"].unique()),
                         index=sorted(kec["kecamatan"].unique()).index(tertinggi["kecamatan"]))
if b2.button("Buka profil", icon=":material/arrow_forward:", width="stretch"):
    st.session_state["profil_kecamatan"] = pilih_kec
    st.switch_page("halaman/profil.py")

# ---- Animasi
with st.expander("Putar animasi perubahan 2021–2025"):
    kolom_anim = kolom if kolom != "perubahan_jumlah" else "jumlah_kebakaran"
    label_anim = label if kolom != "perubahan_jumlah" else "Jumlah kebakaran"
    fig_anim = gambar_peta(kec.sort_values("tahun"), kolom_anim, label_anim, (0.0, float(kec[kolom_anim].max())),
                           tampil_nama=True, animasi=True, tinggi=560)
    st.plotly_chart(fig_anim, width="stretch", config={"displayModeBar": False})
    st.caption("Tekan Putar untuk melihat perubahan tiap tahun dengan skala warna yang sama.")

catatan_data()

"""Beranda: ringkasan dan 4 temuan utama (angka dihitung langsung dari data/processed/).

Temuan diringkas dari analysis/interpretasi.md (Fandi). Nilai korelasi dihitung ulang dari data;
nilai p mengutip hasil uji di notebook analisis.
"""

import plotly.graph_objects as go
import streamlit as st
from plotly.colors import sample_colorscale

from ui.peta import gambar_peta
from ui.pos import jarak_kecamatan, muat_pos
from ui.umum import (
    AKSEN, catatan_data, fmt_dec, fmt_int, hero, judul_bagian, kartu, muat_data, persen, siluet_svg,
)

kec, kota = muat_data()
th = kota.set_index("tahun")
awal, akhir = int(kota["tahun"].min()), int(kota["tahun"].max())
puncak = int(kota.loc[kota["jumlah_kebakaran"].idxmax(), "tahun"])
total = int(kota["jumlah_kebakaran"].sum())

agregat = kec.groupby("kecamatan").agg(
    total=("jumlah_kebakaran", "sum"),
    rata_per_100rb=("kebakaran_per_100rb_penduduk", "mean"),
    kepadatan=("kepadatan_jiwa_per_km2", "first"),
)
terbanyak = agregat["total"].idxmax()
tertinggi_kapita = agregat["rata_per_100rb"].idxmax()
r_kepadatan = agregat["kepadatan"].corr(agregat["rata_per_100rb"])

pct_awal = persen(th.loc[awal, "tertangani_lebih_15_menit"], th.loc[awal, "jumlah_kebakaran"])
pct_akhir = persen(th.loc[akhir, "tertangani_lebih_15_menit"], th.loc[akhir, "jumlah_kebakaran"])
ubah_akhir = persen(th.loc[akhir, "jumlah_kebakaran"] - th.loc[akhir - 1, "jumlah_kebakaran"],
                    th.loc[akhir - 1, "jumlah_kebakaran"])

pos = muat_pos()
jarak = jarak_kecamatan()

# Siluet kota di hero: warna bara mengikuti kebakaran per 100 ribu penduduk 2025, titik = pos Damkar
data_akhir = kec[kec["tahun"] == akhir].set_index("kecamatan")["kebakaran_per_100rb_penduduk"]
skala_hero = ["rgba(255,255,255,0.05)", "rgba(255,170,110,0.30)", "rgba(255,120,70,0.55)", "rgba(255,90,50,0.80)"]
warna_hero = {k: sample_colorscale(skala_hero, [v / data_akhir.max()])[0] for k, v in data_akhir.items()}

hero(
    f"Lab Sains Data · Kota Semarang {awal}–{akhir}",
    "Pola Kebakaran di", "Kota Semarang",
    f"Dalam lima tahun tercatat {fmt_int(total)} kebakaran di 16 kecamatan. Dashboard ini menunjukkan kapan "
    "kebakaran melonjak, di kecamatan mana paling sering terjadi, seberapa cepat penanganannya, dan seberapa "
    "dekat pos Damkar.",
    [(fmt_int(total), f"kebakaran {awal}–{akhir}"), ("16", "kecamatan"), (fmt_int(len(pos)), "pos Damkar"),
     (f"{fmt_dec(pct_akhir)}%", f"tertangani > 15 menit ({akhir})")],
    seni=siluet_svg(warna_hero, list(zip(pos["lon"], pos["lat"])), garis="rgba(255,200,170,0.7)"),
)

st.write("")
with st.container(key="kpi_beranda"):
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kartu(fmt_int(th.loc[puncak, "jumlah_kebakaran"]), f"Puncak pada {puncak}",
              f"{fmt_dec(th.loc[puncak, 'jumlah_kebakaran'] / th.loc[puncak - 1, 'jumlah_kebakaran'])}× lipat "
              f"{puncak - 1} ({fmt_int(th.loc[puncak - 1, 'jumlah_kebakaran'])})", "merah", "trending_up")
    with c2:
        kartu(fmt_int(th.loc[akhir, "jumlah_kebakaran"]), f"Kebakaran {akhir}",
              f"{fmt_dec(ubah_akhir)}% dibanding {akhir - 1}".replace("-", "−"), "jingga", "local_fire_department")
    with c3:
        kartu(f"{fmt_dec(pct_akhir)}%", f"Tertangani > 15 menit ({akhir})", f"Turun dari {fmt_dec(pct_awal)}% pada {awal}",
              "biru", "timer")
    with c4:
        kartu(f"{int((~jarak['punya_pos_sendiri']).sum())} dari 16", "Kecamatan tanpa pos Damkar sendiri",
              f"Terjauh dari pos: {jarak.sort_values('jarak_pos_terdekat_km').iloc[-1]['kecamatan']} "
              f"({fmt_dec(jarak['jarak_pos_terdekat_km'].max())} km)", "arang", "fire_truck")

st.write("")
kiri, kanan = st.columns([1.15, 1], gap="large")

with kanan:
    with st.container(border=True, key="panel_beranda_peta"):
        judul_bagian(f"Per 100 ribu penduduk, {akhir}")
        df_akhir = kec[kec["tahun"] == akhir]
        st.plotly_chart(
            gambar_peta(df_akhir, "kebakaran_per_100rb_penduduk", "Per 100 ribu penduduk",
                        (0.0, float(df_akhir["kebakaran_per_100rb_penduduk"].max())), tampil_nama=False, tinggi=470,
                        pos=pos),
            width="stretch", config={"displayModeBar": False},
        )
        st.page_link("halaman/peta.py", label="Buka peta interaktif", icon=":material/map:")
        st.page_link("halaman/pos_damkar.py", label="Lihat pos Damkar dan jaraknya", icon=":material/fire_truck:")

    with st.container(border=True, key="panel_beranda_tren"):
        judul_bagian("Kebakaran per tahun")
        warna_bar = ["#B4321F" if t == puncak else "#E8A598" for t in kota["tahun"]]
        fig_th = go.Figure(go.Bar(
            x=kota["tahun"], y=kota["jumlah_kebakaran"], marker=dict(color=warna_bar, cornerradius=8),
            text=[fmt_int(v) for v in kota["jumlah_kebakaran"]], textposition="outside", cliponaxis=False,
            hovertemplate="%{x}: %{y} kebakaran<extra></extra>",
        ))
        fig_th.update_layout(height=250, margin=dict(t=25, b=5, l=5, r=5), xaxis=dict(dtick=1),
                             yaxis=dict(visible=False), bargap=0.35)
        st.plotly_chart(fig_th, width="stretch", config={"displayModeBar": False})
        st.caption(f"Batang merah tua = tahun puncak ({puncak}).")

with kiri:
    judul_bagian("Empat temuan utama")
    urutan_aksen = ["merah", "jingga", "biru", "arang"]

    def temuan(no, judul, angka, ket, isi, halaman, label_link):
        warna, muda = AKSEN[urutan_aksen[(no - 1) % 4]]
        st.html(
            f'<div class="kb-temuan" style="--aksen:{warna}; --muda:{muda}"><div class="nomor">0{no}</div>'
            f'<div class="no">Temuan {no}</div><h4>{judul}</h4>'
            f'<span class="besar">{angka}</span> <span class="ket">{ket}</span><p>{isi}</p></div>'
        )
        st.page_link(halaman, label=label_link, icon=":material/arrow_forward:")

    temuan(
        1, f"Lonjakan tajam pada {puncak}", fmt_int(th.loc[puncak, "jumlah_kebakaran"]), f"kebakaran pada {puncak}",
        f"Naik dari {fmt_int(th.loc[puncak - 1, 'jumlah_kebakaran'])} pada {puncak - 1}, lalu turun menjadi "
        f"{fmt_int(th.loc[akhir, 'jumlah_kebakaran'])} pada {akhir}. Menurut Damkar di media, banyak kebakaran "
        "2023 terjadi di ilalang dan lahan kosong saat kemarau; data BPS sendiri tidak mencatat jenis objek. "
        f"Catatan: angka {awal}–{puncak - 1} jauh lebih rendah dan mungkin dipengaruhi perbedaan cara pencatatan, "
        "jadi besarnya lonjakan perlu dibaca hati-hati.",
        "halaman/tren.py", "Lihat tren tahunan",
    )
    temuan(
        2, "Titik panas berbeda bila dihitung per penduduk", fmt_int(agregat.loc[terbanyak, "total"]),
        f"kebakaran di {terbanyak} ({awal}–{akhir})",
        f"{terbanyak} paling banyak secara jumlah, tetapi rata-rata tertinggi per 100 ribu penduduk ada di "
        f"{tertinggi_kapita} ({fmt_dec(agregat.loc[tertinggi_kapita, 'rata_per_100rb'], 2)}). Prioritas "
        "penanganan bisa berbeda tergantung ukuran yang dipakai.",
        "halaman/peta.py", "Bandingkan di peta",
    )
    temuan(
        3, "Penanganan makin cepat", f"{fmt_dec(pct_akhir)}%", f"tertangani lebih dari 15 menit ({akhir})",
        f"Turun dari {fmt_dec(pct_awal)}% pada {awal}. Pada {akhir} hanya "
        f"{fmt_int(th.loc[akhir, 'tertangani_lebih_15_menit'])} dari {fmt_int(th.loc[akhir, 'jumlah_kebakaran'])} "
        "kejadian yang lebih dari 15 menit, jadi persentasenya sensitif terhadap tambahan satu-dua kasus.",
        "halaman/tren.py", "Lihat waktu tanggap",
    )
    temuan(
        4, "Kepadatan bukan penjelas utama", f"r = {fmt_dec(r_kepadatan, 2)}",
        "korelasi kepadatan vs kebakaran per 100 ribu",
        "Hubungannya lemah dan tidak signifikan secara statistik (p = 0,46, uji di notebook analisis). "
        "Kecamatan padat seperti Semarang Timur tinggi, tetapi Gayamsari yang juga padat justru di bawah "
        "rata-rata kota.",
        "halaman/metodologi.py", "Baca interpretasi lengkap",
    )

judul_bagian("Jelajahi")
with st.container(border=True, key="panel_jelajahi"):
    n1, n2, n3, n4, n5 = st.columns(5)
    n1.page_link("halaman/peta.py", label="Peta", icon=":material/map:")
    n2.page_link("halaman/pos_damkar.py", label="Pos Damkar", icon=":material/fire_truck:")
    n3.page_link("halaman/profil.py", label="Profil", icon=":material/location_city:")
    n4.page_link("halaman/tren.py", label="Tren", icon=":material/monitoring:")
    n5.page_link("halaman/metodologi.py", label="Interpretasi", icon=":material/menu_book:")
catatan_data()

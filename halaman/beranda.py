"""Beranda: ringkasan dan 4 temuan utama (angka dihitung langsung dari data/processed/).

Temuan diringkas dari analysis/interpretasi.md (Fandi). Nilai korelasi dihitung ulang dari data;
nilai p mengutip hasil uji di notebook analisis.
"""

import streamlit as st

from ui.peta import gambar_peta
from ui.umum import catatan_data, fmt_dec, fmt_int, judul_halaman, kartu, muat_data, persen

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

judul_halaman(
    f"Lab Sains Data · Kota Semarang {awal}–{akhir}",
    "Pola Kebakaran di Kota Semarang",
    f"Dalam lima tahun tercatat {fmt_int(total)} kebakaran di 16 kecamatan. Dashboard ini menunjukkan "
    "kapan kebakaran melonjak, di kecamatan mana paling sering terjadi, dan seberapa cepat penanganannya.",
)

c1, c2, c3, c4 = st.columns(4)
with c1:
    kartu(fmt_int(total), f"Kebakaran {awal}–{akhir}", "Data BPS Kota Semarang, sumber asli Damkar")
with c2:
    kartu(fmt_int(th.loc[puncak, "jumlah_kebakaran"]), f"Puncak pada {puncak}",
          f"{fmt_dec(th.loc[puncak, 'jumlah_kebakaran'] / th.loc[puncak - 1, 'jumlah_kebakaran'])}× lipat "
          f"{puncak - 1} ({fmt_int(th.loc[puncak - 1, 'jumlah_kebakaran'])})")
with c3:
    kartu(fmt_int(th.loc[akhir, "jumlah_kebakaran"]), f"Kebakaran {akhir}",
          f"{fmt_dec(ubah_akhir)}% dibanding {akhir - 1}".replace("-", "−"))
with c4:
    kartu(f"{fmt_dec(pct_akhir)}%", f"Tertangani > 15 menit ({akhir})", f"Turun dari {fmt_dec(pct_awal)}% pada {awal}")

st.write("")
kiri, kanan = st.columns([1.15, 1], gap="large")

with kanan:
    st.markdown(f"**Kebakaran per 100 ribu penduduk, {akhir}**")
    data_akhir = kec[kec["tahun"] == akhir]
    st.plotly_chart(
        gambar_peta(data_akhir, "kebakaran_per_100rb_penduduk", "Per 100 ribu penduduk",
                    (0.0, float(data_akhir["kebakaran_per_100rb_penduduk"].max())), tampil_nama=False, tinggi=470),
        width="stretch", config={"displayModeBar": False},
    )
    st.page_link("halaman/peta.py", label="Buka peta interaktif", icon=":material/map:")

with kiri:
    st.markdown("#### Empat temuan utama")

    def temuan(no, judul, angka, ket, isi, halaman, label_link):
        st.html(
            f'<div class="kb-temuan"><div class="no">Temuan {no}</div><h4>{judul}</h4>'
            f'<span class="besar">{angka}</span> <span class="ket">{ket}</span><p>{isi}</p></div>'
        )
        st.page_link(halaman, label=label_link, icon=":material/arrow_forward:")

    temuan(
        1, f"Lonjakan tajam pada {puncak}", fmt_int(th.loc[puncak, "jumlah_kebakaran"]), f"kebakaran pada {puncak}",
        f"Naik dari {fmt_int(th.loc[puncak - 1, 'jumlah_kebakaran'])} pada {puncak - 1}, lalu turun menjadi "
        f"{fmt_int(th.loc[akhir, 'jumlah_kebakaran'])} pada {akhir}. Menurut Damkar di media, banyak kebakaran "
        "2023 terjadi di ilalang dan lahan kosong saat kemarau; data BPS sendiri tidak mencatat jenis objek.",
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

st.divider()
st.markdown("#### Jelajahi")
n1, n2, n3, n4 = st.columns(4)
n1.page_link("halaman/peta.py", label="Peta kecamatan", icon=":material/map:")
n2.page_link("halaman/profil.py", label="Profil kecamatan", icon=":material/location_city:")
n3.page_link("halaman/tren.py", label="Tren & waktu tanggap", icon=":material/monitoring:")
n4.page_link("halaman/metodologi.py", label="Interpretasi & sumber", icon=":material/menu_book:")
catatan_data()

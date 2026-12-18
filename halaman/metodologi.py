"""Halaman Interpretasi & Sumber: interpretasi Fandi, sumber data, catatan, peta, dan unduhan data."""

import posixpath
import re

import streamlit as st

from ui.pos import DATA_POS
from ui.umum import BASE, DATA_KEC, DATA_KOTA, DATA_PETA, INTERPRETASI, REPO_URL, judul_halaman, muat_data

kec, kota = muat_data()


def perbaiki_tautan_relatif(teks: str) -> str:
    """Ubah tautan relatif di interpretasi.md (mis. ../data/..., grafik/...) menjadi tautan GitHub."""

    def ganti(m):
        target = m.group(2)
        if target.startswith(("http://", "https://", "#", "mailto:")):
            return m.group(0)
        path = posixpath.normpath(posixpath.join("analysis", target))
        return f"{m.group(1)}({REPO_URL}/blob/main/{path})"

    return re.sub(r"(\[[^\]]*\])\(([^)\s]+)\)", ganti, teks)


judul_halaman(
    "Interpretasi & sumber",
    "Apa artinya, dan dari mana datanya?",
    "Interpretasi lengkap hasil analisis, sumber data, catatan keterbatasan, dan data olahan yang bisa diunduh.",
    ikon_nama="menu_book",
)

tab_interp, tab_sumber, tab_unduh = st.tabs(["Interpretasi", "Sumber & catatan data", "Unduh data"])

with tab_interp:
    st.caption("Interpretasi ditulis oleh Fandi (analysis/interpretasi.md). Isinya ditampilkan apa adanya.")
    if INTERPRETASI.exists():
        st.markdown(perbaiki_tautan_relatif(INTERPRETASI.read_text(encoding="utf-8")))
    else:
        st.error("File analysis/interpretasi.md tidak ditemukan.")

    grafik = sorted((BASE / "analysis" / "grafik").glob("*.png"))
    if grafik:
        with st.expander("Grafik statis dari notebook analisis"):
            for g in grafik:
                st.image(str(g), caption=g.stem.replace("_", " "), width="stretch")

with tab_sumber:
    st.markdown(
        f"""
**Sumber data**
- Jumlah kebakaran dan waktu tanggap per kecamatan 2021–2025: **BPS Kota Semarang**, tabel
  [Jumlah Kejadian Kebakaran dan Penanganan Kebakaran Menurut Kecamatan di Kota Semarang](https://semarangkota.bps.go.id/id/statistics-table/2/MzA2IzI=/jumlah-kejadian-kebakaran-dan-penanganan-kebakaran-menurut-kecamatan-di-kota-semarang.html).
  Sumber asli: **Dinas Pemadam Kebakaran (Damkar) Kota Semarang**.
- Luas wilayah, jumlah penduduk, dan kepadatan per kecamatan (2025): **BPS Kota Semarang**, tabel
  [Jumlah Penduduk Menurut Kecamatan, Luas Wilayah, dan Kepadatan Penduduk](https://semarangkota.bps.go.id/id/statistics-table/2/NDgjMg==/jumlah-penduduk-menurut-kecamatan--luas-wilayah--dan-kepadatan-penduduk--jiwa-km2-.html).
- Batas wilayah kecamatan untuk peta: repo [cahyadsn/wilayah_boundaries](https://github.com/cahyadsn/wilayah_boundaries)
  (lisensi MIT), mengikuti kode wilayah Kepmendagri No 300.2.2-2430 Tahun 2025. Sebanyak 177 kelurahan Kota Semarang
  digabung menjadi 16 kecamatan oleh [`src/buat_peta.py`]({REPO_URL}/blob/main/src/buat_peta.py).
- Lokasi 7 pos Damkar: daftar pos dan wilayah layanannya dari jawaban Damkar Kota Semarang di
  [LaporGub Jateng](https://laporgub.jatengprov.go.id/detail/LGWP48138660.html) (22 Juli 2025) dan LKJIP Damkar 2024.
  Koordinat dari peta di [situs resmi Damkar](https://damkar.semarangkota.go.id/contact), OpenStreetMap
  (© kontributor OpenStreetMap, lisensi ODbL), dan listing Google Maps untuk Pos Barito dan Pos Genuk.
  Data: [`data/raw/pos_damkar.csv`]({REPO_URL}/blob/main/data/raw/pos_damkar.csv).
- Font tampilan: Plus Jakarta Sans dari Google Fonts (SIL Open Font License 1.1).
- Rincian sumber dan pengecekan: [`data/raw/SUMBER_DATA.md`]({REPO_URL}/blob/main/data/raw/SUMBER_DATA.md).

**Catatan penting**
- Data penduduk dan kepadatan hanya tersedia untuk **2025**. Nilai per 100 ribu penduduk pada 2021–2024 adalah **perkiraan**.
- Angka **2021–2022 jauh lebih rendah** daripada 2023–2025. Cara pencatatan mungkin berubah, jadi kenaikan belum tentu kenaikan murni.
- Data tidak memuat bulan, jenis objek, lokasi titik, maupun penyebab kebakaran. Peta hanya menunjukkan **wilayah kecamatan**,
  bukan lokasi kejadian, dan penyebab lonjakan 2023 tidak dapat dibuktikan dari tabel ini.
- Persentase > 15 menit pada tahun atau kecamatan dengan kasus sedikit (mis. 2025: 2 dari 275) sangat sensitif.
- Peta hanya untuk tampilan. Luas yang dipakai dalam perhitungan tetap angka resmi BPS. Luas Tugu pada peta (±15 km²)
  lebih kecil daripada angka BPS (28,13 km²), kemungkinan karena perbedaan garis pantai/tambak pada data batas.
- Jarak ke pos Damkar adalah garis lurus dari titik tengah kecamatan, bukan jarak tempuh jalan, dan data BPS tidak
  mencatat pos mana yang berangkat ke tiap kejadian. Hubungan jarak dan waktu tanggap hanya indikasi.
- Jangan memakai tabel BPS Provinsi Jawa Tengah untuk Kota Semarang (hanya 5 kejadian pada 2025); cakupannya berbeda.

Kode dan data: [{REPO_URL}]({REPO_URL})
        """
    )

with tab_unduh:
    st.markdown("Data olahan yang dipakai di seluruh dashboard. Penjelasan kolom ada di README repo.")
    c1, c2, c3, c4 = st.columns(4)
    c1.download_button(
        "Data per kecamatan (CSV)", DATA_KEC.read_bytes(), file_name="kebakaran_kecamatan.csv",
        mime="text/csv", icon=":material/download:", width="stretch",
    )
    c2.download_button(
        "Ringkasan kota (CSV)", DATA_KOTA.read_bytes(), file_name="ringkasan_kota.csv",
        mime="text/csv", icon=":material/download:", width="stretch",
    )
    c3.download_button(
        "Batas kecamatan (GeoJSON)", DATA_PETA.read_bytes(), file_name="batas_kecamatan.geojson",
        mime="application/geo+json", icon=":material/download:", width="stretch",
    )
    c4.download_button(
        "Pos Damkar (CSV)", DATA_POS.read_bytes(), file_name="pos_damkar.csv",
        mime="text/csv", icon=":material/download:", width="stretch",
    )
    st.dataframe(kec, width="stretch", hide_index=True)

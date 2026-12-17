# Data Kebakaran Kota Semarang 2021–2025

Data untuk proyek Lab Sains Data, dengan topik pola kebakaran di Kota Semarang.

## File

| File | Isi | Sumber |
|---|---|---|
| `kebakaran_per_kecamatan_2021_2025.csv` | Jumlah kebakaran per kecamatan per tahun (16 kecamatan × 5 tahun = 80 baris), dipisah menurut waktu tanggap (< 15 menit dan > 15 menit) | BPS Kota Semarang, tabel "Jumlah Kejadian Kebakaran dan Penanganan Kebakaran Menurut Kecamatan di Kota Semarang" (diperbarui 6 April 2026); sumber aslinya Dinas Pemadam Kebakaran Kota Semarang |
| `kebakaran_kota_semarang_per_tahun.csv` | Total tingkat kota per tahun beserta persentase kebakaran yang tertangani lebih dari 15 menit | Tabel BPS yang sama, baris "Kota Semarang" |
| `penduduk_luas_kecamatan_2025.csv` | Luas wilayah (km²), jumlah penduduk, dan kepadatan per kecamatan tahun 2025 | BPS Kota Semarang, tabel "Jumlah Penduduk Menurut Kecamatan, Luas Wilayah, dan Kepadatan Penduduk" (diperbarui 2 Maret 2026) |

Link tabel BPS:
- Kebakaran: https://semarangkota.bps.go.id/id/statistics-table/2/MzA2IzI=/jumlah-kejadian-kebakaran-dan-penanganan-kebakaran-menurut-kecamatan-di-kota-semarang.html
- Penduduk: https://semarangkota.bps.go.id/id/statistics-table/2/NDgjMg==/jumlah-penduduk-menurut-kecamatan--luas-wilayah--dan-kepadatan-penduduk--jiwa-km2-.html

## Peta batas kecamatan
- `data/processed/batas_kecamatan.geojson` dibuat oleh `src/buat_peta.py` dari repo [cahyadsn/wilayah_boundaries](https://github.com/cahyadsn/wilayah_boundaries) (lisensi MIT), file `db/kel/33/wilayah_boundaries_kel_33.74.sql` dan `db/kec/wilayah_boundaries_kec_33.sql`, diunduh 18 Desember 2026. Datanya mengikuti kode wilayah Kepmendagri No 300.2.2-2430 Tahun 2025.
- Batas level kecamatan di repo itu terlalu disederhanakan (5–20 titik per kecamatan), jadi yang dipakai adalah 177 kelurahan Kota Semarang (kode 33.74) yang digabung per kecamatan.
- Ejaan disesuaikan dengan data BPS: "Gajahmungkur" → "Gajah Mungkur", "Gunungpati" → "Gunung Pati".
- Pengecekan: 16 kecamatan, 177 kelurahan, semua nama cocok dengan CSV, geometri valid. Total luas di peta ±369 km² (BPS: 373,78 km²). Luas Tugu di peta (±15 km²) jauh lebih kecil daripada angka BPS (28,13 km²), kemungkinan karena perbedaan garis pantai/tambak; Semarang Barat sedikit lebih besar (±25 vs 21,68 km²). Peta hanya untuk tampilan; perhitungan memakai luas BPS.
- Peta menunjukkan wilayah kecamatan, bukan lokasi titik kejadian (data BPS tidak memuat lokasi kejadian).

## Lokasi pos Damkar

File: `pos_damkar.csv` (disusun manual, 7 baris).

- Daftar pos dan wilayah layanan: jawaban Damkar Kota Semarang atas aduan di LaporGub Jateng
  (https://laporgub.jatengprov.go.id/detail/LGWP48138660.html, 22 Juli 2025): Posko Induk, Pos Ngaliyan,
  Pos Barito, Pos Genuk, Pos Plamongan, Pos Banyumanik, Pos Gunungpati. Jumlah 7 pos sektor juga tercantum di
  LKJIP Damkar Kota Semarang 2024 (dikutip di skripsi Undip, eprints2.undip.ac.id/48643).
- Koordinat:
  - Posko Induk: peta yang disematkan di https://damkar.semarangkota.go.id/contact.
  - Pos Ngaliyan, Gunungpati, Banyumanik, Plamongan: OpenStreetMap (© kontributor OpenStreetMap, lisensi ODbL),
    nomor objek ada di kolom `sumber_koordinat`. Pos Ngaliyan tercatat di Google Maps dengan nama lama "Pos Pemadam Tugu".
  - Pos Barito dan Pos Genuk: listing Google Maps resmi ("Pos Pemadam Barito", "Pemadam Kebakaran Sektor Genuk Semarang")
    yang mencantumkan situs dan nomor telepon Damkar Kota Semarang.
- Pengecekan: ketujuh titik berada di dalam batas kecamatan yang sesuai (`kecamatan_lokasi`) pada
  `batas_kecamatan.geojson`, dan semua nama di `wilayah_layanan` cocok dengan 16 nama kecamatan di data.
- Jarak ke pos terdekat dihitung di dashboard (`ui/pos.py`) sebagai garis lurus (haversine) dari titik tengah
  kecamatan, bukan jarak tempuh jalan.

## Pengecekan
- Jumlah per kecamatan sudah dicocokkan dengan total kota di tabel BPS untuk setiap tahun: 149, 152, 489, 341, 275.
- Untuk setiap baris, "< 15 menit" + "> 15 menit" sama dengan jumlah kebakaran.
- Total penduduk (1.722.421) dan luas (373,78 km²) cocok dengan baris "Kota Semarang" di tabel BPS.

## Catatan untuk interpretasi
- Angka 2025 (275), 2024 (341), dan 2023 (489) sama dengan yang disampaikan pihak Damkar Kota Semarang ke media, antara lain:
  - [SemarangNetwork (3 Januari 2026)](https://semarangnetwork.com/berita/hanya-10-dari-79-hidran-berfungsi--ade-bhakti-soroti-minimnya-sarana-pemadaman-di-kota-semarang) menyebut 275 peristiwa kebakaran pada 2025 dan 341 kejadian pada 2024.
  - [IDN Times Jateng (7 Januari 2026)](https://jateng.idntimes.com/news/jawa-tengah/ada-275-kasus-kebakaran-di-semarang-didominasi-ilalang-terbakar-00-1kqqx-yrbg3n) menyebut 275 kasus terjadi di dalam Kota Semarang pada 2025 (dari total 282 kegiatan pemadaman termasuk 7 kejadian di luar kota).
  - [RMOL Jawa Tengah (22 Juli 2026)](https://www.rmoljawatengah.id/data-kebakaran-kota-semarang-turun-konsisten-edukasi-damkar-dinilai-efektif) menyebut 489 kasus pada 2023 dan 341 kasus pada 2024.
- 2023 adalah tahun puncak, tiga kali lipat dari 2022. Dalam pemberitaan [Kompas.com (7 September 2023)](https://regional.kompas.com/read/2023/09/07/160734678/kasus-kebakaran-marak-terjadi-di-kota-semarang-ada-72-laporan-dalam-sebulan), Kepala Damkar Kota Semarang saat itu (Nurkholis) menyebut maraknya kebakaran ilalang, rumput kering, dan lahan kosong pada musim kemarau 2023 (misalnya 58 dari 72 laporan pada Agustus 2023). Penjelasan ini perlu dikutip sebagai konteks eksternal, bukan disimpulkan langsung dari tabel.
- Angka 2021–2022 jauh lebih rendah. Sebelum menyimpulkan "kebakaran naik", cek dulu apakah cara pencatatannya berubah.
- Data penduduk hanya untuk 2025. Rasio kebakaran per 100.000 penduduk untuk tahun-tahun sebelumnya jadi perkiraan saja.
- Konteks tambahan dari media ([SemarangNetwork, 3 Januari 2026](https://semarangnetwork.com/berita/hanya-10-dari-79-hidran-berfungsi--ade-bhakti-soroti-minimnya-sarana-pemadaman-di-kota-semarang)): Sekretaris Damkar Kota Semarang, Ade Bhakti Ariawan, menyebut dari 79 titik hidran yang terdata di Kota Semarang sekitar 61 masih terlihat fisiknya dan hanya 10 titik yang berfungsi secara optimal.
- Jangan pakai tabel BPS Provinsi Jawa Tengah "Banyaknya Peristiwa Kebakaran Menurut Kabupaten/Kota". Tabel itu hanya mencatat 5 kejadian untuk Kota Semarang pada 2025, jadi cakupannya berbeda.

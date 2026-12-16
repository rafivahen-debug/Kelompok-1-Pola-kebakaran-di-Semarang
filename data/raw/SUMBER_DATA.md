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

## Pengecekan
- Jumlah per kecamatan sudah dicocokkan dengan total kota di tabel BPS untuk setiap tahun: 149, 152, 489, 341, 275.
- Untuk setiap baris, "< 15 menit" + "> 15 menit" sama dengan jumlah kebakaran.
- Total penduduk (1.722.421) dan luas (373,78 km²) cocok dengan baris "Kota Semarang" di tabel BPS.

## Catatan untuk interpretasi
- Angka 2025 (275), 2024 (341), dan 2023 (489) sama dengan yang disampaikan Kepala Damkar Kota Semarang ke media pada Januari 2026.
- 2023 adalah tahun puncak, tiga kali lipat dari 2022. Saat itu Damkar menyebut sebagian besar objek yang terbakar adalah lahan kosong pada musim kemarau. Penjelasan ini perlu dikutip sebagai konteks, bukan disimpulkan dari tabel.
- Angka 2021–2022 jauh lebih rendah. Sebelum menyimpulkan "kebakaran naik", cek dulu apakah cara pencatatannya berubah.
- Data penduduk hanya untuk 2025. Rasio kebakaran per 100.000 penduduk untuk tahun-tahun sebelumnya jadi perkiraan saja.
- Konteks tambahan dari media (Januari 2026): menurut Damkar, dari 79 titik hidran di Kota Semarang hanya 10 yang berfungsi.
- Jangan pakai tabel BPS Provinsi Jawa Tengah "Banyaknya Peristiwa Kebakaran Menurut Kabupaten/Kota". Tabel itu hanya mencatat 5 kejadian untuk Kota Semarang pada 2025, jadi cakupannya berbeda.

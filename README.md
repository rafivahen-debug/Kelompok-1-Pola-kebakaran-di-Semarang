# Pola Kebakaran di Kota Semarang 2021–2025

Proyek kelompok mata kuliah Lab Sains Data (S1 Bisnis Digital FEB Undip). Proyek ini melihat di kecamatan mana kebakaran paling sering terjadi di Kota Semarang, bagaimana jumlahnya berubah dari tahun ke tahun, dan seberapa cepat kebakaran ditangani.

**Dashboard online (bisa langsung dibuka tanpa instalasi):** https://pola-kebakaran-semarang.streamlit.app

Kalau aplikasi sedang "tidur" karena lama tidak dibuka, klik tombol *Yes, get this app back up!* lalu tunggu sekitar 1 menit.

## Tampilan dashboard

![Beranda: ringkasan angka utama, peta per 100 ribu penduduk, dan titik pos Damkar](docs/beranda.jpg)

| Peta Kecamatan (klik titik pos untuk melihat alamat) | Pos Damkar (jarak tiap kecamatan ke pos terdekat) |
|---|---|
| ![Peta Kecamatan](docs/peta.jpg) | ![Pos Damkar](docs/pos_damkar.jpg) |

## Latar belakang masalah

Jumlah kebakaran di Kota Semarang naik tajam pada 2023: 489 kejadian, lebih dari tiga kali lipat dari 152 kejadian pada 2022. Setelah itu angkanya turun menjadi 341 (2024) dan 275 (2025), tetapi masih jauh di atas 2021–2022. Menurut Dinas Pemadam Kebakaran (Damkar), sebagian besar kebakaran 2023 terjadi di lahan kosong saat musim kemarau. Damkar juga menyebut bahwa dari 79 titik hidran di kota ini, hanya 10 yang berfungsi (pernyataan ke media, Januari 2026).

Pertanyaan yang ingin dijawab:

1. Kecamatan mana yang paling sering mengalami kebakaran, baik dalam jumlah kejadian maupun per 100.000 penduduk?
2. Bagaimana tren kebakaran per tahun, dan apakah polanya sama di semua kecamatan?
3. Berapa persen kebakaran yang baru tertangani lebih dari 15 menit, dan apakah ini membaik?
4. Apakah kepadatan penduduk berkaitan dengan banyaknya kebakaran?

## Sumber data

| Data | Sumber |
|---|---|
| Jumlah kebakaran dan waktu tanggap per kecamatan, 2021–2025 | BPS Kota Semarang, tabel [Jumlah Kejadian Kebakaran dan Penanganan Kebakaran Menurut Kecamatan di Kota Semarang](https://semarangkota.bps.go.id/id/statistics-table/2/MzA2IzI=/jumlah-kejadian-kebakaran-dan-penanganan-kebakaran-menurut-kecamatan-di-kota-semarang.html) (sumber asli: Dinas Pemadam Kebakaran Kota Semarang) |
| Luas wilayah, jumlah penduduk, dan kepadatan per kecamatan, 2025 | BPS Kota Semarang, tabel [Jumlah Penduduk Menurut Kecamatan, Luas Wilayah, dan Kepadatan Penduduk](https://semarangkota.bps.go.id/id/statistics-table/2/NDgjMg==/jumlah-penduduk-menurut-kecamatan--luas-wilayah--dan-kepadatan-penduduk--jiwa-km2-.html) |

Batas wilayah 16 kecamatan untuk peta diambil dari repo [cahyadsn/wilayah_boundaries](https://github.com/cahyadsn/wilayah_boundaries) (lisensi MIT, kode wilayah Kepmendagri No 300.2.2-2430 Tahun 2025): 177 kelurahan Kota Semarang digabung per kecamatan oleh `src/buat_peta.py`.

Lokasi 7 pos Damkar (`data/raw/pos_damkar.csv`) disusun manual: daftar pos dan wilayah layanannya dari jawaban Damkar Kota Semarang di [LaporGub Jateng](https://laporgub.jatengprov.go.id/detail/LGWP48138660.html) (22 Juli 2025) dan LKJIP Damkar 2024; koordinat dari peta di situs resmi Damkar, OpenStreetMap (© kontributor OpenStreetMap, ODbL), dan listing Google Maps untuk Pos Barito dan Pos Genuk. Sumber tiap baris ada di kolom `sumber_koordinat`.

Rincian sumber, hasil pengecekan, dan catatan interpretasi ada di [`data/raw/SUMBER_DATA.md`](data/raw/SUMBER_DATA.md).

Hal yang perlu diingat saat membaca data:

- Data penduduk hanya tersedia untuk 2025, jadi `kebakaran_per_100rb_penduduk` untuk 2021–2024 hanyalah perkiraan.
- Angka 2021–2022 jauh lebih rendah. Sebelum menyimpulkan bahwa kebakaran meningkat, perlu dicek apakah cara pencatatannya berubah.
- Peta hanya menunjukkan wilayah kecamatan, bukan lokasi kejadian. Luas dalam perhitungan tetap memakai angka BPS; luas Tugu di peta (±15 km²) lebih kecil daripada angka BPS (28,13 km²).
- Jarak ke pos Damkar adalah garis lurus dari titik tengah kecamatan, bukan jarak tempuh jalan. Data BPS tidak mencatat pos mana yang berangkat ke tiap kejadian.
- `persen_lebih_15_menit` diisi 0.0 jika jumlah kebakaran 0 (hanya Mijen 2021), karena tidak ada kebakaran yang tertangani lebih dari 15 menit. Tidak ada sel kosong di data hasil olah.

## Struktur folder

```
.
├── data/
│   ├── raw/          # data mentah dari BPS, pos_damkar.csv, dan SUMBER_DATA.md (jangan diubah)
│   └── processed/    # hasil olah dari src/olah_data.py
│       ├── kebakaran_kecamatan.csv   # per kecamatan per tahun + penduduk, luas, peringkat, perubahan
│       ├── ringkasan_kota.csv        # total kota per tahun
│       └── batas_kecamatan.geojson   # batas 16 kecamatan untuk peta (dari src/buat_peta.py)
├── src/
│   ├── olah_data.py  # script pengolahan data
│   └── buat_peta.py  # script pembuatan peta kecamatan (butuh shapely)
├── analysis/         # notebook/analisis & interpretasi
├── app.py            # titik masuk dashboard Streamlit (navigasi halaman)
├── halaman/          # halaman dashboard: beranda, peta, pos damkar, profil, tren, metodologi
├── ui/               # bagian bersama: data, format angka, tema, peta, pos Damkar
├── .streamlit/       # tema tampilan (config.toml)
└── README.md
```

### Kolom `data/processed/kebakaran_kecamatan.csv`

| Kolom | Arti |
|---|---|
| `tahun` | Tahun kejadian (2021–2025) |
| `kecamatan` | Nama kecamatan (16 kecamatan) |
| `jumlah_kebakaran` | Jumlah kejadian kebakaran |
| `tertangani_kurang_15_menit` | Kebakaran yang ditangani dalam waktu kurang dari 15 menit |
| `tertangani_lebih_15_menit` | Kebakaran yang ditangani lebih dari 15 menit |
| `luas_km2` | Luas wilayah kecamatan (km²) |
| `jumlah_penduduk` | Jumlah penduduk 2025 |
| `kepadatan_jiwa_per_km2` | Kepadatan penduduk 2025 (jiwa/km²) |
| `kebakaran_per_100rb_penduduk` | `jumlah_kebakaran / jumlah_penduduk × 100.000` |
| `persen_lebih_15_menit` | `tertangani_lebih_15_menit / jumlah_kebakaran × 100` |
| `peringkat_jumlah` | Peringkat jumlah kebakaran di antara 16 kecamatan pada tahun itu (1 = tertinggi) |
| `peringkat_per_100rb` | Peringkat kebakaran per 100 ribu penduduk pada tahun itu (1 = tertinggi) |
| `perubahan_jumlah` | Selisih jumlah kebakaran dengan tahun sebelumnya (2021 diisi 0 karena tidak ada pembanding) |
| `kota_per_100rb` | Kebakaran per 100 ribu penduduk untuk seluruh kota pada tahun itu |
| `selisih_vs_kota_per_100rb` | `kebakaran_per_100rb_penduduk − kota_per_100rb` (positif = di atas angka kota) |

`data/processed/ringkasan_kota.csv` berisi `tahun`, `jumlah_kebakaran`, `tertangani_kurang_15_menit`, `tertangani_lebih_15_menit`, dan `persen_lebih_15_menit` untuk seluruh Kota Semarang.

## Cara menjalankan

1. Clone repo ini dan masuk ke foldernya.
2. Pasang library yang dibutuhkan:
   ```bash
   pip install -r requirements.txt
   ```
3. Olah data mentah (hasilnya sudah ada di `data/processed/`; jalankan lagi bila data mentah berubah):
   ```bash
   python src/olah_data.py
   ```
   Script ini juga mengecek bahwa total per tahun sama dengan angka BPS (149, 152, 489, 341, 275) dan berhenti dengan pesan error bila tidak cocok.
4. (Opsional) Buat ulang peta kecamatan. File mentahnya diunduh otomatis ke `data/raw/peta/`:
   ```bash
   pip install shapely
   python src/buat_peta.py
   ```
5. Jalankan dashboard (atau buka versi online di https://pola-kebakaran-semarang.streamlit.app):
   ```bash
   streamlit run app.py
   ```

## Isi dashboard

| Halaman | Isi |
|---|---|
| Beranda | Ringkasan angka utama, peta per 100 ribu penduduk dengan titik pos Damkar, kebakaran per tahun, dan empat temuan utama |
| Peta Kecamatan | Peta 16 kecamatan (jumlah, per 100 ribu penduduk, atau perubahan tahunan) dengan pilihan tahun, titik pos Damkar yang bisa diklik (alamat dan wilayah layanan), peringkat, dan animasi 2021–2025 |
| Pos Damkar | Lokasi 7 pos, wilayah layanannya, peta jarak tiap kecamatan ke pos terdekat, dan hubungan jarak dengan waktu tanggap |
| Profil Kecamatan | Ringkasan satu kecamatan: peringkat, perbandingan dengan angka kota, tren, waktu tanggap, lokasi, dan pos Damkar terdekat |
| Tren & Waktu Tanggap | Dashboard versi pertama dengan filter tahun dan kecamatan: KPI, tren, bar per kecamatan, waktu tanggap, scatter kepadatan, heatmap |
| Interpretasi & Sumber | Interpretasi lengkap, sumber dan catatan data, serta unduhan CSV/GeoJSON (termasuk data pos Damkar) |

## Pembagian tugas

| Anggota | Tugas |
|---|---|
| Rafi | Menyiapkan data: mengumpulkan data BPS, membersihkan, dan mengolahnya (`data/`, `src/`) |
| Fandi | Analisis & interpretasi (`analysis/`) |
| Alfatiha | Dashboard Streamlit versi pertama (sekarang halaman Tren & Waktu Tanggap) |
| Rafi | Fitur tambahan dashboard: peta kecamatan, pos Damkar, profil kecamatan, beranda, tema tampilan, dan perbaikan hasil review |

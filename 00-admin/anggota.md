# Anggota Kelompok 1

Proyek: **Pola Kebakaran Kota Semarang 2021–2025** — Lab Sains Data, S1 Bisnis Digital FEB UNDIP.

| Nama | NIM | Akun GitHub | Peran |
|---|---|---|---|
| Rafi Favian Hendri | 12010223140011 | https://github.com/rafivahen-debug | Ketua |
| Muhammad Afandi Hilmi Nurudin | 12010223140020 | https://github.com/fndihilmi | Anggota |
| Muhammad Rafi Alfatiha | — | https://github.com/alfatiharafie-byte | Anggota |

Berkas ini sengaja tidak mencantumkan nomor HP, email pribadi, maupun alamat anggota.

## Pembagian kerja dan bukti

| Anggota | Peran utama | Pekerjaan | Bukti |
|---|---|---|---|
| Rafi Favian Hendri | Ketua; data dan pengembangan dashboard | Membuat repo dan README; mengumpulkan data kebakaran, penduduk, dan luas wilayah dari BPS beserta pencatatan sumbernya; script pengolahan dan pengecekan data; peta batas 16 kecamatan; data dan lokasi 7 pos Damkar; mengembangkan dashboard menjadi multi-halaman (Beranda, Peta Kecamatan, Pos Damkar, Profil Kecamatan, Interpretasi & Sumber) dan tampilan baru; memperbaiki temuan review; review dan merge PR dashboard Alfatiha; deploy ke Streamlit Community Cloud; release v1.0.0 | PR #1, #2, #5, #6, #7, review PR #4; `data/`, `src/olah_data.py`, `src/buat_peta.py`, `ui/`, `halaman/`, `README.md`, `data/raw/SUMBER_DATA.md` |
| Muhammad Afandi Hilmi Nurudin | Analisis, interpretasi, dan review | Notebook analisis pola kebakaran; 5 grafik hasil analisis; uji korelasi kepadatan penduduk dengan laju kebakaran; interpretasi temuan, keterbatasan data, dan rekomendasi; menambah sumber konteks luar; me-review PR data (PR #1) dan PR dashboard multi-halaman (PR #5, 4 temuan) lalu me-merge PR #5 | PR #3, review PR #1 dan #5; `analysis/analisis_kebakaran.ipynb`, `analysis/grafik/`, `analysis/interpretasi.md` |
| Muhammad Rafi Alfatiha | Dashboard Streamlit versi pertama | Kerangka dashboard dengan pemuatan data dan filter tahun; kartu KPI; grafik per kecamatan; grafik waktu tanggap (< 15 vs > 15 menit); scatter kepadatan penduduk vs kebakaran per 100 ribu penduduk; tab interpretasi dan sumber data; me-review PR analisis Fandi lalu me-merge PR #3 | PR #4, review PR #3; dashboard versi pertama, kini menjadi halaman Tren & Waktu Tanggap (`halaman/tren.py`) |

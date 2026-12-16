# Interpretasi Analisis Pola Kebakaran di Kota Semarang (2021–2025)

Dokumen ini merangkum hasil analisis dari [`analisis_kebakaran.ipynb`](analisis_kebakaran.ipynb) menggunakan data olahan [`data/processed/kebakaran_kecamatan.csv`](../data/processed/kebakaran_kecamatan.csv) dan [`data/processed/ringkasan_kota.csv`](../data/processed/ringkasan_kota.csv), serta catatan konteks dan sumber dari [`data/raw/SUMBER_DATA.md`](../data/raw/SUMBER_DATA.md).

---

## 1. Ringkasan Temuan

- **Total & Tren Tahunan:** Selama 2021–2025 tercatat **1.406 kejadian kebakaran** di Kota Semarang (rata-rata **281,20 kejadian/tahun**). Kejadian relatif rendah pada **2021 (149)** dan **2022 (152; +2,01%)**, lalu melonjak tajam ke puncaknya pada **2023 (489; +221,71%)**, sebelum turun berturut-turut pada **2024 (341; -30,27%)** dan **2025 (275; -19,35%)**. Secara keseluruhan, angka 2025 masih **+126 kejadian (+84,56%)** lebih tinggi dibandingkan 2021.
- **Peringkat Kecamatan (Absolut vs Per Kapita):** Berdasarkan total kejadian, 3 besar ditempati oleh **Semarang Barat (185)**, **Tembalang (141)**, dan **Ngaliyan (137)**. Namun jika dinormalisasi per 100.000 penduduk (memakai penduduk 2025), 3 besar rata-rata tahunan ditempati oleh **Semarang Timur (31,28)**, **Semarang Tengah (27,17)**, dan **Semarang Barat (24,77)**, diikuti **Tugu (23,26)**.
- **Korelasi Kepadatan vs Laju Kebakaran:** Secara agregat 5 tahun pada 16 kecamatan, kepadatan penduduk berkorelasi **positif lemah dan tidak signifikan** terhadap laju kebakaran per 100.000 penduduk (**Pearson *r* = 0,2005; *p* = 0,4566**; **Spearman *rho* = 0,2176; *p* = 0,4181**) dan hampir tidak berkorelasi dengan total kejadian (**Pearson *r* = -0,0778; *p* = 0,7746**). Sebaliknya, **jumlah penduduk** berkorelasi positif kuat dengan total kejadian (**Pearson *r* = 0,7045; *p* = 0,0023**).
- **Perkembangan Waktu Tanggap:** Kinerja penanganan membaik konsisten dari tahun ke tahun. Proporsi kebakaran yang tertangani **lebih dari 15 menit** turun dari **21,5% (32 dari 149)** pada 2021 menjadi **9,9% (15 dari 152)** pada 2022, sempat naik sedikit secara proporsi pada tahun puncak **2023 (11,5%; 56 dari 489)**, lalu turun menjadi **6,5% (22 dari 341)** pada 2024 dan mencapai **0,7% (2 dari 275)** pada 2025 (99,3% tertangani < 15 menit).
- **Dinamika Antar Tahun:** Pada lonjakan **2022→2023**, seluruh 16 kecamatan mengalami peningkatan dengan lonjakan absolut terbesar di **Tembalang (+50; 11→61)**, **Gunung Pati (+38; 6→44)**, dan **Semarang Barat (+34; 28→62)**. Penurunan terbesar terjadi di **Tembalang (-37 pada 2023→2024)** dan **Semarang Timur (-31 pada 2024→2025)**. Sepanjang 2021→2025, kenaikan neto tertinggi terjadi di **Tembalang (+23; 11→34)** dan **Genuk (+18; 11→29)**, sedangkan satu-satunya kecamatan yang turun secara neto adalah **Semarang Tengah (-1; 16→15)**.

---

## 2. Interpretasi per Temuan

### 2.1 Tren Tahunan Kebakaran (2021–2025)
Grafik [`01_tren_tahunan.png`](grafik/01_tren_tahunan.png) menunjukkan pola lonjakan ekstrem pada 2023:
- Dari 2021 ke 2022, jumlah kebakaran nyaris stagnan (**149 → 152 kejadian**, naik **+2,01%**).
- Pada **2023**, kejadian melonjak **+337 kejadian (+221,71%)** menjadi **489 kejadian** (lebih dari tiga kali lipat angka 2022). Merujuk konteks eksternal pada `data/raw/SUMBER_DATA.md`, Damkar Kota Semarang menyatakan bahwa sebagian besar objek yang terbakar pada 2023 adalah **lahan kosong pada musim kemarau** (konteks ini bersumber dari keterangan Damkar, bukan disimpulkan dari tabel data).
- Setelah 2023, terjadi tren penurunan dua tahun berturut-turut: **-30,27%** pada 2024 (**341 kejadian**) dan **-19,35%** pada 2025 (**275 kejadian**). Meskipun membaik, angka 2025 tetap hampir dua kali lipat level 2021–2022 (**+84,56%** dibanding 2021).

### 2.2 Peringkat Kecamatan: Jumlah Kejadian vs Per 100.000 Penduduk
Perbandingan pada [`02_peringkat_kecamatan.png`](grafik/02_peringkat_kecamatan.png) menunjukkan bahwa penggunaan metrik absolut vs per kapita menghasilkan daftar prioritas yang berbeda:
- **Kecamatan dengan beban kejadian absolut tertinggi (2021–2025):** **Semarang Barat (185; rata-rata 37,0/tahun)**, **Tembalang (141; 28,2/tahun)**, **Ngaliyan (137; 27,4/tahun)**, **Genuk (107; 21,4/tahun)**, dan **Semarang Timur (104; 20,8/tahun)**. Posisi Tembalang dan Ngaliyan di 3 besar sejalan dengan jumlah penduduk yang besar (Tembalang terbesar di Semarang dengan 204.865 jiwa; Ngaliyan 147.797 jiwa; Semarang Barat 149.357 jiwa).
- **Kecamatan dengan intensitas per 100.000 penduduk tertinggi:** **Semarang Timur (31,28/tahun; akumulasi 5 tahun 156,43)**, **Semarang Tengah (27,17/tahun; 135,84)**, **Semarang Barat (24,77/tahun; 123,86)**, **Tugu (23,26/tahun; 116,29)**, dan **Gajah Mungkur (18,82/tahun; 94,09)**.
- **Pergeseran mencolok:** **Pedurungan** (penduduk 198.452 jiwa, terbanyak ke-2) berada di peringkat ke-7 secara absolut (91 kejadian), tetapi menempati peringkat **terakhir (ke-16)** secara per kapita (**9,17** per 100.000 penduduk/tahun). Sebaliknya, **Tugu** (penduduk paling sedikit: 34.398 jiwa) berada di peringkat ke-15 secara absolut (40 kejadian), namun melonjak ke **peringkat ke-4** secara per kapita (**23,26** per 100.000 penduduk/tahun), terutama karena lonjakan pada 2023 (27 kejadian atau **78,49** per 100.000 penduduk). **Semarang Barat** menjadi satu-satunya kecamatan yang berada di **3 besar** pada kedua ukuran (peringkat 1 absolut, peringkat 3 per kapita).

### 2.3 Korelasi Kepadatan Penduduk vs Laju Kebakaran
Hasil uji korelasi dan scatter plot pada [`03_korelasi_kepadatan_vs_laju.png`](grafik/03_korelasi_kepadatan_vs_laju.png) menunjukkan bahwa kepadatan penduduk bukan penjelas utama variasi kebakaran antar kecamatan:
- **Agregat 5 tahun (`n = 16` kecamatan):** Korelasi antara `kepadatan_jiwa_per_km2` dan rata-rata `kebakaran_per_100rb_penduduk` hanya **Pearson *r* = 0,2005 (*p* = 0,4566)** dan **Spearman *rho* = 0,2176 (*p* = 0,4181)**. Korelasi kepadatan vs total kejadian bahkan mendekati nol (**Pearson *r* = -0,0778; *p* = 0,7746**).
- **Faktor jumlah penduduk lebih kuat untuk total kejadian:** `jumlah_penduduk` berkorelasi positif signifikan dengan total kejadian (**Pearson *r* = 0,7045; *p* = 0,0023**), sedangkan `luas_km2` berkorelasi lemah (**r = 0,2185; *p* = 0,4161**). Artinya, volume kejadian absolut lebih banyak mengikuti besarnya populasi daripada tingkat kepadatan per km².
- **Dinamika korelasi tahunan:** Nilai *r* kepadatan vs laju per 100.000 penduduk berubah cukup drastis tiap tahun:
  - **2021:** *r* = **0,5789** (*p* = 0,0188) — positif sedang dan signifikan.
  - **2022:** *r* = **0,3075** (*p* = 0,2467).
  - **2023:** *r* = **-0,4865** (*p* = 0,0560) — berbalik **negatif** pada tahun puncak. Pada tahun ini, kecamatan berkepadatan rendah dan berwilayah luas seperti **Tugu** (1.222,82 jiwa/km²; laju 78,49/100rb), **Gunung Pati** (1.757,83 jiwa/km²; 44 kejadian), dan **Mijen** (1.704,83 jiwa/km²; 23 kejadian) ikut mengalami lonjakan tajam, yang sejalan dengan konteks kebakaran lahan kosong musim kemarau pada `SUMBER_DATA.md`.
  - **2024:** *r* = **0,4282** (*p* = 0,0980); **2025:** *r* = **0,2789** (*p* = 0,2955).
- Selain itu, terdapat kontras di kelompok kepadatan tinggi (> 10.000 jiwa/km²): **Semarang Timur** (12.266,05 jiwa/km²; laju 31,28) dan **Semarang Tengah** (10.679,50 jiwa/km²; laju 27,17) memiliki laju tinggi, sementara **Gayamsari** (11.315,27 jiwa/km²; laju 11,08) dan **Pedurungan** (9.400,85 jiwa/km²; laju 9,17) memiliki laju rendah.

### 2.4 Perkembangan Waktu Tanggap (< 15 Menit vs > 15 Menit)
Grafik [`04_perkembangan_waktu_tanggap.png`](grafik/04_perkembangan_waktu_tanggap.png) memperlihatkan perbaikan besar dalam kecepatan penanganan:
- Sepanjang 2021–2025, dari 1.406 kejadian, **1.279 kejadian (90,97%)** tertangani dalam waktu < 15 menit dan **127 kejadian (9,03%)** tertangani > 15 menit.
- Secara tahunan, persentase penanganan > 15 menit turun dari **21,5% (32/149)** pada 2021 menjadi **9,9% (15/152)** pada 2022. Saat beban kerja melonjak lebih dari tiga kali lipat pada **2023 (489 kejadian)**, jumlah absolut kejadian > 15 menit memang naik ke **56 kejadian**, tetapi proporsinya hanya **11,5%** (tetap jauh lebih baik daripada 2021). Pada **2024**, proporsinya turun lagi menjadi **6,5% (22/341)**, dan pada **2025** mencapai titik terbaik **0,7%** (hanya **2 dari 275 kejadian**, yakni **1 di Pedurungan** [4,0%] dan **1 di Tembalang** [2,9%]).
- Pada tingkat kecamatan selama 5 tahun (akumulatif), proporsi tertangani > 15 menit tertinggi tercatat di **Ngaliyan (16,79%; 23/137)**, **Candisari (16,13%; 10/62)**, **Tembalang (14,18%; 20/141)**, **Mijen (12,50%; 7/56)**, dan **Banyumanik (11,24%; 10/89)**. Sebaliknya, **Semarang Barat** yang merupakan kecamatan dengan kejadian terbanyak (185 kejadian) memiliki proporsi > 15 menit terendah (**1,62%; hanya 3/185**).

### 2.5 Kecamatan yang Paling Naik dan Paling Turun Antar Tahun
Peta panas dan perubahan tahunan pada [`05_perubahan_kecamatan_antar_tahun.png`](grafik/05_perubahan_kecamatan_antar_tahun.png) menunjukkan variasi pergeseran titik panas antar tahun:
- **2021→2022:** Kenaikan absolut terbesar di **Semarang Barat (+10; 18→28; +55,6%)**; penurunan terbesar di **Banyumanik (-6; 14→8; -42,9%)** dan **Pedurungan (-6; 12→6; -50,0%)**.
- **2022→2023 (Tahun Puncak):** **Tidak ada satu pun kecamatan yang turun** (semua 16 kecamatan mengalami kenaikan). Lonjakan absolut terbesar terjadi di **Tembalang (+50; 11→61; +454,5%)**, disusul **Gunung Pati (+38; 6→44; +633,3%)**, **Semarang Barat (+34; 28→62; +121,4%)**, **Ngaliyan (+31; 14→45; +221,4%)**, dan **Pedurungan (+30; 6→36; +500,0%)**. Kenaikan paling kecil terjadi di **Candisari (+1; 5→6; +20,0%)**.
- **2023→2024:** Penurunan absolut terbesar terjadi di **Tembalang (-37; 61→24; -60,7%)**, **Gunung Pati (-30; 44→14; -68,2%)**, **Tugu (-24; 27→3; -88,9%)**, dan **Pedurungan (-24; 36→12; -66,7%)**. Sebaliknya, di tengah penurunan kota (-30,27%), dua kecamatan justru mengalami lonjakan signifikan: **Candisari (+28; 6→34; +466,7%)** dan **Semarang Timur (+15; 29→44; +51,7%)**.
- **2024→2025:** Kenaikan absolut terbesar terjadi di **Pedurungan (+13; 12→25; +108,3%)**, **Genuk (+12; 17→29; +70,6%)**, dan **Tembalang (+10; 24→34; +41,7%)**. Penurunan terbesar terjadi di **Semarang Timur (-31; 44→13; -70,5%)** dan **Candisari (-25; 34→9; -73,5%)**.
- **Perubahan Neto (2021→2025):** Secara keseluruhan 5 tahun, **Tembalang (+23; 11→34)** dan **Genuk (+18; 11→29)** mencatat kenaikan neto terbesar, sementara hanya **Semarang Tengah (-1; 16→15)** yang lebih rendah daripada 2021 dan **Gayamsari (0; 6→6)** tetap sama.

---

## 3. Keterbatasan Data

1. **Data penduduk dan kepadatan hanya tersedia untuk tahun 2025:** Total penduduk (1.722.421 jiwa) dan kepadatan per kecamatan berasal dari data BPS tahun 2025 yang diterapkan ke seluruh periode 2021–2025. Akibatnya, `kebakaran_per_100rb_penduduk` dan nilai korelasi kepadatan untuk 2021–2024 hanyalah **perkiraan** dan tidak menangkap pertumbuhan penduduk per kecamatan selama 5 tahun.
2. **Kemungkinan perbedaan pencatatan pada 2021–2022:** Total kejadian pada 2021 (149) dan 2022 (152) jauh lebih rendah dibandingkan 2023–2025 (489, 341, 275). Sebagaimana diingatkan dalam `data/raw/SUMBER_DATA.md`, sebelum menyimpulkan bahwa tren kebakaran secara murni meningkat tajam dibanding 2021–2022, perlu dipastikan apakah terdapat perubahan definisi, cakupan, atau mekanisme pelaporan/pencatatan antara periode 2021–2022 dan setelahnya.
3. **Tidak ada rincian bulan, jenis objek, maupun penyebab kebakaran di dalam tabel:** Dataset BPS hanya menyediakan agregat tahunan per kecamatan dan dua kelas waktu tanggap (< 15 menit dan > 15 menit). Karena itu, analisis tabel tidak dapat membuktikan secara langsung proporsi kebakaran permukiman vs lahan kosong ataupun pola musiman bulanan; penjelasan mengenai kebakaran lahan kosong pada kemarau 2023 hanya dikutip sebagai konteks eksternal dari `SUMBER_DATA.md`.
4. **Penanganan baris 0 kejadian (Mijen 2021):** Pada Mijen 2021 tercatat 0 kejadian kebakaran sehingga `persen_lebih_15_menit` ditangani sebagai `0.0` agar tidak menghasilkan nilai kosong/pembagian dengan nol.
5. **Ukuran sampel korelasi terbatas (`n = 16` kecamatan):** Korelasi lintas kecamatan sangat sensitif terhadap nilai ekstrem (misalnya lonjakan Tugu pada 2023 dengan 27 kejadian dan populasi kecil 34.398 jiwa), sehingga koefisien korelasi perlu dibaca secara hati-hati.

---

## 4. Rekomendasi untuk Pemkot dan Damkar Kota Semarang

1. **Fokuskan pencegahan pada dua profil wilayah prioritas:**
   - **Wilayah beban kejadian tinggi:** **Semarang Barat** (185 kejadian, tertinggi di Semarang), **Tembalang** (141 kejadian dan naik kembali menjadi 34 kejadian pada 2025), **Ngaliyan** (137 kejadian), dan **Genuk** (107 kejadian dan naik +70,6% pada 2025).
   - **Wilayah risiko per kapita tinggi:** **Semarang Timur** (31,28/100rb penduduk/tahun), **Semarang Tengah** (27,17), **Semarang Barat** (24,77), dan **Tugu** (23,26).
2. **Perkuat mitigasi kebakaran lahan kosong menjelang musim kemarau:** Merujuk konteks Damkar pada `SUMBER_DATA.md` bahwa puncak 2023 (489 kejadian) didominasi kebakaran lahan kosong saat musim kemarau—yang dalam data tampak memicu lonjakan tajam di kecamatan berwilayah luas seperti **Tembalang (+50)**, **Gunung Pati (+38)**, **Ngaliyan (+31)**, **Tugu (+22)**, dan **Mijen (+19)**—Pemkot dan Damkar perlu melakukan pemetaan lahan kosong rawan terbakar, patroli rutin, serta sosialisasi larangan pembakaran sampah/lahan sebelum puncak musim kemarau.
3. **Audit dan rehabilitasi jaringan hidran kota:** Merujuk informasi Damkar pada Januari 2026 di `SUMBER_DATA.md` bahwa **hanya 10 dari 79 titik hidran di Kota Semarang yang berfungsi**, Pemkot perlu memprioritaskan perbaikan dan pemeliharaan berkala hidran yang rusak, khususnya di kecamatan berisiko tinggi baik dari sisi jumlah maupun laju per kapita.
4. **Pertahankan standar waktu tanggap < 15 menit (99,3% pada 2025) sambil mengantisipasi titik kenaikan baru:** Meskipun capaian kota pada 2025 sudah sangat baik dengan hanya 2 kejadian > 15 menit (**Pedurungan** 1 dan **Tembalang** 1), riwayat 5 tahun menunjukkan proporsi keterlambatan kumulatif lebih tinggi di **Ngaliyan (16,79%)**, **Candisari (16,13%)**, **Tembalang (14,18%)**, dan **Mijen (12,50%)**. Kesiapan rute akses dan pos pemadam perlu menjaga cakupan pada wilayah tersebut serta kecamatan yang kembali mengalami kenaikan di 2025 (**Pedurungan +13**, **Genuk +12**, **Tembalang +10**).
5. **Lengkapi pencatatan dan publikasi data operasional secara terstruktur:** Untuk analisis risiko yang lebih tajam ke depan, disarankan memublikasikan metadata perubahan pencatatan (terutama untuk mengklarifikasi lonjakan pasca-2022) serta menambahkan variabel bulan kejadian, jenis objek yang terbakar, dan lokasi kejadian secara agregat.

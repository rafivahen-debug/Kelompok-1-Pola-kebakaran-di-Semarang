"""Olah data mentah kebakaran Kota Semarang 2021-2025 menjadi data siap analisis.

Input  (data/raw/):
    kebakaran_per_kecamatan_2021_2025.csv
    kebakaran_kota_semarang_per_tahun.csv
    penduduk_luas_kecamatan_2025.csv
Output (data/processed/):
    kebakaran_kecamatan.csv  -> per kecamatan per tahun, digabung dengan penduduk & luas 2025
    ringkasan_kota.csv       -> total kota per tahun

Jalankan dari folder utama repo:
    python src/olah_data.py
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

# Total kota per tahun menurut tabel BPS (baris "Kota Semarang").
TOTAL_BPS = {2021: 149, 2022: 152, 2023: 489, 2024: 341, 2025: 275}

KOLOM_KECAMATAN = [
    "tahun",
    "kecamatan",
    "jumlah_kebakaran",
    "tertangani_kurang_15_menit",
    "tertangani_lebih_15_menit",
    "luas_km2",
    "jumlah_penduduk",
    "kepadatan_jiwa_per_km2",
    "kebakaran_per_100rb_penduduk",
    "persen_lebih_15_menit",
]

KOLOM_KOTA = [
    "tahun",
    "jumlah_kebakaran",
    "tertangani_kurang_15_menit",
    "tertangani_lebih_15_menit",
    "persen_lebih_15_menit",
]


def persen(bagian: pd.Series, total: pd.Series) -> pd.Series:
    """Persentase 1 desimal.

    Bila total = 0 (tidak ada kebakaran), hasilnya 0.0, bukan sel kosong:
    tidak ada kebakaran yang tertangani lebih dari 15 menit, dan dashboard
    tidak perlu menangani nilai kosong.
    """
    hasil = (bagian / total.where(total > 0) * 100).fillna(0.0)
    return hasil.round(1)


def olah_kecamatan() -> pd.DataFrame:
    kebakaran = pd.read_csv(RAW / "kebakaran_per_kecamatan_2021_2025.csv")
    penduduk = pd.read_csv(RAW / "penduduk_luas_kecamatan_2025.csv")

    for df in (kebakaran, penduduk):
        df["kecamatan"] = df["kecamatan"].str.strip()

    # Semua nama kecamatan harus cocok di kedua file.
    beda = set(kebakaran["kecamatan"]) ^ set(penduduk["kecamatan"])
    assert not beda, f"Nama kecamatan tidak cocok: {beda}"

    df = kebakaran.merge(penduduk, on="kecamatan", how="left", validate="many_to_one")

    # Catatan: penduduk yang dipakai adalah data 2025 untuk semua tahun,
    # jadi rasio tahun 2021-2024 hanya perkiraan.
    df["kebakaran_per_100rb_penduduk"] = (
        df["jumlah_kebakaran"] / df["jumlah_penduduk"] * 100_000
    ).round(2)
    df["persen_lebih_15_menit"] = persen(
        df["tertangani_lebih_15_menit"], df["jumlah_kebakaran"]
    )

    return df[KOLOM_KECAMATAN].sort_values(["tahun", "kecamatan"]).reset_index(drop=True)


def olah_kota(kecamatan: pd.DataFrame) -> pd.DataFrame:
    kota = (
        kecamatan.groupby("tahun", as_index=False)[
            ["jumlah_kebakaran", "tertangani_kurang_15_menit", "tertangani_lebih_15_menit"]
        ]
        .sum()
    )
    kota["persen_lebih_15_menit"] = persen(
        kota["tertangani_lebih_15_menit"], kota["jumlah_kebakaran"]
    )
    return kota[KOLOM_KOTA]


def cek(kecamatan: pd.DataFrame, kota: pd.DataFrame) -> None:
    # 16 kecamatan x 5 tahun
    assert len(kecamatan) == 80, f"Jumlah baris {len(kecamatan)}, seharusnya 80"
    assert kecamatan[KOLOM_KECAMATAN].notna().all().all(), "Masih ada sel kosong"

    # < 15 menit + > 15 menit = jumlah kebakaran
    selisih = (
        kecamatan["tertangani_kurang_15_menit"]
        + kecamatan["tertangani_lebih_15_menit"]
        - kecamatan["jumlah_kebakaran"]
    )
    assert (selisih == 0).all(), "Ada baris yang < 15 + > 15 menit tidak sama dengan jumlah"

    # Total per tahun = angka BPS
    total = dict(zip(kota["tahun"], kota["jumlah_kebakaran"]))
    assert total == TOTAL_BPS, f"Total per tahun {total} tidak sama dengan BPS {TOTAL_BPS}"

    # Ringkasan hasil olah = file ringkasan kota dari BPS
    bps = pd.read_csv(RAW / "kebakaran_kota_semarang_per_tahun.csv")
    pd.testing.assert_frame_equal(
        kota.reset_index(drop=True), bps[KOLOM_KOTA], check_dtype=False
    )


def main() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    kecamatan = olah_kecamatan()
    kota = olah_kota(kecamatan)
    cek(kecamatan, kota)

    kecamatan.to_csv(PROCESSED / "kebakaran_kecamatan.csv", index=False)
    kota.to_csv(PROCESSED / "ringkasan_kota.csv", index=False)

    print("Total kebakaran per tahun:")
    for _, baris in kota.iterrows():
        print(f"  {int(baris['tahun'])}: {int(baris['jumlah_kebakaran'])}")
    print("Semua pengecekan lolos. File tersimpan di data/processed/")


if __name__ == "__main__":
    main()

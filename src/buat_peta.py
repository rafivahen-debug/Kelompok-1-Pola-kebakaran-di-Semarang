"""Buat peta batas 16 kecamatan Kota Semarang (GeoJSON) untuk dashboard.

Sumber: repo cahyadsn/wilayah_boundaries (lisensi MIT), batas kelurahan sesuai kode wilayah
Kepmendagri No 300.2.2-2430 Tahun 2025. File kelurahan Kota Semarang (kode 33.74) berisi
177 kelurahan; kelurahan digabung per kecamatan karena batas level kecamatan di repo itu
terlalu disederhanakan (5-20 titik per kecamatan).

Output: data/processed/batas_kecamatan.geojson
    properti "kecamatan" = nama PERSIS seperti di data/processed/kebakaran_kecamatan.csv
    CRS: WGS84 (EPSG:4326)

Catatan: peta hanya untuk visualisasi. Luas resmi tetap memakai angka BPS (luas_km2).
Luas Tugu di peta (~15 km2) lebih kecil daripada angka BPS (28,13 km2), kemungkinan karena
perbedaan garis pantai/tambak pada data batas.

Jalankan dari folder utama repo (butuh: pip install shapely):
    python src/buat_peta.py
"""

import csv
import json
import re
import urllib.request
from pathlib import Path

from shapely import set_precision
from shapely.geometry import MultiPolygon, Polygon, mapping, shape
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent.parent
RAW_PETA = ROOT / "data" / "raw" / "peta"
OUT = ROOT / "data" / "processed" / "batas_kecamatan.geojson"
CSV_KEC = ROOT / "data" / "processed" / "kebakaran_kecamatan.csv"

URL_DASAR = "https://raw.githubusercontent.com/cahyadsn/wilayah_boundaries/main/db"
FILE_KEL = RAW_PETA / "wilayah_boundaries_kel_33.74.sql"
FILE_KEC = RAW_PETA / "wilayah_boundaries_kec_33.sql"

# Ejaan Kemendagri -> ejaan di data BPS kita
NAMA = {"Gajahmungkur": "Gajah Mungkur", "Gunungpati": "Gunung Pati"}


def unduh_bila_perlu() -> None:
    RAW_PETA.mkdir(parents=True, exist_ok=True)
    for path, url in [
        (FILE_KEL, f"{URL_DASAR}/kel/33/wilayah_boundaries_kel_33.74.sql"),
        (FILE_KEC, f"{URL_DASAR}/kec/wilayah_boundaries_kec_33.sql"),
    ]:
        if not path.exists():
            print("Mengunduh", url)
            urllib.request.urlretrieve(url, path)


def ke_poligon(path_json: str):
    """Path di sumber berupa [lat, lon]; ubah ke (lon, lat) untuk GeoJSON."""
    p = json.loads(path_json)
    kedalaman, x = 0, p
    while isinstance(x, list):
        kedalaman, x = kedalaman + 1, x[0]
    daftar = [p] if kedalaman == 3 else p
    bagian = []
    for poli in daftar:
        cincin = [[(lon, lat) for lat, lon in ring] for ring in poli]
        bagian.append(Polygon(cincin[0], cincin[1:]).buffer(0))
    return unary_union(bagian)


def main() -> None:
    unduh_bila_perlu()
    nama_kec = dict(re.findall(r"\('(33\.74\.\d{2})','([^']*)'", FILE_KEC.read_text(encoding="utf-8")))
    baris = re.findall(
        r"\('(33\.74\.\d{2})\.(\d+)','([^']*)',(-?[\d.]+),(-?[\d.]+),'(\[.*?\])'\)",
        FILE_KEL.read_text(encoding="utf-8"),
    )

    per_kec: dict[str, list] = {}
    for kode_kec, _, _, _, _, path in baris:
        per_kec.setdefault(kode_kec, []).append(ke_poligon(path))

    fitur = []
    for kode_kec, geoms in sorted(per_kec.items()):
        # tutup celah kecil antar kelurahan, lalu hapus "duri" tipis di garis pantai
        g = unary_union([x.buffer(0.0003) for x in geoms]).buffer(-0.0003)
        g = g.buffer(-0.0004).buffer(0.0004)
        g = set_precision(g.simplify(0.0004, preserve_topology=True), 1e-5)
        if g.geom_type == "MultiPolygon":
            potongan = [p for p in g.geoms if p.area > 1e-6]
            g = MultiPolygon(potongan) if len(potongan) > 1 else potongan[0]
        fitur.append({
            "type": "Feature",
            "properties": {
                "kecamatan": NAMA.get(nama_kec[kode_kec], nama_kec[kode_kec]),
                "kode_kemendagri": kode_kec,
                "jumlah_kelurahan": len(geoms),
                # titik di dalam wilayah untuk menaruh label nama di peta
                "lon_label": round(g.representative_point().x, 5),
                "lat_label": round(g.representative_point().y, 5),
            },
            "geometry": mapping(g),
        })

    # Pengecekan
    nama_csv = {r["kecamatan"] for r in csv.DictReader(CSV_KEC.open(encoding="utf-8"))}
    nama_geo = {f["properties"]["kecamatan"] for f in fitur}
    assert len(fitur) == 16, f"Jumlah kecamatan {len(fitur)}, seharusnya 16"
    assert nama_geo == nama_csv, f"Nama tidak cocok dengan CSV: {nama_geo ^ nama_csv}"
    assert sum(f["properties"]["jumlah_kelurahan"] for f in fitur) == 177, "Jumlah kelurahan bukan 177"
    for f in fitur:
        g = shape(f["geometry"])
        assert g.is_valid and not g.is_empty, f"Geometri tidak valid: {f['properties']['kecamatan']}"

    OUT.write_text(json.dumps({
        "type": "FeatureCollection",
        "metadata": {
            "sumber": "cahyadsn/wilayah_boundaries (MIT); kode wilayah Kepmendagri No 300.2.2-2430 Tahun 2025; "
                      "177 kelurahan kode 33.74 digabung per kecamatan oleh src/buat_peta.py",
            "crs": "EPSG:4326",
        },
        "features": fitur,
    }, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Tersimpan {OUT.relative_to(ROOT)}: 16 kecamatan dari 177 kelurahan, semua nama cocok dengan CSV.")


if __name__ == "__main__":
    main()

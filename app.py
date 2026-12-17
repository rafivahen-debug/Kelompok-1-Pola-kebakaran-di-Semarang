"""Dashboard Pola Kebakaran Kota Semarang 2021-2025 (Lab Sains Data).

Data: data/processed/*.csv (diolah Rafi), interpretasi: analysis/interpretasi.md (Fandi).
Jalankan lokal: streamlit run app.py
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

BASE = Path(__file__).parent
DATA_KEC = BASE / "data" / "processed" / "kebakaran_kecamatan.csv"
DATA_KOTA = BASE / "data" / "processed" / "ringkasan_kota.csv"
INTERPRETASI = BASE / "analysis" / "interpretasi.md"
REPO_URL = "https://github.com/rafivahen-debug/Pola-kebakaran-di-Semarang"

WARNA_UTAMA = "#C0392B"
WARNA_CEPAT = "#2E86AB"
WARNA_LAMBAT = "#E67E22"

st.set_page_config(
    page_title="Pola Kebakaran Kota Semarang 2021–2025",
    page_icon="🔥",
    layout="wide",
)


@st.cache_data
def muat_data():
    kec = pd.read_csv(DATA_KEC)
    kota = pd.read_csv(DATA_KOTA)
    return kec, kota


def fmt_int(x):
    """Format angka bulat gaya Indonesia (titik sebagai pemisah ribuan)."""
    return f"{int(x):,}".replace(",", ".")


def fmt_dec(x, d=1):
    """Format desimal gaya Indonesia (koma desimal)."""
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


kec, kota = muat_data()
semua_tahun = sorted(kec["tahun"].unique())
semua_kec = sorted(kec["kecamatan"].unique())

# ---------------------------------------------------------------- Sidebar
st.sidebar.header("Filter")
tahun = st.sidebar.selectbox(
    "Tahun",
    semua_tahun,
    index=len(semua_tahun) - 1,
    help="Dipakai untuk kartu KPI, bar chart, dan scatter. Grafik tren, waktu tanggap, "
    "dan heatmap selalu menampilkan seluruh tahun.",
)
kec_pilih = st.sidebar.multiselect(
    "Kecamatan",
    semua_kec,
    default=semua_kec,
    help="Kosongkan/ubah untuk membandingkan sebagian kecamatan saja.",
)

st.title("🔥 Pola Kebakaran di Kota Semarang, 2021–2025")
st.caption("Proyek kelompok Lab Sains Data · Data: BPS Kota Semarang (sumber asli: Damkar Kota Semarang)")

if not kec_pilih:
    st.warning("Pilih minimal satu kecamatan di sidebar untuk menampilkan dashboard.")
    st.stop()

df = kec[kec["kecamatan"].isin(kec_pilih)]
df_tahun = df[df["tahun"] == tahun]
semua_dipilih = len(kec_pilih) == len(semua_kec)

tab_dash, tab_interp = st.tabs(["📊 Dashboard", "📝 Interpretasi"])

# ---------------------------------------------------------------- KPI + tren
with tab_dash:
    # Data per tahun untuk kecamatan terpilih
    per_tahun = (
        df.groupby("tahun")[["jumlah_kebakaran", "tertangani_kurang_15_menit", "tertangani_lebih_15_menit"]]
        .sum()
        .reset_index()
    )
    total_ini = int(per_tahun.loc[per_tahun["tahun"] == tahun, "jumlah_kebakaran"].iloc[0])
    lambat_ini = int(per_tahun.loc[per_tahun["tahun"] == tahun, "tertangani_lebih_15_menit"].iloc[0])
    persen_lambat = lambat_ini / total_ini * 100 if total_ini else 0.0

    sebelumnya = per_tahun.loc[per_tahun["tahun"] == tahun - 1, "jumlah_kebakaran"]
    if len(sebelumnya):
        total_lalu = int(sebelumnya.iloc[0])
        selisih = total_ini - total_lalu
        delta_txt = f"{selisih:+,}".replace(",", ".") + " kejadian"
        if total_lalu:
            delta_txt += f" ({selisih / total_lalu * 100:+.1f}%)".replace(".", ",")
    else:
        delta_txt = None  # 2021: tidak ada tahun pembanding

    wilayah = "Seluruh Kota Semarang" if semua_dipilih else f"{len(kec_pilih)} kecamatan terpilih"
    st.subheader(f"Ringkasan {tahun} · {wilayah}")

    k1, k2, k3 = st.columns(3)
    k1.metric("Total kebakaran", fmt_int(total_ini))
    k2.metric(
        "Perubahan dari tahun sebelumnya",
        delta_txt.split(" (")[0] if delta_txt else "–",
        delta=delta_txt.split(" (")[1].rstrip(")") if delta_txt and " (" in delta_txt else None,
        delta_color="inverse",  # kenaikan kebakaran = buruk (merah)
        help="Dibanding tahun sebelumnya untuk kecamatan yang sama. Tidak tersedia untuk 2021.",
    )
    k3.metric(
        "Tertangani > 15 menit",
        f"{fmt_dec(persen_lambat)}%",
        help=f"{fmt_int(lambat_ini)} dari {fmt_int(total_ini)} kejadian. Angka kecil sensitif: "
        "beberapa kasus saja dapat mengubah persentase secara nyata.",
    )
    if tahun in (2021, 2022):
        st.info(
            "Angka 2021–2022 jauh lebih rendah daripada 2023–2025. Cara pencatatan mungkin berubah, "
            "jadi hati-hati membaca kenaikan sebagai kenaikan murni."
        )

    st.divider()

    # ---- Tren total kebakaran
    st.subheader("Tren total kebakaran 2021–2025")
    fig_tren = go.Figure()
    fig_tren.add_trace(
        go.Scatter(
            x=per_tahun["tahun"], y=per_tahun["jumlah_kebakaran"],
            mode="lines+markers+text", text=per_tahun["jumlah_kebakaran"],
            # label di bawah titik bila garis naik sesudahnya, supaya tidak tertimpa garis;
            # titik terakhir di kiri atas agar tidak tertimpa garis penanda tahun
            textposition=[
                "top left" if i == len(per_tahun) - 1
                else "bottom center" if v < per_tahun["jumlah_kebakaran"].iloc[i + 1]
                else "top center"
                for i, v in enumerate(per_tahun["jumlah_kebakaran"])
            ],
            name=wilayah, line=dict(color=WARNA_UTAMA, width=3),
        )
    )
    if not semua_dipilih:
        fig_tren.add_trace(
            go.Scatter(
                x=kota["tahun"], y=kota["jumlah_kebakaran"], mode="lines+markers",
                name="Seluruh kota (pembanding)", line=dict(color="gray", dash="dash"),
            )
        )
    fig_tren.add_vline(x=tahun, line_dash="dot", line_color="gray")
    fig_tren.update_layout(
        separators=",.",
        xaxis=dict(dtick=1, title="Tahun"), yaxis=dict(title="Jumlah kebakaran", rangemode="tozero"),
        margin=dict(t=30, b=10), legend=dict(orientation="h", y=-0.25),
    )
    st.plotly_chart(fig_tren, width="stretch")
    st.caption("Garis titik-titik vertikal menandai tahun yang dipilih di sidebar.")

# ---------------------------------------------------------------- Bar per kecamatan
with tab_dash:
    st.divider()
    st.subheader(f"Kebakaran per kecamatan, {tahun}")
    metrik = st.radio(
        "Ukuran",
        ["Jumlah kejadian", "Per 100 ribu penduduk"],
        horizontal=True,
        help="Per 100 ribu penduduk menyesuaikan perbedaan jumlah penduduk antar kecamatan.",
    )
    kolom_metrik = "jumlah_kebakaran" if metrik == "Jumlah kejadian" else "kebakaran_per_100rb_penduduk"
    label_metrik = "Jumlah kebakaran" if metrik == "Jumlah kejadian" else "Kebakaran per 100 ribu penduduk"

    data_bar = df_tahun.sort_values(kolom_metrik, ascending=True)
    fig_bar = px.bar(
        data_bar, x=kolom_metrik, y="kecamatan", orientation="h",
        text=kolom_metrik, color_discrete_sequence=[WARNA_UTAMA],
        labels={kolom_metrik: label_metrik, "kecamatan": ""},
        hover_data={"jumlah_kebakaran": True, "kebakaran_per_100rb_penduduk": ":.2f", "jumlah_penduduk": ":,"},
    )
    fig_bar.update_traces(textposition="outside", cliponaxis=False)
    fig_bar.update_layout(separators=",.", height=max(320, 28 * len(data_bar) + 80), margin=dict(t=20, b=10, r=40))
    st.plotly_chart(fig_bar, width="stretch")
    if metrik == "Per 100 ribu penduduk":
        st.caption(
            "Jumlah penduduk hanya tersedia untuk 2025 dan dipakai untuk semua tahun, "
            "sehingga angka per 100 ribu penduduk pada 2021–2024 hanyalah perkiraan."
        )

# ---------------------------------------------------------------- Waktu tanggap
with tab_dash:
    st.divider()
    st.subheader("Waktu tanggap per tahun: < 15 menit vs > 15 menit")
    wt = per_tahun.copy()
    # 0 kebakaran (mis. Mijen 2021) -> 0.0, bukan NaN, supaya tidak muncul "nan%"
    wt["persen_lambat"] = (
        wt["tertangani_lebih_15_menit"] / wt["jumlah_kebakaran"].where(wt["jumlah_kebakaran"] > 0) * 100
    ).fillna(0.0)
    fig_wt = go.Figure()
    fig_wt.add_bar(
        x=wt["tahun"], y=wt["tertangani_kurang_15_menit"], name="< 15 menit",
        marker_color=WARNA_CEPAT, text=wt["tertangani_kurang_15_menit"], textposition="inside",
    )
    fig_wt.add_bar(
        x=wt["tahun"], y=wt["tertangani_lebih_15_menit"], name="> 15 menit",
        marker_color=WARNA_LAMBAT, text=wt["tertangani_lebih_15_menit"], textposition="outside",
        customdata=wt["persen_lambat"],
        hovertemplate="Tahun %{x}<br>> 15 menit: %{y} kejadian (%{customdata:.1f}%)<extra></extra>",
    )
    fig_wt.update_layout(
        separators=",.",
        barmode="stack", xaxis=dict(dtick=1, title="Tahun"), yaxis=dict(title="Jumlah kebakaran"),
        margin=dict(t=30, b=10), legend=dict(orientation="h", y=-0.25),
    )
    st.plotly_chart(fig_wt, width="stretch")
    persen_txt = " · ".join(f"{int(r.tahun)}: {fmt_dec(r.persen_lambat)}%" for r in wt.itertuples())
    st.caption(f"Persentase tertangani > 15 menit — {persen_txt}. Angka tahun dengan kasus sedikit sensitif terhadap perubahan kecil.")

# ---------------------------------------------------------------- Scatter kepadatan
with tab_dash:
    st.divider()
    st.subheader(f"Kepadatan penduduk vs kebakaran per 100 ribu penduduk, {tahun}")
    fig_sc = px.scatter(
        df_tahun, x="kepadatan_jiwa_per_km2", y="kebakaran_per_100rb_penduduk",
        size="jumlah_kebakaran", size_max=35, text="kecamatan", color_discrete_sequence=[WARNA_UTAMA],
        labels={
            "kepadatan_jiwa_per_km2": "Kepadatan penduduk (jiwa/km²)",
            "kebakaran_per_100rb_penduduk": "Kebakaran per 100 ribu penduduk",
            "jumlah_kebakaran": "Jumlah kebakaran",
        },
        hover_name="kecamatan",
        hover_data={"kecamatan": False, "kepadatan_jiwa_per_km2": ":,.0f", "kebakaran_per_100rb_penduduk": ":.2f"},
    )
    # Label nama kecamatan hanya di hover supaya tidak bertumpuk; beri ruang di atas agar gelembung tidak terpotong
    fig_sc.update_traces(mode="markers", opacity=0.75)
    y_maks = df_tahun["kebakaran_per_100rb_penduduk"].max()
    fig_sc.update_layout(
        height=480, margin=dict(t=20, b=10), separators=",.",
        yaxis=dict(range=[0, (y_maks if y_maks > 0 else 1) * 1.2]),
        xaxis=dict(tickformat=",.0f"),
    )
    st.plotly_chart(fig_sc, width="stretch")
    st.caption(
        "Ukuran titik = jumlah kejadian. Kepadatan memakai data 2025 untuk semua tahun. "
        "Hubungan antar variabel hanya korelasi, bukan sebab-akibat; uji korelasinya ada di tab Interpretasi."
    )

# ---------------------------------------------------------------- Heatmap
with tab_dash:
    st.divider()
    st.subheader(f"Heatmap kecamatan × tahun ({label_metrik.lower()})")
    pivot = df.pivot(index="kecamatan", columns="tahun", values=kolom_metrik)
    pivot = pivot.loc[pivot.sum(axis=1).sort_values(ascending=False).index]
    fig_hm = px.imshow(
        pivot, text_auto=".0f" if kolom_metrik == "jumlah_kebakaran" else ".1f",
        color_continuous_scale="YlOrRd", aspect="auto",
        labels=dict(x="Tahun", y="", color=label_metrik),
    )
    fig_hm.update_xaxes(side="top", dtick=1)
    fig_hm.update_layout(separators=",.", height=max(360, 30 * len(pivot) + 100), margin=dict(t=40, b=10))
    st.plotly_chart(fig_hm, width="stretch")
    st.caption("Ukuran heatmap mengikuti pilihan di bagian bar chart. Urutan baris: total terbesar di atas.")

# ---------------------------------------------------------------- Tab Interpretasi
def perbaiki_tautan_relatif(teks: str) -> str:
    """Ubah tautan relatif di interpretasi.md (mis. ../data/..., grafik/...) menjadi tautan GitHub."""
    import posixpath
    import re

    def ganti(m):
        target = m.group(2)
        if target.startswith(("http://", "https://", "#", "mailto:")):
            return m.group(0)
        path = posixpath.normpath(posixpath.join("analysis", target))
        return f"{m.group(1)}({REPO_URL}/blob/main/{path})"

    return re.sub(r"(\[[^\]]*\])\(([^)\s]+)\)", ganti, teks)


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

# ---------------------------------------------------------------- Sumber & catatan
st.divider()
with st.expander("ℹ️ Sumber & catatan data", expanded=False):
    st.markdown(
        f"""
**Sumber data**
- Jumlah kebakaran dan waktu tanggap per kecamatan 2021–2025: **BPS Kota Semarang**, tabel
  [Jumlah Kejadian Kebakaran dan Penanganan Kebakaran Menurut Kecamatan di Kota Semarang](https://semarangkota.bps.go.id/id/statistics-table/2/MzA2IzI=/jumlah-kejadian-kebakaran-dan-penanganan-kebakaran-menurut-kecamatan-di-kota-semarang.html).
  Sumber asli: **Dinas Pemadam Kebakaran (Damkar) Kota Semarang**.
- Luas wilayah, jumlah penduduk, dan kepadatan per kecamatan (2025): **BPS Kota Semarang**, tabel
  [Jumlah Penduduk Menurut Kecamatan, Luas Wilayah, dan Kepadatan Penduduk](https://semarangkota.bps.go.id/id/statistics-table/2/NDgjMg==/jumlah-penduduk-menurut-kecamatan--luas-wilayah--dan-kepadatan-penduduk--jiwa-km2-.html).
- Rincian sumber dan pengecekan: [`data/raw/SUMBER_DATA.md`]({REPO_URL}/blob/main/data/raw/SUMBER_DATA.md).

**Catatan penting**
- Data penduduk dan kepadatan hanya tersedia untuk **2025**. Nilai per 100 ribu penduduk pada 2021–2024 adalah **perkiraan**.
- Angka **2021–2022 jauh lebih rendah** daripada 2023–2025. Cara pencatatan mungkin berubah, jadi kenaikan belum tentu kenaikan murni.
- Data tidak memuat bulan, jenis objek, maupun penyebab kebakaran, sehingga penyebab lonjakan 2023 tidak dapat dibuktikan dari tabel ini.
- Persentase > 15 menit pada tahun atau kecamatan dengan kasus sedikit (mis. 2025: 2 dari 275) sangat sensitif.
- Jangan memakai tabel BPS Provinsi Jawa Tengah untuk Kota Semarang (hanya 5 kejadian pada 2025); cakupannya berbeda.

Kode dan data: [{REPO_URL}]({REPO_URL})
        """
    )
    with st.expander("Lihat data olahan"):
        st.dataframe(df, width="stretch", hide_index=True)

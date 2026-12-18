"""Dashboard Pola Kebakaran Kota Semarang 2021-2025 (Lab Sains Data).

Data: data/processed/ (diolah Rafi), interpretasi: analysis/interpretasi.md (Fandi),
dashboard versi pertama: Alfatiha; fitur peta, pos Damkar, profil, dan beranda: Rafi.
Jalankan lokal: streamlit run app.py
"""

import streamlit as st

st.set_page_config(
    page_title="Pola Kebakaran Kota Semarang 2021–2025",
    page_icon=":material/local_fire_department:",
    layout="wide",
)

halaman = st.navigation(
    [
        st.Page("halaman/beranda.py", title="Beranda", icon=":material/home:", default=True),
        st.Page("halaman/peta.py", title="Peta Kecamatan", icon=":material/map:"),
        st.Page("halaman/pos_damkar.py", title="Pos Damkar", icon=":material/fire_truck:"),
        st.Page("halaman/profil.py", title="Profil Kecamatan", icon=":material/location_city:"),
        st.Page("halaman/tren.py", title="Tren & Waktu Tanggap", icon=":material/monitoring:"),
        st.Page("halaman/metodologi.py", title="Interpretasi & Sumber", icon=":material/menu_book:"),
    ]
)

st.sidebar.caption(
    "Proyek kelompok Lab Sains Data · S1 Bisnis Digital FEB Undip\n\n"
    "Data: BPS Kota Semarang (sumber asli Damkar Kota Semarang)"
)
halaman.run()

"""Titik masuk aplikasi: pengaturan halaman, gaya, logo, menu, dan info di sidebar.

Jalankan dari folder utama proyek:
    streamlit run app/app.py

Isi tiap halaman ada di app/halaman/. Untuk menambah halaman baru, buat file-nya di
app/halaman/ lalu daftarkan di HALAMAN di bawah.

Catatan: foldernya sengaja BUKAN bernama "pages". Kalau bernama "pages", Streamlit
memakai mode lama yang menjalankan halaman tanpa melewati file ini, sehingga gaya,
logo, dan import `src` tidak terpasang.
"""

import sys
from pathlib import Path

import streamlit as st

from tampilan import pasang_gaya

APP_DIR = Path(__file__).resolve().parent
ROOT = APP_DIR.parent

# Supaya halaman bisa `from src.preprocessing import ...` (fungsi yang SAMA dengan notebook).
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Wajib dipanggil paling awal, sebelum perintah st.* lainnya.
st.set_page_config(
    page_title="Cek Clickbait",
    page_icon=str(APP_DIR / "assets" / "ikon.svg"),
    layout="wide",
)
pasang_gaya()
st.logo(
    str(APP_DIR / "assets" / "logo.svg"),
    icon_image=str(APP_DIR / "assets" / "ikon.svg"),
    size="large",
)

# (file, judul di menu, ikon outline). Daftar ikon: https://fonts.google.com/icons
HALAMAN = [
    ("halaman/beranda.py", "Beranda", ":material/home:"),
    ("halaman/1_Cek_Judul.py", "Cek Judul", ":material/manage_search:"),      # Anggota 4
    ("halaman/2_Analisis_Topik.py", "Analisis Topik", ":material/hub:"),      # Anggota 3
    ("halaman/3_Tentang_Model.py", "Tentang Model", ":material/insights:"),   # Anggota 2
]

# Halaman yang file-nya belum dibuat dilewati, jadi aplikasi tetap jalan
# walaupun bagian anggota lain belum selesai.
menu = [
    st.Page(str(APP_DIR / file), title=judul, icon=ikon, default=(i == 0))
    for i, (file, judul, ikon) in enumerate(HALAMAN)
    if (APP_DIR / file).exists()
]
# Daftar biasa (bukan dict) supaya menu tampil langsung tanpa judul grup yang bisa dilipat.
st.navigation(menu).run()

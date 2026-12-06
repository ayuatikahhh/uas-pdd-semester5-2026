"""Halaman Beranda: ringkasan proyek dalam satu layar (tanpa scroll di laptop).

Susunan:
    atas  (12 kolom): banner selebar penuh
    kiri  (7 kolom) : 3 kartu angka, lalu "Apa itu clickbait?" & "Cara kerja" berdampingan
    kanan (5 kolom) : Tim pengembang, Sumber dataset
Panel terakhir di tiap area memanjang sampai bawah layar.
"""

from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

from tampilan import html_banner, html_berita, html_langkah_baris, html_statistik

# app/halaman/beranda.py -> naik 2 folder = folder utama proyek
ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "processed" / "main_preprocessed.csv"

TIM = [
    ("Mutia Umniati Z", "Data & Preprocessing"),
    ("Safira Dwita Ramadhani", "Model Klasifikasi"),
    ("Rizky Maulidia Salsabilla", "Clustering"),
    ("Ayu Atikah", "Aplikasi & Deployment"),
]


# @st.cache_data = "ingat hasilnya". Streamlit menjalankan ulang halaman setiap kali
# pengguna berinteraksi; tanpa cache, CSV akan dibaca ulang terus-menerus.
@st.cache_data
def muat_data() -> pd.DataFrame:
    return pd.read_csv(DATA_PATH)


def angka(n: float) -> str:
    """Format angka gaya Indonesia: 14960 -> 14.960"""
    return f"{n:,.0f}".replace(",", ".")


def persen(x: float) -> str:
    """0.4196 -> 42,0%"""
    return f"{x * 100:.1f}%".replace(".", ",")


# ---------------------------------------------------------------- Kartu angka
if DATA_PATH.exists():
    df = muat_data()
    jumlah = len(df)
    clickbait = int(df["target"].sum())
    sepakat = int((df["label_score"].abs() == 3).sum())
    stat = [
        html_statistik("Judul berita", angka(jumlah), "CLICK-ID", "12 portal", gelap=True),
        html_statistik("Clickbait", persen(clickbait / jumlah), "dari total",
                       f"{angka(clickbait)} judul", "oranye"),
        html_statistik("Disepakati 3 anotator", angka(sepakat), "paling andal",
                       persen(sepakat / jumlah), "hijau"),
    ]
else:
    stat = [html_statistik("Data", "Belum tersedia", "jalankan notebook preprocessing", gelap=True)]

# ---------------------------------------------------------------- Panel: Apa itu clickbait?
contoh = "".join([
    html_berita("Viral! Driver Ojol di Bekasi Antar Pesanan Makanan Pakai Sepeda", True),
    html_berita("Pikap Tabrak Rumah di Kebon Jeruk, 2 Penghuni Terluka", False),
])
panel_clickbait = (
    '<div class="cb-kartu cb-panel"><h3>Apa itu clickbait?</h3>'
    "<p>Judul yang sengaja memancing rasa penasaran, misalnya dengan kata "
    "<i>viral</i>, <i>ternyata</i>, atau <i>inilah</i>.</p>"
    f'<div class="cb-grid" style="margin:0">{contoh}</div></div>'
)

# ---------------------------------------------------------------- Panel: Cara kerja
langkah = "".join([
    html_langkah_baris("ketik", "Ketik judul sekali", "Tulis judul berita di menu Cek Judul."),
    html_langkah_baris("proses", "Dua model bekerja", "Satu menilai clickbait, satu mengenali topik."),
    html_langkah_baris("grafik", "Lihat hasil", "Clickbait atau bukan, keyakinan, dan topiknya."),
])
panel_cara_kerja = f'<div class="cb-kartu cb-panel"><h3>Cara kerja</h3><p>Dari judul sampai hasil.</p>{langkah}</div>'

# ---------------------------------------------------------------- Panel: Tim pengembang
baris_tim = "".join(
    f'<tr><td>{escape(nama)}</td><td class="pudar kanan">{escape(peran)}</td></tr>'
    for nama, peran in TIM
)
panel_tim = (
    '<div class="cb-kartu cb-panel"><h3>Tim pengembang</h3>'
    "<p>D4 TRPL Sekolah Vokasi UGM, 2026/2027.</p>"
    f'<table class="cb-tabel"><tr><th>Nama</th><th style="text-align:right">Peran</th></tr>{baris_tim}</table></div>'
)

# ---------------------------------------------------------------- Panel: Sumber dataset
panel_sumber = (
    '<div class="cb-kartu cb-panel cb-tumbuh"><h3 style="margin-bottom:0.75rem">Sumber</h3>'
    '<table class="cb-tabel">'
    '<tr><td class="pudar">Dataset</td><td>CLICK-ID, '
    '<a href="https://data.mendeley.com/datasets/k42j7x2kpn">Mendeley Data</a></td></tr>'
    '<tr><td class="pudar">Paper</td><td>William &amp; Sari (2020), <i>Data in Brief</i> 32, 106231</td></tr>'
    '<tr><td class="pudar">DOI</td><td>'
    '<a href="https://doi.org/10.1016/j.dib.2020.106231">10.1016/j.dib.2020.106231</a></td></tr>'
    '<tr><td class="pudar">Lisensi</td><td>CC BY 4.0</td></tr>'
    '<tr><td class="pudar">GitHub</td><td>'
    '<a href="https://github.com/ayuatikahhh/uas-pdd-semester5-2026">ayuatikahhh/uas-pdd-semester5-2026</a></td></tr>'
    "</table></div>"
)

# ---------------------------------------------------------------- Susunan dashboard
banner = html_banner(
    "Deteksi Judul Berita Clickbait",
    "Cek apakah sebuah judul berita berbahasa Indonesia termasuk clickbait, "
    "lengkap dengan tingkat keyakinan model dan topik beritanya.",
    label_atas="Praktikum Penambangan Data · UGM",
)

st.html(
    '<div class="cb-dash penuh">'
    f'<div class="span-12">{banner}</div>'
    '<div class="span-7 cb-kolom">'
    f'<div class="cb-grid k3" style="margin:0">{"".join(stat)}</div>'
    f'<div class="cb-grid k2 cb-tumbuh" style="margin:0">{panel_clickbait}{panel_cara_kerja}</div>'
    "</div>"
    '<div class="span-5 cb-kolom">'
    f"{panel_tim}{panel_sumber}"
    "</div>"
    "</div>"
)

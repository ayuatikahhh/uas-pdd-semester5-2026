"""Halaman Analisis Topik: pengelompokan topik judul berita (K-Means) & tingkat clickbait.

Data & model berasal dari notebook 03_clustering.ipynb (Anggota 3), dibaca dari:
    models/kmeans.pkl           -> pipeline TF-IDF (tanpa stopword) + K-Means
    models/cluster_info.json    -> metadata cluster, nama topik, & kata kunci dominan
    models/cluster_summary.csv  -> jumlah judul dan persentase clickbait tiap topik

Susunan satu layar (tanpa scroll di laptop):
    kiri  (7 kolom): 3 kartu statistik ringkas + grafik proporsi clickbait & volume per topik
    kanan (5 kolom): kata kunci & contoh judul per topik + simulasi cek topik judul baru
"""

import json
from html import escape
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from src.preprocessing import fix_encoding_artifacts, normalize_title, to_no_symbol
from tampilan import banner, chip, html_berita, html_statistik, kartu_pesan

ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = ROOT / "models"
KMEANS_PATH = MODEL_DIR / "kmeans.pkl"
INFO_PATH = MODEL_DIR / "cluster_info.json"
SUMMARY_PATH = MODEL_DIR / "cluster_summary.csv"


@st.cache_resource
def muat_kmeans():
    if not KMEANS_PATH.exists():
        return None
    return joblib.load(KMEANS_PATH)


@st.cache_data
def muat_ringkasan() -> tuple[dict, pd.DataFrame]:
    info = json.loads(INFO_PATH.read_text(encoding="utf-8"))
    summary = pd.read_csv(SUMMARY_PATH)
    return info, summary


def persen(x: float, desimal: int = 1) -> str:
    return f"{x * 100:.{desimal}f}%".replace(".", ",")


def angka(n: int) -> str:
    return f"{int(n):,}".replace(",", ".")


def bersihkan_untuk_topik(judul: str) -> str:
    return to_no_symbol(fix_encoding_artifacts(normalize_title(judul)))


# ------------------------------------------------------------------ Banner
banner(
    "Analisis Topik",
    "Pengelompokan 14.960 judul berita menggunakan K-Means untuk melihat distribusi topik "
    "dan topik mana yang paling sering memakai judul clickbait.",
    label_atas="Praktikum Penambangan Data · UGM",
)

if not INFO_PATH.exists() or not SUMMARY_PATH.exists():
    kartu_pesan(
        "proses",
        "Hasil clustering belum tersedia",
        "Jalankan notebook <code>03_clustering.ipynb</code> untuk membuat "
        "<code>models/kmeans.pkl</code>, <code>models/cluster_info.json</code>, dan "
        "<code>models/cluster_summary.csv</code>.",
        besar=True,
    )
    st.stop()

info, df_topik = muat_ringkasan()
df_urut = df_topik.sort_values("persen_clickbait", ascending=False).reset_index(drop=True)
top_tertinggi = df_urut.iloc[0]
top_terbanyak = df_topik.sort_values("jumlah_judul", ascending=False).iloc[0]

# ------------------------------------------------------------------ Kolom Kiri (Statistik & Grafik)
kartu_stat_html = "".join([
    html_statistik(
        "Jumlah topik",
        f"{info['n_clusters']} cluster",
        "K-Means + TF-IDF",
        gelap=True,
    ),
    html_statistik(
        "Paling sering clickbait",
        persen(top_tertinggi["persen_clickbait"]),
        top_tertinggi["topik"],
    ),
    html_statistik(
        "Topik terbesar",
        angka(top_terbanyak["jumlah_judul"]),
        top_terbanyak["topik"],
    ),
])

baris_topik_html = []
for idx, row in df_urut.iterrows():
    rasio = float(row["persen_clickbait"])
    warna_chip = "oranye" if rasio >= 0.45 else ("ungu" if rasio >= 0.35 else "hijau")
    warna_bar = "#F08C2E" if rasio >= 0.45 else "#6D4AE8"
    kata_list = [k.strip() for k in str(row["kata_kunci"]).split(",")[:4] if k.strip()]
    chips_kata = "".join(chip(k, "ungu") for k in kata_list)

    baris_topik_html.append(
        f'<div style="padding:0.55rem 0; border-top:{"none" if idx == 0 else "1px solid #F0EDFA"};">'
        f'<div style="display:flex; justify-content:space-between; align-items:center; gap:0.5rem; margin-bottom:0.25rem;">'
        f'<span style="font-size:0.9rem; font-weight:700; color:#1F1A33;">{escape(row["topik"])}</span>'
        f'<span>{chip(f"{persen(rasio)} clickbait", warna_chip)}'
        f'<span style="font-size:0.76rem; font-weight:600; color:#6B6880;">{angka(row["jumlah_judul"])} judul</span></span>'
        f"</div>"
        f'<div class="cb-bar" style="margin-bottom:0.35rem; height:0.48rem;">'
        f'<div style="width:{rasio * 100:.1f}%; background:{warna_bar};"></div></div>'
        f"<div>{chips_kata}</div>"
        f"</div>"
    )

kiri_html = f"""
<div class="cb-kolom isi-penuh">
  <div class="cb-grid k3" style="margin:0;">{kartu_stat_html}</div>
  <div class="cb-kartu cb-panel cb-tumbuh">
    <h3>Proporsi clickbait per topik</h3>
    <p>Diurutkan dari topik dengan persentase clickbait tertinggi hingga terendah.</p>
    {"".join(baris_topik_html)}
  </div>
</div>
"""

# ------------------------------------------------------------------ Layout 2 Kolom
kiri, kanan = st.columns([7, 5], gap="small")

with kiri:
    st.html(kiri_html)

with kanan:
    # Kartu 1: Simulasi cek topik dari judul yang diketik pengguna
    with st.container(key="kartu_cek_topik"):
        st.markdown("**Cek topik judul berita**")
        judul_uji = st.text_input(
            "Judul berita",
            placeholder="Contoh: Harga Cabai Rawit Melonjak Jelang Akhir Tahun",
            label_visibility="collapsed",
        )
        model_km = muat_kmeans()
        if judul_uji.strip():
            if model_km is None:
                st.caption("File models/kmeans.pkl belum ditemukan.")
            else:
                teks_bersih = bersihkan_untuk_topik(judul_uji.strip())
                cid = int(model_km.predict([teks_bersih])[0])
                info_cluster = df_topik[df_topik["cluster"] == cid].iloc[0]
                nama_topik = info_cluster["topik"]
                rasio_topik = float(info_cluster["persen_clickbait"])
                kw_topik = "".join(
                    chip(k.strip(), "ungu")
                    for k in str(info_cluster["kata_kunci"]).split(",")[:5]
                    if k.strip()
                )
                st.html(
                    f'<div style="background:#FAF9FE; border:1px solid #ECE8F8; border-radius:0.85rem; padding:0.75rem 0.9rem; margin-top:0.25rem;">'
                    f'<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.35rem;">'
                    f'<span style="font-size:0.78rem; font-weight:600; color:#6B6880;">Masuk kategori</span>'
                    f'{chip(f"Rata-rata {persen(rasio_topik)} clickbait", "oranye" if rasio_topik >= 0.45 else "hijau")}'
                    f"</div>"
                    f'<p style="font-size:1.05rem; font-weight:800; color:#2A1748; margin:0 0 0.45rem;">{escape(nama_topik)}</p>'
                    f"<div>{kw_topik}</div>"
                    f"</div>"
                )
        else:
            st.caption("Ketik judul berita di atas untuk melihat kelompok topiknya secara langsung.")

    # Kartu 2: Detail contoh judul pada topik yang dipilih
    with st.container(key="kartu_detail_topik"):
        pilihan_topik = st.selectbox(
            "Lihat contoh judul pada topik",
            options=df_urut["topik"].tolist(),
        )
        detail = df_urut[df_urut["topik"] == pilihan_topik].iloc[0]
        contoh_html = ""
        if pd.notna(detail["contoh_clickbait"]) and str(detail["contoh_clickbait"]).strip():
            contoh_html += html_berita(str(detail["contoh_clickbait"]), True)
        if pd.notna(detail["contoh_bukan"]) and str(detail["contoh_bukan"]).strip():
            contoh_html += html_berita(str(detail["contoh_bukan"]), False)

        st.html(
            f'<div style="display:flex; flex-direction:column; gap:0.55rem; margin-top:0.25rem;">'
            f"{contoh_html}"
            f'<p style="font-size:0.76rem; color:#6B6880; margin:0.2rem 0 0;">'
            f'Total <b>{angka(detail["jumlah_judul"])}</b> judul ({angka(detail["jumlah_clickbait"])} clickbait, '
            f'{angka(detail["jumlah_bukan_clickbait"])} bukan clickbait).</p>'
            f"</div>"
        )
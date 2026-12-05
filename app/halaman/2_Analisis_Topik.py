"""Halaman Analisis Topik: pengelompokan topik judul berita (K-Means) & tingkat clickbait.

Data & model berasal dari notebook 03_clustering.ipynb (Anggota 3), dibaca dari:
    models/kmeans.pkl           -> pipeline TF-IDF -> TruncatedSVD -> Normalizer -> K-Means
    models/cluster_info.json    -> metadata cluster (jumlah topik, total judul, rata-rata clickbait)
    models/cluster_summary.csv  -> jumlah judul, persentase clickbait, kata kunci & contoh per topik
    models/cluster_peta.csv     -> koordinat t-SNE 2.000 judul untuk peta topik (opsional)

Susunan satu layar (tanpa scroll di laptop):
    kiri  (7 kolom): 3 kartu statistik ringkas + proporsi clickbait per topik
    kanan (5 kolom): cek topik judul baru + contoh judul per topik + tombol peta topik
"""

import json
from html import escape
from pathlib import Path

import altair as alt
import joblib
import pandas as pd
import streamlit as st

from src.preprocessing import fix_encoding_artifacts, normalize_title, to_no_symbol
from tampilan import banner, chip, html_statistik, kartu_pesan

ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = ROOT / "models"
KMEANS_PATH = MODEL_DIR / "kmeans.pkl"
INFO_PATH = MODEL_DIR / "cluster_info.json"
SUMMARY_PATH = MODEL_DIR / "cluster_summary.csv"
PETA_PATH = MODEL_DIR / "cluster_peta.csv"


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


@st.cache_data
def muat_peta() -> pd.DataFrame | None:
    if not PETA_PATH.exists():
        return None
    return pd.read_csv(PETA_PATH)


def persen(x: float, desimal: int = 1) -> str:
    return f"{x * 100:.{desimal}f}%".replace(".", ",")


def angka(n: int) -> str:
    return f"{int(n):,}".replace(",", ".")


def bersihkan_untuk_topik(judul: str) -> str:
    """Langkah yang SAMA dengan kolom text_no_symbol saat model clustering dilatih."""
    return to_no_symbol(fix_encoding_artifacts(normalize_title(judul)))


def warna_rasio(rasio: float, rata_rata: float) -> str:
    """Satu aturan warna untuk semua tempat: oranye = di atas rata-rata, hijau = di bawahnya."""
    return "oranye" if rasio >= rata_rata else "hijau"


def html_contoh(judul: str, clickbait: bool) -> str:
    """Contoh judul versi ringkas (label sebaris dengan judul) supaya kolom kanan muat satu layar."""
    label = chip("Clickbait", "oranye") if clickbait else chip("Bukan clickbait", "hijau")
    return (
        '<div style="background:#FAF9FE; border:1px solid #F0EDFA; border-radius:0.75rem; padding:0.5rem 0.75rem;">'
        f'<p style="font-size:0.84rem; font-weight:600; line-height:1.45; color:#1F1A33; margin:0;">'
        f"{label} {escape(judul)}</p></div>"
    )


def daftar_kata(teks: str, jumlah: int) -> list[str]:
    return [k.strip() for k in str(teks).split(",")[:jumlah] if k.strip()]


@st.dialog("Peta topik judul berita", width="large")
def tampilkan_peta(peta: pd.DataFrame) -> None:
    st.caption(
        "Setiap titik adalah satu judul (2.000 judul acak), warnanya menunjukkan topik hasil K-Means. "
        "Posisi dihitung dengan t-SNE agar judul yang mirip berdekatan. Peta ini hanya gambaran: "
        "jarak antar-kelompok tidak bisa dibaca sebagai ukuran yang tepat. Arahkan kursor ke titik untuk melihat judulnya."
    )
    grafik = (
        alt.Chart(peta)
        .mark_circle(size=22, opacity=0.75)
        .encode(
            x=alt.X("x:Q", axis=None),
            y=alt.Y("y:Q", axis=None),
            color=alt.Color("topik:N", legend=alt.Legend(orient="bottom", columns=3, title=None, labelLimit=260)),
            tooltip=[alt.Tooltip("topik:N", title="Topik"), alt.Tooltip("judul:N", title="Judul")],
        )
        .properties(height=460)
    )
    st.altair_chart(grafik, width="stretch")


def cek_topik(df_topik: pd.DataFrame) -> None:
    """Dijalankan saat judul di kotak Cek topik berubah: tebak topik, lalu pilih topik itu di dropdown."""
    judul = st.session_state.judul_topik.strip()
    if not judul:
        st.session_state.hasil_topik = None
        return
    teks_bersih = bersihkan_untuk_topik(judul)
    if not teks_bersih:
        st.session_state.hasil_topik = "simbol"
        return
    model_km = muat_kmeans()
    if model_km is None:
        st.session_state.hasil_topik = "tanpa_model"
        return
    cid = int(model_km.predict([teks_bersih])[0])
    baris = df_topik[df_topik["cluster"] == cid].iloc[0]
    st.session_state.hasil_topik = {
        "topik": baris["topik"],
        "rasio": float(baris["persen_clickbait"]),
        "pendek": len(teks_bersih.split()) < 3,
    }
    st.session_state.pilih_topik = baris["topik"]


# ------------------------------------------------------------------ Data
if not INFO_PATH.exists() or not SUMMARY_PATH.exists():
    banner("Analisis Topik", "Pengelompokan topik judul berita menggunakan K-Means.",
           label_atas="Praktikum Penambangan Data · UGM")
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
rata_rata = float(info.get("overall_clickbait_rate", df_topik["jumlah_clickbait"].sum()
                           / df_topik["jumlah_judul"].sum()))
df_urut = df_topik.sort_values("persen_clickbait", ascending=False).reset_index(drop=True)
top_tertinggi = df_urut.iloc[0]
top_terendah = df_urut.iloc[-1]

# ------------------------------------------------------------------ Banner
banner(
    "Analisis Topik",
    f"Pengelompokan {angka(info['total_headlines'])} judul berita menjadi {info['n_clusters']} topik "
    "menggunakan K-Means, untuk melihat topik mana yang paling sering memakai judul clickbait.",
    label_atas="Praktikum Penambangan Data · UGM",
)

# ------------------------------------------------------------------ Kolom Kiri (Statistik & Proporsi)
kartu_stat_html = "".join([
    html_statistik(
        "Jumlah topik",
        f"{info['n_clusters']} topik",
        "K-Means + SVD",
        gelap=True,
    ),
    html_statistik(
        "Paling sering clickbait",
        persen(top_tertinggi["persen_clickbait"]),
        top_tertinggi["topik"],
    ),
    html_statistik(
        "Paling jarang clickbait",
        persen(top_terendah["persen_clickbait"]),
        top_terendah["topik"],
    ),
])

# Satu baris per topik: nama | batang | persen | jumlah judul (kata kunci muncul saat kursor di atas nama)
baris_topik_html = []
for idx, row in df_urut.iterrows():
    rasio = float(row["persen_clickbait"])
    warna = warna_rasio(rasio, rata_rata)
    warna_bar = "#F08C2E" if warna == "oranye" else "#37B24D"
    kata = escape(", ".join(daftar_kata(row["kata_kunci"], 6)), quote=True)

    baris_topik_html.append(
        f'<div title="Kata kunci: {kata}" style="display:grid; grid-template-columns:minmax(0,1.5fr) minmax(0,1fr) 4.6rem 4.4rem; '
        f'align-items:center; gap:0.7rem; padding:0.36rem 0; '
        f'border-top:{"none" if idx == 0 else "1px solid #F0EDFA"};">'
        f'<span style="font-size:0.86rem; font-weight:700; color:#1F1A33; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">'
        f'{escape(row["topik"])}</span>'
        f'<div class="cb-bar" style="margin:0; height:0.42rem;">'
        f'<div style="width:{rasio * 100:.1f}%; background:{warna_bar};"></div></div>'
        f'<span style="font-size:0.84rem; font-weight:700; color:{warna_bar}; text-align:right;">{persen(rasio)}</span>'
        f'<span style="font-size:0.74rem; font-weight:600; color:#6B6880; text-align:right;">{angka(row["jumlah_judul"])} judul</span>'
        f"</div>"
    )

kiri_html = f"""
<div class="cb-kolom isi-penuh">
  <div class="cb-grid k3" style="margin:0;">{kartu_stat_html}</div>
  <div class="cb-kartu cb-panel cb-tumbuh">
    <h3>Proporsi clickbait per topik</h3>
    <p>Oranye = di atas rata-rata seluruh data ({persen(rata_rata)}), hijau = di bawahnya.</p>
    {"".join(baris_topik_html)}
  </div>
</div>
"""

# ------------------------------------------------------------------ Layout 2 Kolom
kiri, kanan = st.columns([7, 5], gap="small")

with kiri:
    st.html(kiri_html)

with kanan:
    # Kartu 1: cek topik dari judul yang diketik pengguna.
    # Topik hasil cek otomatis dipilih di dropdown kartu 2, jadi kata kunci & contohnya langsung tampil.
    with st.container(key="kartu_cek_topik"):
        st.text_input(
            "**Cek topik judul berita**",
            key="judul_topik",
            placeholder="Contoh: Harga Cabai Rawit Melonjak Jelang Akhir Tahun",
            on_change=cek_topik,
            args=(df_topik,),
        )
        hasil = st.session_state.get("hasil_topik")
        if hasil == "simbol":
            st.caption("Judul hanya berisi simbol. Tulis judul berita dengan kata-kata.")
        elif hasil == "tanpa_model":
            st.caption("File models/kmeans.pkl belum ditemukan.")
        elif isinstance(hasil, dict):
            label_rasio = chip(f"{persen(hasil['rasio'])} clickbait", warna_rasio(hasil["rasio"], rata_rata))
            st.html(
                '<div style="display:flex; justify-content:space-between; align-items:center; gap:0.5rem; '
                'background:#FAF9FE; border:1px solid #ECE8F8; border-radius:0.75rem; padding:0.5rem 0.75rem;">'
                f'<span style="font-size:0.86rem; color:#6B6880;">Topik '
                f'<b style="color:#2A1748;">{escape(hasil["topik"])}</b></span>'
                f'<span style="flex-shrink:0; white-space:nowrap;">{label_rasio}</span></div>'
            )
            if hasil["pendek"]:
                st.caption("Judul sangat pendek, jadi topiknya bisa kurang tepat.")

    # Kartu 2: kata kunci & contoh judul yang paling mewakili topik yang dipilih
    with st.container(key="kartu_detail_topik"):
        pilihan_topik = st.selectbox(
            "Kata kunci & contoh judul per topik",
            options=df_urut["topik"].tolist(),
            key="pilih_topik",
        )
        detail = df_urut[df_urut["topik"] == pilihan_topik].iloc[0]
        contoh_html = "<div>" + "".join(chip(k, "ungu") for k in daftar_kata(detail["kata_kunci"], 4)) + "</div>"
        for kolom, clickbait in [("contoh_clickbait", True), ("contoh_bukan", False)]:
            if pd.notna(detail[kolom]) and str(detail[kolom]).strip():
                contoh_html += html_contoh(str(detail[kolom]), clickbait)

        st.html(
            f'<div style="display:flex; flex-direction:column; gap:0.45rem;">'
            f"{contoh_html}"
            f"</div>"
        )

        peta = muat_peta()
        if peta is not None and st.button("Lihat peta topik", icon=":material/scatter_plot:", width="stretch"):
            tampilkan_peta(peta)

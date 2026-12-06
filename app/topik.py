"""Model topik (K-Means) yang dipakai bersama oleh halaman Cek Judul dan Analisis Topik.

Satu judul cukup diketik sekali di Cek Judul: halaman itu memanggil `tebak_topik()` bersamaan
dengan model clickbait, lalu menyimpan hasilnya di st.session_state.hasil. Halaman Analisis Topik
membaca hasil yang sama untuk menyorot topik judul terakhir, tanpa input ulang.

File yang dibaca (dibuat notebook 03_clustering.ipynb):
    models/kmeans.pkl           -> pipeline TF-IDF -> TruncatedSVD -> Normalizer -> K-Means
    models/cluster_info.json    -> metadata (jumlah topik, total judul, rata-rata clickbait)
    models/cluster_summary.csv  -> nama topik, jumlah judul, persen clickbait, kata kunci, contoh
"""

import json
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from src.preprocessing import fix_encoding_artifacts, normalize_title, to_no_symbol

MODEL_DIR = Path(__file__).resolve().parents[1] / "models"
KMEANS_PATH = MODEL_DIR / "kmeans.pkl"
INFO_PATH = MODEL_DIR / "cluster_info.json"
SUMMARY_PATH = MODEL_DIR / "cluster_summary.csv"
PETA_PATH = MODEL_DIR / "cluster_peta.csv"

HALAMAN_CEK = "halaman/1_Cek_Judul.py"
HALAMAN_TOPIK = "halaman/2_Analisis_Topik.py"


def tersedia() -> bool:
    return KMEANS_PATH.exists() and INFO_PATH.exists() and SUMMARY_PATH.exists()


@st.cache_resource
def muat_kmeans():
    if not KMEANS_PATH.exists():
        return None
    return joblib.load(KMEANS_PATH)


@st.cache_data
def muat_ringkasan() -> tuple[dict, pd.DataFrame]:
    info = json.loads(INFO_PATH.read_text(encoding="utf-8"))
    return info, pd.read_csv(SUMMARY_PATH)


@st.cache_data
def muat_peta() -> pd.DataFrame | None:
    if not PETA_PATH.exists():
        return None
    return pd.read_csv(PETA_PATH)


def rata_rata_clickbait(info: dict, summary: pd.DataFrame) -> float:
    if "overall_clickbait_rate" in info:
        return float(info["overall_clickbait_rate"])
    return float(summary["jumlah_clickbait"].sum() / summary["jumlah_judul"].sum())


def bersihkan(judul: str) -> str:
    """Langkah yang SAMA dengan kolom text_no_symbol saat model topik dilatih."""
    return to_no_symbol(fix_encoding_artifacts(normalize_title(judul)))


def tebak_topik(judul: str) -> dict | None:
    """Topik sebuah judul beserta konteksnya, atau None kalau model/teks tidak tersedia.

    Hasil: {"nama", "rasio" (persen clickbait di topik itu, 0-1), "rata_rata" (seluruh data),
            "pendek" (judul < 3 kata)}
    """
    if not tersedia():
        return None
    teks = bersihkan(judul)
    model = muat_kmeans()
    if not teks or model is None:
        return None
    info, summary = muat_ringkasan()
    cid = int(model.predict([teks])[0])
    baris = summary[summary["cluster"] == cid]
    if baris.empty:
        return None
    baris = baris.iloc[0]
    return {
        "nama": str(baris["topik"]),
        "rasio": float(baris["persen_clickbait"]),
        "rata_rata": rata_rata_clickbait(info, summary),
        "pendek": len(teks.split()) < 3,
    }

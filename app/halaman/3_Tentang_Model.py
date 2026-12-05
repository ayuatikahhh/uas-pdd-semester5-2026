"""Halaman Tentang Model: model yang dipakai aplikasi, seberapa akurat, dan perbandingannya.

Isi & angka berasal dari notebook 02_klasifikasi (Anggota 2), dibaca dari:
    models/model_info.json       -> model terpilih + hasil pada data uji
    models/model_comparison.csv  -> hasil 5-fold cross-validation semua percobaan

Susunan satu layar (tanpa scroll di laptop):
    kiri  (7 kolom): 4 kartu metrik data uji, lalu perbandingan 3 algoritma
    kanan (5 kolom): confusion matrix, detail model, tombol tabel lengkap
"""

import json
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

from tampilan import banner, chip, html_statistik, kartu_pesan

ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = ROOT / "models"
INFO_PATH = MODEL_DIR / "model_info.json"
COMPARISON_PATH = MODEL_DIR / "model_comparison.csv"
TUNING_PATH = MODEL_DIR / "model_tuning.csv"         # ada kalau notebook memakai tahap tuning

PENJELASAN = {
    "Naive Bayes": "Menghitung peluang dari kemunculan tiap kata.",
    "Logistic Regression": "Memberi bobot tiap kata, lalu menjumlahkannya.",
    "SVM": "Mencari batas pemisah terlebar antara dua kelas.",
}
NAMA_PANJANG = {"SVM": "Linear SVM"}


@st.cache_data
def muat_hasil() -> tuple[dict, pd.DataFrame]:
    info = json.loads(INFO_PATH.read_text(encoding="utf-8"))
    return info, pd.read_csv(COMPARISON_PATH)


def persen(x: float, desimal: int = 1) -> str:
    """0.7707 -> '77,1%' (gaya Indonesia)."""
    return f"{x * 100:.{desimal}f}%".replace(".", ",")


def angka(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def tampilkan_tabel(data: pd.DataFrame) -> None:
    tabel = data.rename(columns={"Fitur": "Versi teks", "Model": "Algoritma"}).copy()
    metrik = ["Accuracy", "Precision", "Recall", "F1-Score"]
    tabel[metrik] = tabel[metrik] * 100
    st.dataframe(
        tabel,
        hide_index=True,
        width="stretch",
        column_config={m: st.column_config.NumberColumn(m, format="%.1f%%") for m in metrik},
    )


@st.dialog("Semua hasil percobaan", width="large")
def tabel_lengkap(perbandingan: pd.DataFrame) -> None:
    st.caption("Semua nilai adalah rata-rata 5-fold cross-validation pada data latih.")
    if TUNING_PATH.exists():
        st.markdown("**Sesudah tuning** (dataset Main, parameter terbaik tiap kombinasi)")
        tampilkan_tabel(pd.read_csv(TUNING_PATH))
        st.markdown("**Sebelum tuning** (parameter bawaan, 3 algoritma x 3 versi teks x 2 dataset)")
    tampilkan_tabel(perbandingan)


# ------------------------------------------------------------------ Tampilan
banner(
    "Tentang Model",
    "Tiga algoritma dibandingkan untuk mengenali judul clickbait. Berikut model yang "
    "dipakai aplikasi dan seberapa tepat hasilnya.",
    label_atas="Praktikum Penambangan Data · UGM",
)

if not INFO_PATH.exists() or not COMPARISON_PATH.exists():
    kartu_pesan(
        "proses", "Hasil evaluasi belum tersedia",
        "Jalankan notebook <code>02_klasifikasi.ipynb</code> untuk membuat "
        "<code>models/model_info.json</code> dan <code>models/model_comparison.csv</code>.",
        besar=True,
    )
    st.stop()

info, perbandingan = muat_hasil()
model_dipakai = info["model"]

# Kartu metrik pada data uji
metrik_uji = "".join([
    html_statistik("Akurasi", persen(info["accuracy"]), f"{angka(info['testing_size'])} judul uji",
                   gelap=True),
    html_statistik("Precision", persen(info["precision"]), "tebakan tepat"),
    html_statistik("Recall", persen(info["recall"]), "terdeteksi"),
    html_statistik("F1-score", persen(info["f1_score"]), "gabungan"),
])

# Perbandingan algoritma: F1 terbaik tiap algoritma (versi teks terbaiknya).
# Kalau ada hasil tuning: batang "Sebelum" vs "Sesudah" tuning (dataset Main).
# Kalau belum ada: batang dataset Main vs All-Agree dengan parameter bawaan.
def f1_terbaik(data: pd.DataFrame) -> pd.Series:
    return data.groupby("Model")["F1-Score"].max()


f1_bawaan = {ds: f1_terbaik(perbandingan[perbandingan["Dataset"] == ds]) for ds in ["Main", "All Agree"]}
if TUNING_PATH.exists():
    seri = [("Sebelum", "agree", f1_bawaan["Main"]),
            ("Sesudah", "main", f1_terbaik(pd.read_csv(TUNING_PATH)))]
    keterangan = "F1-score cross-validation data latih (dataset Main), sebelum dan sesudah tuning."
    legenda = [("#B9A6F5", "Parameter bawaan"), ("#6D4AE8", "Sesudah tuning")]
else:
    seri = [("Main", "main", f1_bawaan["Main"]), ("All-Agree", "agree", f1_bawaan["All Agree"])]
    keterangan = "F1-score cross-validation data latih, parameter bawaan."
    legenda = [("#6D4AE8", "Main"), ("#B9A6F5", "All-Agree (judul yang disepakati ketiga penilai)")]

urutan = seri[-1][2].sort_values(ascending=False).index.tolist()
baris_algo = []
for algo in urutan:
    label = chip("Dipakai") if algo == model_dipakai else ""
    batang = ""
    for nama, kelas, nilai_semua in seri:
        nilai = nilai_semua.get(algo)
        if nilai is None:
            continue
        batang += (
            f'<div class="cb-batang"><span>{escape(nama)}</span>'
            f'<div class="cb-bar"><div class="{kelas}" style="width:{nilai * 100:.1f}%"></div></div>'
            f"<span>{persen(nilai)}</span></div>"
        )
    baris_algo.append(
        f'<div class="cb-algo"><div><div class="cb-algo-kepala"><h4>{escape(NAMA_PANJANG.get(algo, algo))}</h4>'
        f"{label}</div><p>{escape(PENJELASAN.get(algo, ''))}</p></div><div>{batang}</div></div>"
    )

kiri_html = f"""
<div class="cb-kolom isi-penuh">
  <div class="cb-grid k4">{metrik_uji}</div>
  <div class="cb-kartu cb-panel cb-tumbuh">
    <h3>Perbandingan algoritma</h3>
    <p>{keterangan}</p>
    <div class="cb-legenda">{"".join(f'<span><i style="background:{w}"></i>{t}</span>' for w, t in legenda)}</div>
    {"".join(baris_algo)}
  </div>
</div>
"""

# Confusion matrix pada data uji: baris = label asli, kolom = tebakan model
(tn, fp), (fn, tp) = info["confusion_matrix"]


def sel(n: int, total: int, benar: bool) -> str:
    kelas = "benar" if benar else "salah"
    return f'<div class="sel {kelas}"><b>{angka(n)}</b><small>{persen(n / total, 0)} {"benar" if benar else "salah"}</small></div>'


cm_html = (
    '<div class="cb-cm"><span></span><span class="kepala">Ditebak bukan</span>'
    '<span class="kepala">Ditebak clickbait</span>'
    f'<span class="sisi">Asli bukan clickbait</span>{sel(tn, tn + fp, True)}{sel(fp, tn + fp, False)}'
    f'<span class="sisi">Asli clickbait</span>{sel(fn, fn + tp, False)}{sel(tp, fn + tp, True)}</div>'
)

params = info.get("params", {})
nama_algo = "Linear SVM terkalibrasi" if model_dipakai == "SVM" else model_dipakai
setelan = ", ".join(f"{k} = {v}" for k, v in params.items() if k not in ("max_features", "token"))
batas = params.get("max_features", 10000)
pakai_tanda_baca = "tanda baca" in str(params.get("token", ""))
detail = [
    ("Algoritma", f"{nama_algo} ({setelan})" if setelan else nama_algo),
    ("Fitur", "TF-IDF 1-2 kata"
     + (" + tanda baca (? ! \" ')" if pakai_tanda_baca else "")
     + ", " + (f"{angka(batas)} fitur" if batas else "semua kata")),
    ("Versi teks", info["text_column"]),
    ("Data", f"{info['dataset']}: {angka(info['training_size'])} latih, {angka(info['testing_size'])} uji"),
]
detail_html = "".join(
    f'<tr><td class="pudar">{escape(k)}</td><td>{escape(v)}</td></tr>' for k, v in detail
)

kanan_html = f"""
<div class="cb-kolom isi-penuh ada-tombol">
  <div class="cb-kartu cb-panel">
    <h3>Confusion matrix</h3>
    {cm_html}
  </div>
  <div class="cb-kartu cb-panel cb-tumbuh">
    <h3>Model yang dipakai</h3>
    <table class="cb-tabel">{detail_html}</table>
    <p class="cb-catatan-kecil">Hasil cek adalah tebakan model, bukan penilaian mutlak atas isi berita.</p>
  </div>
</div>
"""

kiri, kanan = st.columns([7, 5], gap="small")
with kiri:
    st.html(kiri_html)
with kanan:
    st.html(kanan_html)
    if st.button("Lihat semua hasil percobaan", icon=":material/table_view:", width="stretch"):
        tabel_lengkap(perbandingan)

"""Halaman Cek Judul: pengguna mengetik judul SEKALI, dua model langsung bekerja.

- Model klasifikasi (supervised): clickbait atau bukan, keyakinan, dan kata yang berpengaruh.
- Model topik (unsupervised, K-Means): topik berita dan persentase clickbait di topik itu.
Hasilnya disimpan di st.session_state.hasil, lalu dipakai juga oleh halaman Analisis Topik
(topik judul terakhir disorot di sana tanpa perlu mengetik ulang).

Susunan 3 kolom sejajar: Input | Hasil | Riwayat. Ketiga kartu setinggi layar dan
riwayat scroll di dalam kotaknya sendiri, sehingga halaman muat satu layar tanpa scroll.
Riwayat hanya disimpan selama tab browser terbuka (st.session_state), tidak ke file/database.
"""

import json
from pathlib import Path

import joblib
import numpy as np
import streamlit as st

from src.preprocessing import (
    fix_encoding_artifacts, normalize_title, stem_text, to_no_symbol, to_with_symbol,
)
from tampilan import banner, kartu_hasil, kartu_pesan, kartu_riwayat
from topik import HALAMAN_TOPIK, tebak_topik

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / "models" / "clickbait_pipeline.pkl"
INFO_PATH = ROOT / "models" / "model_info.json"   # dibuat notebook 02_klasifikasi

CONTOH = [
    "Viral! Driver Ojol di Bekasi Antar Pesanan Makanan Pakai Sepeda",
    "Pikap Tabrak Rumah di Kebon Jeruk, 2 Penghuni Terluka",
    "Sarapan Bikin Ngantuk, Mitos atau Fakta?",
    "Kualitas Udara di Pontianak Berbahaya, Dinas Kesehatan Siagakan Rumah Oksigen",
]


# ------------------------------------------------------------------ Model
@st.cache_resource
def muat_model():
    """Muat pipeline (TF-IDF + model) sekali saja, lalu diingat oleh Streamlit."""
    if not MODEL_PATH.exists():
        return None
    return joblib.load(MODEL_PATH)


@st.cache_data
def kolom_teks() -> str:
    """Nama kolom teks yang dipakai saat model dilatih (dari model_info.json)."""
    try:
        return json.loads(INFO_PATH.read_text(encoding="utf-8"))["text_column"]
    except (OSError, KeyError, ValueError):
        return "text_no_symbol"


def siapkan_teks(judul: str) -> str:
    """Bersihkan judul dengan langkah yang SAMA seperti kolom teks saat model dilatih.

    Urutannya mengikuti src/preprocessing.preprocess(), tapi stemming (lambat) hanya
    dijalankan kalau model memang dilatih dengan `text_stemmed`.
    """
    bersih = fix_encoding_artifacts(normalize_title(judul))
    kolom = kolom_teks()
    if kolom == "text_with_symbol":
        return to_with_symbol(bersih)
    if kolom == "text_stemmed":
        return stem_text(to_no_symbol(bersih))
    return to_no_symbol(bersih)


def _kontribusi_pipeline(pipeline, teks: str) -> dict[str, float]:
    """Kontribusi tiap kata ke arah clickbait = nilai TF-IDF x bobot model linear."""
    vektorizer, klasifikasi = pipeline[:-1], pipeline[-1]
    bobot = getattr(klasifikasi, "coef_", None)
    if bobot is None:
        return {}
    x = vektorizer.transform([teks]).toarray().ravel()
    nilai = x * np.asarray(bobot).ravel()
    nama = vektorizer[-1].get_feature_names_out()
    return {nama[i]: nilai[i] for i in np.flatnonzero(nilai)}


def kata_berpengaruh(model, teks: str, kelas: int, jumlah: int = 4) -> list[str]:
    """Kata yang paling mendorong keputusan model (hanya untuk model linear).

    Model terkalibrasi (CalibratedClassifierCV) berisi beberapa pipeline hasil
    lipatan cross-validation, jadi kontribusinya dirata-rata dari semua pipeline itu.
    Kalau bentuk model tidak mendukung, kembalikan daftar kosong.
    """
    try:
        if hasattr(model, "calibrated_classifiers_"):
            daftar = [c.estimator for c in model.calibrated_classifiers_]
        else:
            daftar = [model]
        total: dict[str, float] = {}
        for pipeline in daftar:
            for kata, nilai in _kontribusi_pipeline(pipeline, teks).items():
                total[kata] = total.get(kata, 0.0) + nilai / len(daftar)
        arah = 1 if kelas == 1 else -1
        urutan = sorted(total, key=lambda k: arah * total[k], reverse=True)
        return [k for k in urutan[:jumlah] if arah * total[k] > 0]
    except Exception:  # bentuk model tidak terduga: cukup lewati bagian ini
        return []


def ke_kata_asli(fitur: list[str], judul: str) -> list[str]:
    """Kembalikan kata dasar hasil stemming ke kata aslinya di judul (mis. 'sarap' -> 'sarapan').

    Hanya diperlukan kalau model memakai `text_stemmed`; selain itu fitur sudah kata asli.
    """
    if kolom_teks() != "text_stemmed":
        return fitur
    asli: dict[str, str] = {}
    for kata in to_no_symbol(fix_encoding_artifacts(normalize_title(judul))).split():
        asli.setdefault(stem_text(kata), kata)
    hasil = []
    for f in fitur:
        teks = " ".join(asli.get(k, k) for k in f.split())
        if teks not in hasil:
            hasil.append(teks)
    return hasil


NAMA_TANDA_BACA = {"?": "tanda tanya (?)", "!": "tanda seru (!)", '"': "tanda kutip", "'": "tanda kutip"}


def rapikan_fitur(fitur: list[str]) -> list[str]:
    """Tampilkan token tanda baca dengan nama yang mudah dibaca.

    Model yang memakai pola token "kata + tanda baca" bisa menganggap `?` atau `!`
    sebagai kata berpengaruh. Token tunggal diberi nama ('?' -> 'tanda tanya (?)'),
    sedangkan pasangan kata ditempelkan lagi ('fakta ?' -> 'fakta?').
    """
    hasil = []
    for f in fitur:
        if f in NAMA_TANDA_BACA:
            teks = NAMA_TANDA_BACA[f]
        else:
            teks = " ".join(f.split())
            for tanda in "?!":
                teks = teks.replace(f" {tanda}", tanda)
        if teks not in hasil:
            hasil.append(teks)
    return hasil


def prediksi(model, judul: str) -> dict:
    """Hasil: clickbait (bool), keyakinan (0-1 atau None), kata_penting (list)."""
    teks = siapkan_teks(judul)
    kelas = int(model.predict([teks])[0])
    keyakinan = None
    if hasattr(model, "predict_proba"):
        try:
            keyakinan = float(model.predict_proba([teks])[0][kelas])
        except (AttributeError, NotImplementedError):
            keyakinan = None
    return {
        "judul": judul,
        "clickbait": kelas == 1,
        "keyakinan": keyakinan,
        "kata_penting": rapikan_fitur(ke_kata_asli(kata_berpengaruh(model, teks, kelas), judul)),
        "topik": tebak_topik(judul),   # None kalau model topik belum tersedia
    }


# ------------------------------------------------------------------ Status halaman
st.session_state.setdefault("judul", "")
st.session_state.setdefault("riwayat", [])  # hilang saat halaman di-refresh / tab ditutup
st.session_state.setdefault("hasil", None)   # hasil terakhir, tetap tampil walau halaman di-rerun


def pakai_contoh():
    """Saat salah satu contoh diklik: isi kotak judul, lalu kosongkan pilihan contoh."""
    if st.session_state.contoh:
        st.session_state.judul = st.session_state.contoh
        st.session_state.contoh = None


def periksa():
    """Dijalankan saat tombol Periksa judul ditekan."""
    judul = st.session_state.judul.strip()
    if not judul:
        st.session_state.hasil = {"status": "kosong"}
        return
    model = muat_model()
    if model is None:
        st.session_state.hasil = {"status": "tanpa_model"}
        return
    hasil = prediksi(model, judul)
    st.session_state.hasil = {"status": "ok", **hasil}
    st.session_state.riwayat.insert(0, {
        "Judul": judul,
        "Hasil": "Clickbait" if hasil["clickbait"] else "Bukan clickbait",
        "Keyakinan": hasil["keyakinan"],
        "Topik": hasil["topik"]["nama"] if hasil["topik"] else None,
    })


def hapus_riwayat():
    st.session_state.riwayat = []


# ------------------------------------------------------------------ Tampilan
banner(
    "Cek Judul",
    "Ketik atau tempel judul berita berbahasa Indonesia, lalu lihat apakah judul itu "
    "termasuk clickbait, seberapa yakin modelnya, dan termasuk topik berita apa.",
    label_atas="Praktikum Penambangan Data · UGM",
)

kiri, kanan, riwayat = st.columns([4, 5, 3], gap="small")

with kiri:
    with st.container(key="kartu_input"):
        with st.form("form_cek", border=False):
            st.text_area(
                "Judul berita",
                key="judul",
                placeholder="Contoh: Ternyata Ini Alasan Harga Cabai Naik Drastis",
                max_chars=200,
                height=150,
            )
            st.form_submit_button(
                "Periksa judul", type="primary", icon=":material/search:",
                width="stretch", on_click=periksa,
            )
        st.pills("Atau coba contoh", CONTOH, key="contoh", on_change=pakai_contoh)

with kanan:
    hasil = st.session_state.hasil
    if hasil is None:
        kartu_pesan(
            "cari", "Hasil akan tampil di sini",
            "Tulis judul berita di sebelah kiri atau pilih salah satu contoh, "
            "lalu tekan <b>Periksa judul</b>.",
            besar=True,
        )
    elif hasil["status"] == "kosong":
        kartu_pesan(
            "ketik", "Judul masih kosong",
            "Tulis judul berita di kotak sebelah kiri, lalu tekan <b>Periksa judul</b>.",
            besar=True,
        )
    elif hasil["status"] == "tanpa_model":
        kartu_pesan(
            "proses", "Model belum tersedia",
            "Hasil akan muncul setelah file <code>models/clickbait_pipeline.pkl</code> "
            "dari tahap pelatihan model ditambahkan.",
            besar=True,
        )
    else:
        ada_topik = hasil.get("topik") is not None
        kartu_hasil(hasil["judul"], hasil["clickbait"], hasil["keyakinan"], hasil["kata_penting"],
                    topik=hasil.get("topik"), ada_tombol=ada_topik)
        if ada_topik and st.button("Lihat analisis topik ini", icon=":material/hub:", width="stretch"):
            st.switch_page(HALAMAN_TOPIK)
        if len(hasil["judul"].split()) < 4:
            st.caption("Judul sangat pendek, jadi hasilnya bisa kurang akurat.")

with riwayat:
    ada = bool(st.session_state.riwayat)
    kartu_riwayat(st.session_state.riwayat, ada_tombol=ada)
    if ada:
        st.button("Hapus riwayat", icon=":material/delete:", width="stretch", on_click=hapus_riwayat)

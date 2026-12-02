"""Halaman Cek Judul: pengguna mengetik judul, model memprediksi clickbait atau bukan.

Susunan 3 kolom sejajar: Input | Hasil | Riwayat. Ketiga kartu setinggi layar dan
riwayat scroll di dalam kotaknya sendiri, sehingga halaman muat satu layar tanpa scroll.
Riwayat hanya disimpan selama tab browser terbuka (st.session_state), tidak ke file/database.
"""

from pathlib import Path

import joblib
import numpy as np
import streamlit as st

from src.preprocessing import fix_encoding_artifacts, normalize_title, to_with_symbol
from tampilan import banner, kartu_hasil, kartu_pesan, kartu_riwayat

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / "models" / "clickbait_pipeline.pkl"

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


def siapkan_teks(judul: str) -> str:
    """Bersihkan judul dengan fungsi yang SAMA seperti saat model dilatih.

    PENTING: harus sama dengan kolom teks yang dipakai Anggota 2 saat training.
    Saat ini memakai versi `text_with_symbol`. Kalau model dilatih dengan
    `text_no_symbol` atau `text_stemmed`, ganti fungsi terakhir di bawah.
    """
    return to_with_symbol(fix_encoding_artifacts(normalize_title(judul)))


def kata_berpengaruh(model, teks: str, kelas: int, jumlah: int = 4) -> list[str]:
    """Kata yang paling mendorong keputusan model (hanya untuk model linear).

    Kontribusi tiap kata = nilai TF-IDF kata itu x bobot model. Kalau bentuk model
    tidak mendukung (mis. bukan Pipeline linear), kembalikan daftar kosong.
    """
    try:
        vektorizer, klasifikasi = model[:-1], model[-1]
        bobot = getattr(klasifikasi, "coef_", None)
        if bobot is None:
            return []
        x = vektorizer.transform([teks]).toarray().ravel()
        kontribusi = x * np.asarray(bobot).ravel()
        if kelas == 0:
            kontribusi = -kontribusi
        nama = vektorizer[-1].get_feature_names_out()
        urutan = np.argsort(kontribusi)[::-1]
        return [nama[i] for i in urutan[:jumlah] if kontribusi[i] > 0]
    except Exception:  # bentuk model tidak terduga: cukup lewati bagian ini
        return []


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
        "kata_penting": kata_berpengaruh(model, teks, kelas),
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
    })


def hapus_riwayat():
    st.session_state.riwayat = []


# ------------------------------------------------------------------ Tampilan
banner(
    "Cek Judul",
    "Ketik atau tempel judul berita berbahasa Indonesia, lalu lihat apakah judul itu "
    "termasuk clickbait beserta tingkat keyakinan model.",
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
        kartu_hasil(hasil["judul"], hasil["clickbait"], hasil["keyakinan"], hasil["kata_penting"])
        if len(hasil["judul"].split()) < 4:
            st.caption("Judul sangat pendek, jadi hasilnya bisa kurang akurat.")

with riwayat:
    ada = bool(st.session_state.riwayat)
    kartu_riwayat(st.session_state.riwayat, ada_tombol=ada)
    if ada:
        st.button("Hapus riwayat", icon=":material/delete:", width="stretch", on_click=hapus_riwayat)

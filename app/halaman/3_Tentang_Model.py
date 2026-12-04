from pathlib import Path
import json

import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

from sklearn.metrics import ConfusionMatrixDisplay
from tampilan import banner


# Lokasi file model dan evaluasi
ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = ROOT / "models"

INFO_PATH = MODEL_DIR / "model_info.json"
COMPARISON_PATH = MODEL_DIR / "model_comparison.csv"


# Header halaman
banner(
    "Tentang Model",
    "Informasi algoritma, performa, dan evaluasi model "
    "klasifikasi judul berita clickbait."
)


# Memeriksa ketersediaan file
if not INFO_PATH.exists() or not COMPARISON_PATH.exists():
    st.warning(
        "Hasil evaluasi model belum tersedia. "
        "Jalankan notebook klasifikasi terlebih dahulu."
    )
    st.stop()


# Membaca hasil evaluasi
with open(INFO_PATH, "r", encoding="utf-8") as file:
    info = json.load(file)

comparison = pd.read_csv(COMPARISON_PATH)


# Informasi model terbaik
st.subheader("Model Terbaik")

st.success(f"Model terpilih: {info['model']}")

col1, col2, col3 = st.columns(3)

col1.metric("Dataset", info["dataset"])
col2.metric("Data Training", info["training_size"])
col3.metric("Data Testing", info["testing_size"])

st.caption(
    f"Fitur teks yang digunakan: {info['text_column']}"
)


# Metrik evaluasi
st.subheader("Performa Model")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Accuracy",
    f"{info['accuracy'] * 100:.2f}%"
)

col2.metric(
    "Precision",
    f"{info['precision'] * 100:.2f}%"
)

col3.metric(
    "Recall",
    f"{info['recall'] * 100:.2f}%"
)

col4.metric(
    "F1-Score",
    f"{info['f1_score'] * 100:.2f}%"
)

st.caption("Hasil evaluasi model terbaik pada data testing.")


# Perbandingan model
st.subheader("Perbandingan Algoritma")

dataset = st.selectbox(
    "Pilih Dataset",
    ["Main", "All Agree"]
)

filtered = comparison[
    comparison["Dataset"] == dataset
].copy()

best_comparison = (
    filtered.sort_values("F1-Score", ascending=False)
    .drop_duplicates(subset=["Model"])
)

chart_data = best_comparison.set_index("Model")[
    ["Accuracy", "F1-Score"]
] * 100

st.bar_chart(
    chart_data,
    stack=False,
    color=["#7954C6", "#86BCE8"],
    height=350
)

st.caption(
    "Hasil 5-fold cross-validation pada data training. "
    "Setiap algoritma ditampilkan menggunakan variasi "
    "fitur dengan F1-score tertinggi."
)


# Tabel evaluasi
st.subheader("Detail Hasil Evaluasi")

table = filtered.copy()

metrics = [
    "Accuracy",
    "Precision",
    "Recall",
    "F1-Score"
]

table[metrics] = (
    table[metrics] * 100
).round(2)

st.dataframe(
    table,
    hide_index=True,
    use_container_width=True
)

st.caption("Seluruh nilai metrik ditampilkan dalam persen.")


# Confusion matrix
st.subheader("Confusion Matrix")

col1, col2 = st.columns(2)

with col1:

    fig, ax = plt.subplots(figsize=(5, 4))

    disp = ConfusionMatrixDisplay(
        confusion_matrix=pd.DataFrame(
            info["confusion_matrix"]
        ).to_numpy(),
        display_labels=[
            "Non-clickbait",
            "Clickbait"
        ]
    )

    disp.plot(
        ax=ax,
        cmap="Purples",
        values_format="d",
        colorbar=False
    )

    ax.set_title(info["model"])
    plt.tight_layout()

    st.pyplot(fig)
    plt.close(fig)

with col2:

    tn, fp = info["confusion_matrix"][0]
    fn, tp = info["confusion_matrix"][1]

    st.metric("True Negative", tn)
    st.metric("False Positive", fp)
    st.metric("False Negative", fn)
    st.metric("True Positive", tp)


# Informasi algoritma
st.subheader("Algoritma yang Digunakan")

with st.expander("Naive Bayes"):
    st.write(
        "Algoritma klasifikasi berbasis probabilitas "
        "yang memanfaatkan kemunculan kata untuk "
        "menentukan kelas suatu judul berita."
    )

with st.expander("Logistic Regression"):
    st.write(
        "Algoritma klasifikasi yang menghitung "
        "probabilitas judul berita termasuk kelas "
        "clickbait atau non-clickbait."
    )

with st.expander("Support Vector Machine (SVM)"):
    st.write(
        "Algoritma klasifikasi yang mencari batas "
        "pemisah terbaik antara dua kelas data."
    )

with st.expander("TF-IDF"):
    st.write(
        "Metode ekstraksi fitur yang mengubah teks "
        "menjadi representasi numerik berdasarkan "
        "tingkat kepentingan kata."
    )


# Penyimpanan model
st.subheader("Penyimpanan dan Integrasi Model")

st.write(
    "Model terbaik disimpan menggunakan Joblib "
    "dalam format .pkl. Model tersebut digunakan "
    "kembali oleh aplikasi Streamlit tanpa perlu "
    "melakukan proses training ulang."
)

st.code(
    'joblib.load("models/clickbait_pipeline.pkl")',
    language="python"
)

st.info(
    "Hasil prediksi merupakan estimasi dari model "
    "machine learning dan bukan penentu mutlak "
    "kebenaran suatu berita."
)
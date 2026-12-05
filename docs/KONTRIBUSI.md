# Catatan Kontribusi

Ringkasan siapa mengerjakan apa, beserta Pull Request (PR) sebagai buktinya.
Riwayat lengkap ada di tab [Pull requests](https://github.com/ayuatikahhh/uas-pdd-semester5-2026/pulls?q=is%3Apr)
dan [Commits](https://github.com/ayuatikahhh/uas-pdd-semester5-2026/commits/dev) di GitHub.
Kembali ke [README](../README.md).

## Anggota & akun GitHub

| Anggota | Peran | Akun GitHub |
|---|---|---|
| Mutia Umniati Z | A1 - Data & Preprocessing | `ttiauzm` (commit juga tercatat atas nama "Mutia Umniati Z") |
| Safira Dwita Ramadhani | A2 - Model Klasifikasi | `safiradrmd` |
| Rizky Maulidia Salsabilla | A3 - Clustering | _menyusul_ |
| Ayu Atikah | A4 - Aplikasi & Deployment, pemilik repo | `ayuatikahhh` |

## Kontribusi per anggota

### A1 - Mutia: Data & Preprocessing

| PR | Tanggal | Isi |
|---|---|---|
| [#1](https://github.com/ayuatikahhh/uas-pdd-semester5-2026/pull/1) | 2 Des 2026 | Fungsi preprocessing bersama (`src/preprocessing.py`), notebook EDA & preprocessing (`notebooks/01_eda_preprocessing.ipynb`), data siap latih (`data/processed/main_preprocessed.csv`), dokumentasi `docs/EDA_PREPROCESSING.md` |

### A2 - Safira: Model Klasifikasi

| PR | Tanggal | Isi |
|---|---|---|
| [#4](https://github.com/ayuatikahhh/uas-pdd-semester5-2026/pull/4) | 4 Des 2026 | Notebook klasifikasi (`notebooks/02_klasifikasi.ipynb`): TF-IDF + Naive Bayes, Logistic Regression, SVM pada 3 versi teks dan 2 dataset (Main, All-Agree) dengan 5-fold cross-validation; model terbaik (`models/clickbait_pipeline.pkl`), hasil evaluasi (`model_info.json`, `model_comparison.csv`), halaman Tentang Model (`app/halaman/3_Tentang_Model.py`) |

### A3 - Rizky: Clustering

| PR | Tanggal | Isi |
|---|---|---|
| _menyusul_ | | Notebook clustering K-Means, `models/kmeans.pkl`, halaman Analisis Topik |

### A4 - Ayu: Aplikasi & Deployment

| PR | Tanggal | Isi |
|---|---|---|
| (commit awal) | 29 Nov 2026 | Struktur proyek, dataset, `README.md`, `docs/RANCANGAN.md`, `docs/PANDUAN.md`, `requirements.txt`, aturan branch |
| [#3](https://github.com/ayuatikahhh/uas-pdd-semester5-2026/pull/3) | 2 Des 2026 | Aplikasi Streamlit: tema, logo, menu (`app/app.py`), design system (`app/tampilan.py`), halaman Beranda dan Cek Judul |
| [#5](https://github.com/ayuatikahhh/uas-pdd-semester5-2026/pull/5) | 4 Des 2026 | Integrasi model klasifikasi ke Cek Judul, tampilan Tentang Model satu layar |

## Perbaikan & lanjutan atas pekerjaan anggota lain

Bagian ini mencatat perubahan yang dikerjakan seseorang pada bagian milik anggota lain,
supaya jelas apa yang asli dan apa yang ditambahkan kemudian.

| PR | Dikerjakan | Bagian asal | Apa yang diubah & alasannya |
|---|---|---|---|
| [#2](https://github.com/ayuatikahhh/uas-pdd-semester5-2026/pull/2) | Ayu | A1 (Mutia) | Membuang 8 judul yang muncul ganda dengan label berbeda (17 baris), karena judul yang sama tidak boleh punya dua jawaban; notebook dibuat bisa dijalankan di laptop (tanpa Google Colab). Jumlah data akhir menjadi 14.960 judul. |
| [#5](https://github.com/ayuatikahhh/uas-pdd-semester5-2026/pull/5) | Ayu | A2 (Safira) | Tampilan halaman Tentang Model disamakan dengan desain aplikasi dan dibuat muat satu layar. Isi dan angka tetap dari notebook Safira. |
| [#6](https://github.com/ayuatikahhh/uas-pdd-semester5-2026/pull/6) | Ayu | A2 (Safira) | Menambahkan tahap tuning hyperparameter (GridSearchCV) di notebook klasifikasi. Model terpilih berganti dari SVM ke Logistic Regression (C=10, text_stemmed); akurasi data uji 77,1% menjadi 78,1%, F1 69,1% menjadi 72,7%. Bagian perbandingan awal milik Safira tetap ada. |
| [#9](https://github.com/ayuatikahhh/uas-pdd-semester5-2026/pull/9) | Ayu | A2 (Safira) | Tanda baca (`? ! " '`) ikut dijadikan fitur TF-IDF. Sebelumnya pengaturan bawaan `TfidfVectorizer` selalu membuang tanda baca, padahal EDA menunjukkan tanda tanya muncul di 9,78% judul clickbait dan hanya 0,14% judul non-clickbait. Pola token ini dipilih lewat GridSearchCV di data latih. Model terpilih menjadi Logistic Regression (C=30, text_with_symbol); akurasi data uji 78,1% menjadi 79,3%, F1 72,7% menjadi 74,5%. |

## Cara memperbarui file ini

Setiap kali ada PR yang di-merge ke `dev`, tambahkan satu baris di tabel anggota yang mengerjakannya.
Kalau PR tersebut mengubah bagian milik anggota lain, catat juga di tabel "Perbaikan & lanjutan".

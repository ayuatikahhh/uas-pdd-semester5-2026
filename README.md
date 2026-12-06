# Deteksi Judul Berita Clickbait Berbahasa Indonesia

Aplikasi web berbasis machine learning untuk mengklasifikasikan judul berita berbahasa Indonesia ke dalam kategori **clickbait** atau **non-clickbait**, serta mengelompokkan judul berita berdasarkan topiknya.

Proyek ini disusun untuk memenuhi Ujian Akhir Semester mata kuliah **Praktikum Penambangan Data (SVPL261503)**, Program Studi D4 Teknologi Rekayasa Perangkat Lunak, Sekolah Vokasi, Universitas Gadjah Mada, Tahun Akademik 2026/2027.

**Demo aplikasi:** https://cek-clickbait.streamlit.app

## Tim Pengembang

| Nama | NIM | Peran | Tanggung Jawab |
|---|---|---|---|
| Mutia Umniati Z | 24/535316/SV/24196 | Data & Preprocessing | Eksplorasi data (EDA), pembersihan data, dan preprocessing teks |
| Safira Dwita Ramadhani | 24/541969/SV/24981 | Model Klasifikasi | Pelatihan dan evaluasi model supervised (Naive Bayes, Logistic Regression, SVM) |
| Rizky Maulidia Salsabilla | 24/535671/SV/24286 | Clustering | Pengelompokan topik judul berita menggunakan K-Means |
| Ayu Atikah | 24/545004/SV/25588 | Aplikasi & Deployment | Pengembangan aplikasi Streamlit, integrasi model, deployment, dan pengelolaan repositori |

## Fitur

- **Cek Judul**: cukup ketik judul sekali, dua model langsung bekerja: model klasifikasi menentukan clickbait atau bukan (disertai tingkat keyakinan dan kata yang paling berpengaruh), dan model clustering menentukan topik beritanya beserta persentase clickbait di topik itu.
- **Analisis Topik**: menampilkan 9 topik hasil K-Means beserta proporsi clickbait, contoh judul, dan peta topik. Topik judul yang terakhir dicek di Cek Judul otomatis disorot.
- **Tentang Model**: menyajikan perbandingan performa model dan metrik evaluasi.

## Dataset

Proyek ini menggunakan dataset **CLICK-ID**, yang terdiri atas 15.000 judul berita dari 12 portal berita daring Indonesia. Setiap judul dianotasi oleh tiga anotator.

> William, A., & Sari, Y. (2020). CLICK-ID: A novel dataset for Indonesian clickbait headlines. *Data in Brief*, 32, 106231. https://doi.org/10.1016/j.dib.2020.106231

Dataset tersedia di [Mendeley Data](https://data.mendeley.com/datasets/k42j7x2kpn) dengan lisensi CC BY 4.0.

## Teknologi

Python · pandas · scikit-learn · Sastrawi · Streamlit

## Menjalankan Secara Lokal

```bash
git clone https://github.com/ayuatikahhh/uas-pdd-semester5-2026.git
cd uas-pdd-semester5-2026
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app/app.py
```

## Struktur Repositori

```
├── app/            Aplikasi Streamlit
├── data/           Dataset mentah dan hasil preprocessing
├── docs/           Dokumentasi proyek
├── models/         Model hasil pelatihan
├── notebooks/      Notebook EDA, klasifikasi, dan clustering
├── src/            Modul preprocessing
└── requirements.txt
```

## Dokumentasi

- [Panduan Kontribusi](docs/PANDUAN.md): persiapan lingkungan kerja dan alur kerja Git
- [Rancangan Proyek](docs/RANCANGAN.md): arsitektur, pembagian tugas, dan jadwal
- [Catatan Kontribusi](docs/KONTRIBUSI.md): siapa mengerjakan apa, beserta Pull Request-nya

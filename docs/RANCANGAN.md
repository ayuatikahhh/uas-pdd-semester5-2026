# Rancangan Proyek UAS — Deteksi Judul Berita Clickbait Indonesia

> Mata kuliah: Praktikum Penambangan Data (SVPL261503) · Tim: 4 orang
> Fokus penilaian UAS: **deployment model** (aplikasi web) + presentasi 10 menit (+5 menit tanya jawab)

---

## 1. Ringkasan Proyek

Aplikasi web yang menerima **judul berita berbahasa Indonesia** lalu memprediksi apakah judul tersebut **clickbait** atau **bukan**, dilengkapi halaman **analisis topik** hasil clustering.

| Aspek | Isi |
|---|---|
| Masalah | Banyak judul berita online dibuat memancing klik dan menyesatkan pembaca |
| Solusi | Model ML yang mengklasifikasi judul + aplikasi web yang bisa dipakai siapa saja |
| Supervised (CPMK2/4 – NLP) | TF-IDF + Naive Bayes / Logistic Regression / SVM |
| Unsupervised (CPMK3) | K-Means untuk mengelompokkan topik judul berita |
| Aplikasi | Streamlit (multi-page), dideploy ke Streamlit Community Cloud |

## 2. Dataset & Paper Acuan

- **Dataset:** CLICK-ID — https://data.mendeley.com/datasets/k42j7x2kpn (lisensi CC BY 4.0)
- **Paper:** William, A. & Sari, Y. (2020). *CLICK-ID: A Novel Dataset for Indonesian Clickbait Headlines*. Data in Brief, 32, 106231. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7479324/
- **File yang dipakai:** `main.xlsx` (2,5 MB, dari folder `annotated/combined/`)
  - Sheet `Main Dataset`: 15.000 judul (8.710 non-clickbait, 6.290 clickbait)
  - Sheet `All-Agree`: 8.613 judul yang disepakati ketiga annotator
  - Sheet `Does-not-Agree`: 6.387 judul. Sheet `Sheet1` adalah sheet kerja dan **diabaikan**.
  - Kolom (header ada di baris ke-2): `title`, suara 3 annotator (`NOT CLICKBAIT`/`CLICKBAIT`), `LABEL`, `LABEL SCORE`
  - ⚠️ `LABEL SCORE` di xlsx berisi **selisih suara** (−3, −1, 1, 3), **bukan** 0/1 seperti di file csv. Untuk target model, pakai kolom `LABEL`.

- **File tambahan (opsional, untuk EDA):** `annotated/xlsx/annotated_<portal>.xlsx` (12 file, 13 MB)
  - `Sheet2` berisi `title, source, date, time, category, sub-category, content, url, label`
  - Dipakai **hanya untuk EDA per portal** (seperti Gambar 1 di paper) atau sebagai info tambahan di halaman Analisis Topik. **Bukan untuk training.**
  - `category` berisi 103 nama mentah yang tidak seragam (`Selebriti`/`SELEBRITI`/`Seleb`, dll.). Kalau mau EDA per kategori, kelompokkan dulu secara manual. Cara termudah: cukup EDA per portal saja.
- **Tidak dipakai:** folder `raw/` (178 MB) dan `annotated/csv`, `annotated/combined` (isinya sama dengan `main.xlsx`). **Jangan di-commit** ke GitHub.

### Hasil verifikasi data terhadap paper (sudah dicek)
| Klaim paper | Hasil cek data | Status |
|---|---|---|
| 15.000 judul, 8.710 non-cb / 6.290 cb | 15.000 / 8.710 / 6.290 | ✅ cocok |
| all_agree: 5.297 non-cb / 3.316 cb | 5.297 / 3.316 | ✅ cocok |
| Setiap judul dinilai 3 annotator, label = suara terbanyak | 15.000/15.000 sesuai suara terbanyak | ✅ cocok |
| Fleiss' Kappa 0,42 ("moderate") | dihitung ulang: 0,421 | ✅ cocok |
| Tabel 1: jumlah per portal | 11 dari 12 portal sama persis; detikNews selisih 4 label | ✅ (lihat catatan) |

**Catatan file per portal:** label di file per portal sedikit berbeda dari `main.xlsx` (46 dari 15.000 judul, 0,3%, kebanyakan detikNews). Sebanyak 133 judul juga masih memiliki awalan seperti `[POPULER MONEY]` atau karakter `¬†`, yang sudah dibersihkan di `main.xlsx`. **Sumber label yang dipakai adalah `main.xlsx`**, karena totalnya sama persis dengan paper dan cocok dengan suara annotator.

### Pembersihan wajib (tugas A1)
1. Baca sheet dengan `header=1`, ambil 9 kolom pertama, dan buang 10 baris kosong di akhir sheet.
2. Ubah entitas HTML: `&amp;` → `&` (ada 2 judul), pakai `html.unescape`.
3. Buang judul duplikat: ada 32 baris duplikat. **8 judul punya label yang berbeda**, jadi buang semua salinannya. Hasil akhirnya 14.960 judul.

### Baseline (uji cepat, 5-fold CV, TF-IDF unigram+bigram, setelah dedup)
| Data | Naive Bayes | Logistic Regression | Linear SVM | Paper (terbaik, Bi-LSTM/CNN) |
|---|---|---|---|---|
| main | 76,6% | **79,6%** | 78,4% | 77,8% |
| all_agree | 86,7% | 89,6% | **91,1%** | 88,3% |

Model ringan (TF-IDF + sklearn) sudah **setara dengan model deep learning di paper**. Rekomendasi: bandingkan kedua data di notebook, lalu **deploy model hasil training `all_agree`**, karena labelnya lebih andal. Paper juga menyediakan versi ini untuk tujuan tersebut.

## 3. Arsitektur Sistem

```
            ┌──────────────── NOTEBOOK (offline / Colab) ────────────────┐
 CLICK-ID → │ EDA → Preprocessing → TF-IDF → Training & Evaluasi → Export │
            └────────────────────────────────────────────┬───────────────┘
                                                         │  models/*.pkl
                                                         ▼
            ┌──────────────────── APLIKASI STREAMLIT ────────────────────┐
 Pengguna → │ Input judul → preprocessing (fungsi YANG SAMA) → model     │
            │ → hasil: Clickbait / Bukan + probabilitas                  │
            │ Halaman lain: Analisis Topik (K-Means) · Tentang Model     │
            └────────────────────────────────────────────────────────────┘
                         ▲ deploy otomatis dari branch main (GitHub)
```

**Aturan penting:** fungsi preprocessing ditulis **sekali** di `src/preprocessing.py` dan dipakai oleh notebook training **dan** aplikasi. Kalau beda, prediksi di aplikasi akan kacau (*training–serving skew*).

## 4. Struktur Repo

```
uas-pdd-semester5-2026/
├── data/
│   ├── raw/main.xlsx         # file asli CLICK-ID (tidak diubah)
│   ├── raw/per_portal/       # 12 file annotated_*.xlsx (untuk EDA per portal)
│   └── processed/            # hasil preprocessing (csv)
├── notebooks/
│   ├── 01_eda_preprocessing.ipynb     # Anggota 1
│   ├── 02_klasifikasi.ipynb           # Anggota 2
│   └── 03_clustering.ipynb            # Anggota 3
├── src/
│   └── preprocessing.py      # fungsi bersihkan_teks() — dipakai bersama
├── models/
│   ├── clickbait_pipeline.pkl   # TF-IDF + classifier (Anggota 2)
│   └── kmeans.pkl               # model clustering (Anggota 3)
├── app/
│   ├── app.py                # pengatur menu, tema, logo (Anggota 4)
│   ├── tampilan.py           # design system: warna, ikon, komponen kartu (dipakai semua halaman)
│   ├── assets/               # logo & ikon
│   └── halaman/              # BUKAN "pages/" (lihat catatan di app.py)
│       ├── beranda.py            # Anggota 4
│       ├── 1_Cek_Judul.py        # Anggota 4
│       ├── 2_Analisis_Topik.py   # Anggota 3
│       └── 3_Tentang_Model.py    # Anggota 2
├── docs/
│   └── RANCANGAN.md          # dokumen ini
├── requirements.txt
├── .gitignore
└── README.md
```

## 5. Pembagian Tugas

Prinsip: **setiap anggota punya bagian kode, bagian aplikasi, slide, dan giliran presentasi sendiri**. Slide dibuat sesuai apa yang dikerjakan, jadi saat presentasi semua orang menjelaskan pekerjaannya sendiri.

| Peran | Nama | NIM |
|---|---|---|
| A1 — Data & Preprocessing | Mutia Umniati Z | 24/535316/SV/24196 |
| A2 — Model Klasifikasi | Safira Dwita Ramadhani | 24/541969/SV/24981 |
| A3 — Clustering | Rizky Maulidia Salsabilla | 24/535671/SV/24286 |
| A4 — Aplikasi & Deployment *(pemilik repo)* | Ayu Atikah | 24/545004/SV/25588 |

### Anggota 1 — Data & Preprocessing (Mutia)
| Kode | Output |
|---|---|
| Unduh dataset, simpan di `data/raw/` | dataset di repo |
| EDA: distribusi label, panjang judul, kata terbanyak, word cloud | `notebooks/01_eda_preprocessing.ipynb` |
| Tulis `bersihkan_teks()` (lowercase, hapus simbol, stopword & stemming Sastrawi) | `src/preprocessing.py` |
| Simpan data bersih | `data/processed/clickbait_clean.csv` |

**Slide & presentasi (±2 menit):** latar belakang masalah, dataset & paper, hasil EDA, alur preprocessing, dan *kenapa fungsi yang sama dipakai di aplikasi*.

### Anggota 2 — Model Klasifikasi (Supervised) (Safira)
| Kode | Output |
|---|---|
| TF-IDF + bandingkan Naive Bayes, Logistic Regression, SVM | `notebooks/02_klasifikasi.ipynb` |
| Evaluasi: accuracy, precision, recall, F1, confusion matrix; bandingkan dengan paper | tabel perbandingan |
| Gabungkan TF-IDF + model terbaik dalam `sklearn.Pipeline`, simpan dengan `joblib` | `models/clickbait_pipeline.pkl` |
| Halaman aplikasi "Tentang Model" (metrik, confusion matrix) | `app/halaman/3_Tentang_Model.py` |

**Slide & presentasi (±2 menit):** model terpilih & alasannya (ringkas, karena detail modelling bukan fokus UAS), cara model diekspor menjadi file `.pkl` agar bisa dipakai aplikasi.

### Anggota 3 — Clustering (Unsupervised) (Rizky)
| Kode | Output |
|---|---|
| K-Means pada fitur TF-IDF, tentukan k (elbow / silhouette) | `notebooks/03_clustering.ipynb` |
| Beri nama tiap cluster dari kata dominan (mis. "Selebriti", "Politik") | tabel kata kunci per cluster |
| Simpan model | `models/kmeans.pkl` |
| Halaman aplikasi "Analisis Topik": visualisasi cluster, proporsi clickbait per topik, topik dari judul yang diinput | `app/halaman/2_Analisis_Topik.py` |

**Slide & presentasi (±2 menit):** hasil clustering dan bagaimana ditampilkan di aplikasi, insight (topik mana yang paling banyak clickbait).

### Anggota 4 — Aplikasi & Deployment (Ayu, pemilik repo)
| Kode | Output |
|---|---|
| Buat repo GitHub, struktur folder, `.gitignore`, aturan branch | repo siap pakai |
| Kerangka aplikasi Streamlit + halaman utama | `app/app.py` |
| Halaman "Cek Judul": input → prediksi → label + probabilitas | `app/halaman/1_Cek_Judul.py` |
| `requirements.txt`, deploy ke Streamlit Community Cloud, `README.md` | link aplikasi online |

**Slide & presentasi (±2 menit + memimpin demo):** arsitektur aplikasi, alur dari input sampai prediksi, proses deploy (GitHub → Streamlit Cloud), lalu **demo langsung**.

### Urutan kerja (bergantian, supaya tidak bingung)
Pekerjaan dilakukan **berurutan**. Anggota berikutnya mulai setelah bagian sebelumnya sudah di-merge ke `dev`.

Setiap anggota mendapat **2 hari**. Repo dan struktur folder disiapkan pemilik repo **sebelum hari 1**.

```
Hari 1–2  A1: dataset + EDA + src/preprocessing.py
            ↓
Hari 3–4  A2: model klasifikasi → models/clickbait_pipeline.pkl
              + halaman app/halaman/3_Tentang_Model.py
            ↓
Hari 5–6  A3: clustering → models/kmeans.pkl
              + halaman app/halaman/2_Analisis_Topik.py
            ↓
Hari 7–8  A4: app.py + halaman Cek Judul, gabungkan semua, deploy
```

Setiap file di `app/halaman/` berdiri sendiri dan otomatis muncul di menu begitu file-nya ada (sudah didaftarkan di `app/app.py`). Jadi A2 dan A3 bisa membuat dan mengetes halamannya masing-masing (`streamlit run app/app.py`). Pakai komponen dari `app/tampilan.py` (mis. `banner`, `kartu_statistik`, `kartu_pesan`) supaya tampilannya seragam, dan jangan memakai emoji (gunakan ikon outline).

- Setiap kali selesai, kabari grup: **"Bagian saya sudah di-merge, lanjut ke ___."**
- Anggota yang sedang menunggu bisa menyiapkan **slide** bagiannya atau mempelajari kode anggota sebelumnya.
- **Setiap anggota me-review PR minimal satu anggota lain**, supaya semua paham keseluruhan proyek. Ini juga persiapan menghadapi tanya jawab.

## 6. Pedoman Git

### Struktur branch
```
feat/eda-preprocessing ─┐
feat/klasifikasi ───────┤  Pull Request   ┌──────┐   dicek jalan   ┌──────┐
feat/clustering ────────┼───────────────▶ │ dev  │ ──────────────▶ │ main │ ──▶ Streamlit Cloud
feat/app-deploy ────────┘  (pemilik merge)└──────┘ (pemilik merge) └──────┘
```

| Branch | Isi | Siapa yang boleh mengubah |
|---|---|---|
| `main` | Versi **stabil**, yang dideploy dan didemokan | **Hanya pemilik repo** (merge dari `dev`) |
| `dev` | Tempat **menggabungkan** pekerjaan semua anggota | **Hanya pemilik repo** (merge PR anggota) |
| `feat/...` | Tempat **bekerja** setiap anggota | Anggota pemilik branch tersebut |

### Aturan dasar
1. **Dilarang push atau commit langsung ke `main` maupun `dev`.** Ini dikunci lewat pengaturan GitHub (Langkah A).
2. Setiap anggota bekerja **hanya di branch sendiri**, yang dibuat **dari `dev`**:
   - `feat/eda-preprocessing` (A1)
   - `feat/klasifikasi` (A2)
   - `feat/clustering` (A3)
   - `feat/app-deploy` (A4)
3. Anggota membuat **Pull Request ke `dev`** (bukan ke `main`), lalu **pemilik repo yang melakukan merge**.
4. **`dev` → `main` hanya dilakukan oleh pemilik repo**, setelah aplikasi di `dev` dicek berjalan dengan baik.
5. **Commit bertahap**: satu commit untuk satu langkah kecil yang selesai, jangan semua pekerjaan dalam satu commit di akhir. Minimal 3–5 commit per anggota. Contoh untuk A1:
   ```
   feat: tambah data main.xlsx dan notebook EDA
   feat: grafik distribusi label dan clickbait per portal
   feat: analisis kata terbanyak dan tanda baca
   feat: fungsi bersihkan_teks di src/preprocessing.py
   feat: simpan data bersih ke data/processed
   ```
6. Format pesan commit: `feat:` (fitur baru), `fix:` (perbaikan), `docs:` (dokumentasi), `chore:` (setup/lain-lain).
7. Folder data yang tidak dipakai (`raw/`, dll.) jangan di-commit. Cukup tulis link Mendeley di README.

### Langkah A — Setup repo (sekali saja, oleh pemilik repo)

**A1. Buat repo kosong di GitHub**
1. Buka https://github.com/new, beri nama `uas-pdd-semester5-2026`.
2. ⚠️ **Jangan centang** *Add a README*, *.gitignore*, atau *license*, karena semuanya sudah ada di folder lokal.
3. Pilih **Public** atau **Private** (baca catatan di A4), lalu klik **Create repository**.

**A2. Push isi folder lokal ke `main`, lalu buat `dev`**
Jalankan di terminal, di dalam folder `uas-pdd-semester5-2026`:
```bash
git init
git add .
git commit -m "chore: setup struktur proyek dan dataset"
git branch -M main
git remote add origin https://github.com/ayuatikahhh/uas-pdd-semester5-2026.git
git push -u origin main

# buat branch dev dari main
git checkout -b dev
git push -u origin dev
```

**A3. Jadikan `dev` sebagai branch default**
**Settings → General → Default branch** → klik ikon ⇄ → pilih `dev` → **Update**.
Dengan begitu anggota otomatis berada di `dev` saat clone, dan Pull Request otomatis mengarah ke `dev`.

**A4. Kunci `main` dan `dev`**
**Settings → Rules → Rulesets → New ruleset → New branch ruleset**. Buat **dua** ruleset:

| Isian | Ruleset 1 | Ruleset 2 |
|---|---|---|
| Ruleset name | `kunci-main` | `kunci-dev` |
| Enforcement status | **Active** | **Active** |
| Bypass list → Add bypass | **Repository admin** (= kamu) | **Repository admin** (= kamu) |
| Target branches → Add target → *Include by pattern* | `main` | `dev` |
| ✅ Restrict updates | dicentang | dicentang |
| ✅ Restrict deletions | dicentang | dicentang |
| ✅ Block force pushes | dicentang | dicentang |

Klik **Create**. Hasilnya: **hanya kamu** (admin) yang bisa mengubah `main` dan `dev`, baik lewat push maupun merge PR. Anggota hanya bisa push ke branch `feat/...` milik mereka.

> ⚠️ **Catatan akun gratis:** ruleset hanya *berlaku* di repo **Public**. Untuk repo **Private**, butuh GitHub Pro. Mahasiswa bisa mendapatkannya **gratis** lewat **GitHub Student Developer Pack** (https://education.github.com/pack, daftar dengan email `@mail.ugm.ac.id`). Kalau tidak bisa keduanya, aturan tetap berlaku sebagai **kesepakatan tim**.

**A5. Undang anggota**
**Settings → Collaborators → Add people** → masukkan username GitHub ketiga anggota. Mereka harus klik **Accept invitation** di email.

**A6. Uji coba kunci** (disarankan)
Minta satu anggota mencoba `git push origin dev` dari laptopnya. Kalau muncul pesan ditolak (*rejected / repository rule violations*), berarti kunci berhasil ✅

### Langkah B — Setup di laptop setiap anggota (sekali saja)
Lihat **[PANDUAN.md](PANDUAN.md) bagian 1–4** (install, `git config`, clone, venv).

### Langkah C — Siklus kerja setiap anggota (ulangi setiap giliran)
```bash
# 1. Ambil versi terbaru dev (WAJIB sebelum mulai)
git checkout dev
git pull origin dev

# 2. Buat branch untuk tugasmu (dari dev)
git checkout -b feat/klasifikasi

# 3. Kerjakan tugas, lalu simpan perubahan (bertahap, berkali-kali)
git add .
git commit -m "feat: training model naive bayes dan svm"

# 4. Kirim ke GitHub
git push -u origin feat/klasifikasi
```
5. Buka GitHub, klik **Compare & pull request**. Pastikan **base: `dev`** ← compare: branch-mu. Tulis ringkasan pekerjaanmu.
6. **Jangan merge sendiri** (memang tidak akan bisa). Kabari pemilik repo bahwa PR sudah siap.

### Langkah D — Tugas pemilik repo setiap giliran
1. Buka PR anggota, lalu cek tab **Commits** (apakah bertahap?) dan tab **Files changed** (apakah hanya file bagiannya yang berubah?).
2. Uji di laptop:
   ```bash
   git fetch origin
   git checkout feat/klasifikasi      # ganti sesuai branch anggota
   # jalankan notebook / aplikasinya, pastikan tidak error
   ```
3. Kalau aman, klik **Merge pull request** di GitHub (ke `dev`).
4. Kabari grup bahwa giliran berikutnya bisa mulai.

### Langkah E — Merge `dev` → `main` (hanya pemilik repo)
Lakukan setelah aplikasi di `dev` dicek berjalan, minimal: **setelah A4 selesai (Hari 8)** dan **sebelum presentasi**.
1. Di GitHub: **Pull requests → New pull request** → **base: `main`** ← **compare: `dev`**.
2. Beri judul, misalnya `Rilis: aplikasi siap demo`, lalu **Create pull request** → **Merge**.
3. Streamlit Cloud dideploy dari branch **`main`**, jadi aplikasi online otomatis ter-update.

### Kalau terjadi conflict
```bash
git checkout dev
git pull origin dev
git checkout feat/nama-branch-kamu
git merge dev
# buka file yang ditandai conflict, pilih isi yang benar, hapus tanda <<<<<<< ======= >>>>>>>
git add .
git commit -m "fix: selesaikan conflict dengan dev"
git push
```
Karena kerja dilakukan bergantian, conflict seharusnya jarang terjadi. Kalau terjadi, hubungi pemilik repo.

### Isi `.gitignore` yang disarankan
```
__pycache__/
.ipynb_checkpoints/
.venv/
venv/
.DS_Store
.env
```

## 7. Jadwal (sesuaikan dengan tanggal presentasi)

| Hari | Kegiatan | Penanggung jawab | Tanggal |
|---|---|---|---|
| 0 | Setup repo & struktur folder | Pemilik repo | … |
| 1–2 | Dataset, EDA, `preprocessing.py` | A1 | … |
| 3–4 | Model klasifikasi, ekspor `.pkl`, halaman Tentang Model | A2 | … |
| 5–6 | Clustering, ekspor `.pkl`, halaman Analisis Topik | A3 | … |
| 7–8 | Halaman utama & Cek Judul, integrasi, deploy | A4 | … |
| 9 | Finalisasi slide Canva (setiap anggota sudah mengisi bagiannya saat menunggu), latihan presentasi | Semua | … |

Total sekitar 9–10 hari.

## 8. Presentasi (maks. 10 menit)

| Urutan | Pembicara | Isi | Durasi |
|---|---|---|---|
| 1 | Mutia (A1) | Masalah, dataset & paper, preprocessing | 2 menit |
| 2 | Safira (A2) | Model terpilih & ekspor model | 2 menit |
| 3 | Rizky (A3) | Clustering & halaman analisis topik | 2 menit |
| 4 | Ayu (A4) | Arsitektur & deployment | 2 menit |
| 5 | Ayu (A4), dibantu semua | Demo langsung aplikasi | 2 menit |

- Slide dibuat bersama di **Canva** (satu file, setiap anggota mengisi halaman bagiannya), sehingga tampilannya seragam.
- Siapkan **video rekaman demo** sebagai cadangan kalau internet atau server bermasalah saat presentasi.

## 9. Definisi Selesai (checklist akhir)

- [ ] Aplikasi bisa dibuka lewat link publik
- [ ] Input judul menghasilkan prediksi + probabilitas
- [ ] Halaman Analisis Topik & Tentang Model berfungsi
- [ ] Semua notebook bisa dijalankan ulang dari awal tanpa error
- [ ] README berisi: deskripsi, cara menjalankan lokal, link aplikasi, sitasi paper & dataset
- [ ] Slide gabungan selesai, latihan presentasi ≤ 10 menit
- [ ] Setiap anggota punya commit dan PR atas namanya sendiri

## 10. Hal yang Perlu Dikonfirmasi ke Dosen

- Soal meminta "melanjutkan proyek sebelum UTS". Pastikan **boleh memakai dataset/topik baru**.
- Klaim dataset CLICK-ID ke kelas supaya tidak bentrok dengan kelompok lain.

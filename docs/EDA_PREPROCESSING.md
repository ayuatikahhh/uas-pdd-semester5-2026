# Dokumentasi EDA dan Preprocessing

## 1. Informasi Proyek

**Nama proyek:** Deteksi Judul Berita Clickbait Berbahasa Indonesia\
**Mata kuliah:** Praktikum Penambangan Data (SVPL261503)\
**Dataset:** CLICK-ID\
**Sumber dataset:** William, A., & Sari, Y. (2020). *CLICK-ID: A novel
dataset for Indonesian clickbait headlines*. Data in Brief, 32, 106231.
https://doi.org/10.1016/j.dib.2020.106231\
**File hasil:** `data/processed/main_preprocessed.csv`

Dokumentasi ini menjelaskan proses eksplorasi data (Exploratory Data
Analysis/EDA), pembersihan, preprocessing teks, pembuatan fitur, dan
pembagian data yang dilakukan pada notebook `01_eda_preprocessing.ipynb`
dengan fungsi preprocessing dari `src/preprocessing.py`.

## 2. Tujuan

Tahap EDA dan preprocessing dilakukan untuk:

1.  Memahami struktur dan karakteristik dataset judul berita.
2.  Memeriksa kualitas data, termasuk missing values dan data duplikat.
3.  Memahami distribusi kelas clickbait dan non-clickbait.
4.  Membersihkan serta menormalisasi teks judul berita.
5.  Menyiapkan representasi teks dan fitur tambahan untuk eksperimen
    klasifikasi.
6.  Membagi data menjadi train dan test dengan mempertahankan proporsi
    kelas.

## 3. Data Understanding

Dataset awal diambil dari sheet `Main Dataset` pada file
`data/raw/main.xlsx`. Notebook memilih kolom indeks 0, 7, dan 8,
kemudian mengubah namanya menjadi:

  Kolom           Keterangan
  --------------- ----------------------
  `title`         Judul berita
  `label`         Label anotasi berita
  `label_score`   Skor anotasi

Data yang digunakan pada tahap awal berjumlah **15.000 baris dan 3
kolom**.

### 3.1 Pemeriksaan struktur dan tipe data

Pemeriksaan dilakukan menggunakan `shape` dan `info()` untuk mengetahui
jumlah baris, kolom, serta tipe data.

Hasil pemeriksaan awal: - Jumlah baris: 15.000. - Jumlah kolom: 3. -
`title` dan `label` bertipe object. - `label_score` bertipe numerik
(`float64`).

### 3.2 Pemeriksaan missing values

Pemeriksaan missing values dilakukan pada ketiga kolom awal. Hasil
notebook menunjukkan tidak terdapat missing values pada `title`,
`label`, maupun `label_score`.

  Kolom             Missing values
  --------------- ----------------
  `title`                        0
  `label`                        0
  `label_score`                  0

Dengan demikian, tidak diperlukan imputasi missing values pada ketiga
kolom tersebut.

### 3.3 Pemeriksaan dan penghapusan duplikasi

Duplikasi ditangani dalam tiga langkah:

1.  **Baris identik** (judul, label, dan skor sama persis) dihapus pada
    data awal menggunakan `drop_duplicates(keep="first")`: **13 baris**.
2.  **Judul sama dengan label berbeda.** Setelah normalisasi teks
    (`title_clean`), ditemukan **8 judul** yang muncul lebih dari sekali
    dengan label yang bertentangan antarsalinan, misalnya *"Panci Goreng
    Meledak di Jerman, Satu Orang Tewas"* (satu salinan non-clickbait,
    satu salinan clickbait). Karena labelnya tidak konsisten dan tidak
    dapat ditentukan mana yang benar, **seluruh salinannya dihapus (17
    baris)**, alih-alih memilih salah satu secara acak berdasarkan
    urutan baris.
3.  **Sisa judul duplikat berlabel sama** setelah normalisasi disimpan
    satu saja: **10 baris** dihapus.

Total **40 baris dihapus** dari 15.000 baris awal sehingga tersisa
**14.960 baris**. Penghapusan 8 judul berlabel bertentangan hanya
berdampak sekitar 0,05% dari data, tetapi membuat setiap label yang
dipakai untuk pelatihan dapat dipertanggungjawabkan.

## 4. Exploratory Data Analysis

### 4.1 Distribusi kelas

Distribusi kelas diperiksa menggunakan `value_counts()` dan
`value_counts(normalize=True)`, kemudian divisualisasikan menggunakan
count plot dan pie chart.

Hasil pada data setelah pembersihan:

  Label                 Jumlah   Persentase
  --------------- ------------ ------------
  Non-clickbait          8.683       58,04%
  Clickbait              6.277       41,96%
  **Total**         **14.960**     **100%**

Distribusi kedua kelas tidak menunjukkan ketimpangan yang ekstrem. Kelas
non-clickbait memiliki jumlah lebih banyak daripada clickbait, tetapi
proporsinya masih relatif berdekatan. Oleh karena itu, distribusi ini
dapat digunakan sebagai dasar eksperimen klasifikasi. Evaluasi model
tetap perlu memperhatikan precision, recall, F1-score, dan confusion
matrix, selain accuracy.

### 4.2 Distribusi skor anotasi

Kolom `label_score` memiliki distribusi berikut:

    Label score   Jumlah
  ------------- --------
             -3    5.279
             -1    3.404
              1    2.966
              3    3.311

Judul dengan skor -3 atau 3 adalah judul yang disepakati ketiga
annotator (setara sheet *All-Agree*), berjumlah **8.590 judul**. Subset
ini dapat diambil langsung dari file hasil dengan filter
`label_score` bernilai -3 atau 3.

Dalam data ini, skor negatif berasosiasi dengan label non-clickbait,
sedangkan skor positif berasosiasi dengan label clickbait. Kolom
`label_score` dipertahankan sebagai informasi anotasi, tetapi **tidak
boleh digunakan sebagai fitur input model klasifikasi**, karena nilainya
berkaitan langsung dengan label target dan dapat menyebabkan target
leakage.

### 4.3 Analisis panjang judul

Panjang judul dihitung berdasarkan jumlah kata pada `text_no_symbol`,
kemudian disimpan pada kolom `word_count`.

Statistik keseluruhan:

  Statistik           Jumlah kata
  ----------------- -------------
  Jumlah data              14.960
  Rata-rata                  9,81
  Standar deviasi            2,36
  Minimum                       2
  Kuartil 1 (Q1)                8
  Median                       10
  Kuartil 3 (Q3)               11
  Maksimum                     20

Statistik berdasarkan kelas:

  Label             Rata-rata kata   Median   Minimum   Maksimum
  --------------- ---------------- -------- --------- ----------
  Clickbait                  10,47       10         2         19
  Non-clickbait               9,33        9         2         20

Notebook juga memvisualisasikan distribusi jumlah kata berdasarkan label
menggunakan histogram. Hasil ini memberikan gambaran karakteristik
panjang judul pada masing-masing kelas. Kolom `word_count` dapat
dipertimbangkan sebagai fitur tambahan dalam eksperimen, bukan sebagai
pengganti representasi teks.

### 4.4 Analisis tanda baca

Tiga fitur biner dibuat untuk melihat keberadaan tanda baca tertentu
pada judul:

-   `has_question`: mendeteksi tanda tanya (`?`).
-   `has_exclam`: mendeteksi tanda seru (`!`).
-   `has_quote`: mendeteksi tanda kutip tunggal (`'`) atau ganda (`"`).

Persentase kemunculan berdasarkan kelas:

  Label             has_question   has_exclam   has_quote
  --------------- -------------- ------------ -----------
  Clickbait                9,78%        4,91%       9,05%
  Non-clickbait            0,14%        0,26%       3,47%

Fitur `has_quote` dibuat dengan regex `r'["\']'`, sehingga mendeteksi
tanda kutip tunggal maupun ganda. Pemeriksaan ulang terhadap
`title_clean` dengan pola yang sama menghasilkan **0 ketidaksesuaian**
pada file hasil preprocessing. Tanda kutip tunggal dapat pula berfungsi
sebagai apostrof, sehingga fitur ini menunjukkan keberadaan karakter
kutip/apostrof dan tidak selalu berarti judul memuat kutipan langsung.

## 5. Data Preprocessing

Preprocessing dilakukan pada kolom `title` dan menghasilkan beberapa
representasi teks. Fungsi utama berada di `src/preprocessing.py`.

### 5.1 Penyeragaman nama kolom dan label

Nama kolom diseragamkan menggunakan `strip()` dan `lower()`. Nilai pada
kolom `label` juga diubah menjadi huruf kecil dan dibersihkan dari spasi
di awal maupun akhir.

### 5.2 Pembentukan target

Kolom `target` dibuat dari kolom `label` dengan aturan:

  Label             Target
  --------------- --------
  non-clickbait          0
  clickbait              1

Kolom `target` menjadi variabel yang diprediksi pada tugas klasifikasi.

### 5.3 Normalisasi judul

Fungsi `normalize_title()` melakukan: - HTML unescape untuk mengubah
entitas HTML menjadi karakter yang sesuai. - Penyeragaman tanda kutip
melengkung menjadi tanda kutip standar. - Penggabungan whitespace
berlebih menjadi satu spasi. - Penghapusan spasi di awal dan akhir teks.

Hasilnya disimpan pada kolom `title_clean`.

### 5.4 Perbaikan artefak encoding

Fungsi `fix_encoding_artifacts()` digunakan untuk menangani beberapa
karakter rusak/artefak encoding yang telah ditentukan di kode, seperti
`¬†` dan pola `‚Ä...`. Fungsi ini juga menghapus karakter non-ASCII yang
tersisa dan merapikan whitespace.

Pemeriksaan pada notebook setelah perbaikan tidak menampilkan baris
`title_clean` yang masih mengandung karakter non-ASCII berdasarkan pola
pemeriksaan yang digunakan.

### 5.5 Case folding dan pembersihan simbol

Dua representasi teks dibuat:

**a. `text_with_symbol`**

-   Mengubah teks menjadi huruf kecil.
-   Merapikan whitespace.
-   Mempertahankan tanda baca dan simbol.

**b. `text_no_symbol`**

-   Mengubah teks menjadi huruf kecil.
-   Mengganti karakter selain huruf `a-z`, angka `0-9`, dan whitespace
    dengan spasi.
-   Merapikan whitespace.

Kedua representasi disimpan agar dapat dibandingkan pada eksperimen
modeling.

### 5.6 Stemming

Kolom `text_stemmed` dibuat dengan menerapkan stemmer bahasa Indonesia
dari pustaka Sastrawi pada `text_no_symbol`. Proses stemming bertujuan
mengubah kata berimbuhan ke bentuk dasarnya.

Stemming dapat mengubah bentuk kata secara signifikan dan dalam beberapa
kasus dapat menghasilkan bentuk yang sama dari judul berbeda. Karena
itu, representasi hasil stemming perlu dievaluasi dan tidak diasumsikan
selalu lebih baik daripada teks tanpa stemming.

### 5.7 Penghapusan teks kosong

Baris dengan `text_stemmed` yang panjang karakternya nol dihapus.
Langkah ini memastikan data yang diteruskan memiliki hasil teks stemming
yang tidak kosong.

## 6. Fitur Tambahan

Selain representasi teks, dataset memiliki fitur berikut:

  Fitur            Tipe/isi   Keterangan
  ---------------- ---------- --------------------------------------
  `word_count`     Numerik    Jumlah kata pada `text_no_symbol`
  `has_question`   Boolean    Apakah judul mengandung `?`
  `has_exclam`     Boolean    Apakah judul mengandung `!`
  `has_quote`      Boolean    Apakah judul mengandung `'` atau `"`

Pemeriksaan ulang menunjukkan `word_count` konsisten dengan jumlah token
hasil pemisahan `text_no_symbol`. Fitur tambahan ini dapat diuji sebagai
fitur pendamping representasi teks, sesuai rancangan eksperimen
modeling.

## 7. Pembagian Data

Data dibagi menggunakan `train_test_split` dengan parameter: -
`test_size=0.2` - `random_state=42` - `stratify=df["target"]`

Hasil pembagian:

  Split             Jumlah   Persentase
  ----------- ------------ ------------
  Train             11.968          80%
  Test               2.992          20%
  **Total**     **14.960**     **100%**

Proporsi target pada kedua split hampir sama:

  Split     Target 0 (non-clickbait)   Target 1 (clickbait)
  ------- -------------------------- ----------------------
  Train                       58,04%                 41,96%
  Test                        58,05%                 41,95%

Parameter stratifikasi digunakan untuk mempertahankan proporsi kelas
pada data train dan test.

**Catatan untuk modeling:** apabila menggunakan TF-IDF atau transformasi
lain yang mempelajari vocabulary/statistik dari data, proses `fit` hanya
boleh dilakukan pada data train. Data test hanya dikenai `transform`.
Jangan melakukan fitting vectorizer pada keseluruhan dataset sebelum
evaluasi.

## 8. Validasi Dataset Hasil Preprocessing

Pemeriksaan terhadap `main_preprocessed.csv` menghasilkan ringkasan
berikut:

  -----------------------------------------------------------------------
  Pemeriksaan                         Hasil
  ----------------------------------- -----------------------------------
  Ukuran dataset                      14.960 baris × 13 kolom

  Missing values                      0 pada seluruh kolom

  Duplikasi seluruh baris             0

  Judul (`title`) unik                14.960

  Judul bersih (`title_clean`) unik   14.960

  `word_count` tidak sesuai jumlah    0 baris
  token `text_no_symbol`              

  Ketidaksesuaian `has_quote` dengan  0 baris
  regex kutip tunggal/ganda           

  Train                               11.968 baris

  Test                                2.992 baris
  -----------------------------------------------------------------------

### 8.1 Catatan duplikasi setelah normalisasi dan stemming

Walaupun tidak ditemukan duplikasi pada seluruh baris maupun pada
`title_clean`, pemeriksaan terhadap representasi teks menemukan beberapa
teks yang sama setelah simbol dihapus atau setelah stemming.

Pada `text_no_symbol` terdapat 3 kelompok teks berulang (6 baris), dan
2 di antaranya tersebar di train dan test. Pada `text_stemmed` terdapat
6 kelompok teks berulang (12 baris dalam kelompok tersebut). Salah satu
kelompok hasil stemming memiliki dua label berbeda, dan 2 kelompok
tersebar di train dan test.

Hal ini dapat terjadi karena judul berbeda dapat menjadi sama setelah
simbol dihapus atau kata di-stemming. Temuan ini perlu diperhatikan oleh
anggota yang mengerjakan modeling, terutama jika `text_stemmed`
digunakan sebagai input. Kasus dengan label berbeda perlu ditinjau
sebagai potensi ambiguitas anotasi. Pengulangan representasi yang
tersebar di train dan test perlu dipertimbangkan ketika menafsirkan
hasil evaluasi. Penanganannya sebaiknya diputuskan dan didokumentasikan
sebelum eksperimen final; jangan menghapus baris secara otomatis tanpa
memeriksa judul dan label asalnya.

## 9. Rekomendasi Penggunaan untuk Modeling

Kolom yang dapat dipertimbangkan:

  -----------------------------------------------------------------------
  Kolom                               Peran
  ----------------------------------- -----------------------------------
  `text_no_symbol`                    Kandidat input teks baseline TF-IDF

  `text_stemmed`                      Alternatif input teks untuk
                                      dibandingkan

  `text_with_symbol`                  Alternatif untuk eksperimen yang
                                      mempertahankan tanda baca

  `word_count`                        Kandidat fitur numerik tambahan

  `has_question`                      Kandidat fitur biner tambahan

  `has_exclam`                        Kandidat fitur biner tambahan

  `has_quote`                         Kandidat fitur biner tambahan

  `target`                            Target klasifikasi

  `split`                             Penanda data train/test
  -----------------------------------------------------------------------

Kolom `label` merupakan label dalam bentuk teks dan `label_score`
merupakan skor anotasi. Keduanya tidak digunakan sebagai fitur input.
Khusus `label_score`, penggunaannya sebagai fitur berisiko menyebabkan
target leakage karena skor tersebut berasosiasi langsung dengan kelas.

Model klasifikasi yang direncanakan dalam proyek adalah Naive Bayes,
Logistic Regression, dan Support Vector Machine (SVM). Perbandingan
model dan pemilihan representasi teks dilakukan pada tahap modeling.

## 10. Kesimpulan

Berdasarkan pemeriksaan terhadap notebook dan file
`main_preprocessed.csv`, dataset hasil preprocessing berisi **14.960
judul berita dan 13 kolom**, tanpa missing values, tanpa judul duplikat,
dan tanpa judul berlabel bertentangan. Distribusi kelas terdiri atas
58,04% non-clickbait dan 41,96% clickbait. Representasi teks, fitur panjang judul, fitur tanda
baca, target, serta pembagian train-test telah disiapkan.

Dengan demikian, dataset **dapat dilanjutkan ke tahap modeling setelah
catatan duplikasi pada representasi teks hasil normalisasi/stemming
ditinjau dan keputusan penanganannya disepakati oleh tim**. Untuk
evaluasi yang valid, transformasi yang mempelajari parameter dari data,
seperti TF-IDF, harus di-fit hanya pada data train.

------------------------------------------------------------------------

*Catatan: angka dan uraian validasi pada dokumen ini merujuk pada hasil
notebook `01_eda_preprocessing.ipynb` dan pemeriksaan file
`main_preprocessed.csv` yang tersedia saat dokumentasi disusun. Jika
proses preprocessing dijalankan ulang dan hasilnya berubah, perbarui
angka pada dokumentasi ini.*

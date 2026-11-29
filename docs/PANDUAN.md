# Panduan Kontribusi

Panduan lengkap: install, clone, setup Python, dan alur kerja Git. Kembali ke [README](../README.md).

Ikuti langkah-langkah ini **berurutan**. Bagian 1–4 cukup dilakukan **sekali** di awal, sedangkan bagian 5 dilakukan **setiap kali kamu mendapat giliran**.

> **Cara membaca panduan ini**
> - Teks di dalam kotak abu-abu adalah **perintah** yang diketik di **Terminal** lalu tekan **Enter**, satu baris setiap kali.
> - Baris yang diawali `#` hanya penjelasan, **tidak perlu diketik**.
> - Kalau ada perbedaan antara **Mac** dan **Windows**, keduanya ditulis.
> - Bagian yang ditulis seperti `<seperti-ini>` harus **diganti** dengan datamu sendiri, tanpa tanda `< >`.

## 1. Install aplikasi yang dibutuhkan (sekali saja)

| Aplikasi | Link | Catatan |
|---|---|---|
| **Git** | https://git-scm.com/downloads | Windows: klik *Next* terus sampai selesai. Mac: biasanya sudah ada. Cek dengan perintah `git --version` |
| **Python** (versi 3.11 atau lebih baru) | https://www.python.org/downloads/ | ⚠️ Windows: **centang "Add python.exe to PATH"** di layar pertama installer |
| **VS Code** | https://code.visualstudio.com/ | Setelah terinstall, buka menu Extensions (ikon kotak-kotak di kiri), lalu install **Python** dan **Jupyter** |
| **Akun GitHub** | https://github.com/signup | Kirim username GitHub-mu ke pemilik repo |

Setelah diundang, **cek email atau notifikasi GitHub, lalu klik "Accept invitation"**. Tanpa langkah ini kamu tidak bisa push.

### Cara membuka Terminal
- **Mac:** tekan `Cmd + Spasi`, ketik **Terminal**, lalu Enter.
- **Windows:** buka **Git Bash** (terinstall bersama Git). Atau di VS Code: menu **Terminal → New Terminal**.

### Cek apakah semua sudah terinstall
```bash
git --version
python3 --version      # Windows: python --version
```
Kalau keduanya menampilkan nomor versi, berarti instalasi berhasil ✅

## 2. Kenalkan dirimu ke Git (sekali saja)

Pakai nama dan email **yang sama dengan akun GitHub-mu**, supaya commit tercatat atas namamu.

```bash
git config --global user.name "<Nama Lengkap Kamu>"
git config --global user.email "<email-akun-github-kamu>"
```

## 3. Clone (unduh) repo ke laptop (sekali saja)

"Clone" artinya menyalin seluruh isi repo dari GitHub ke laptopmu.

### Cara A — Lewat VS Code (paling mudah, disarankan)
1. Buka VS Code.
2. Tekan `Cmd + Shift + P` (Mac) atau `Ctrl + Shift + P` (Windows), lalu ketik **Git: Clone** dan Enter.
3. Pilih **Clone from GitHub**. Browser akan terbuka, lalu **login dan izinkan** VS Code.
4. Pilih repo **`ayuatikahhh/uas-pdd-semester5-2026`**.
5. Pilih folder penyimpanan, misalnya `Documents/Kuliah`.
6. Klik **Open** saat ditanya. Selesai ✅

Dengan cara ini, login GitHub sudah tersimpan, jadi nanti kamu bisa push tanpa memasukkan password.

### Cara B — Lewat Terminal
```bash
# pindah ke folder tempat menyimpan proyek, contoh: Documents
cd Documents

# unduh repo (link-nya ada di tombol hijau "Code" di halaman GitHub repo)
git clone https://github.com/ayuatikahhh/uas-pdd-semester5-2026.git

# masuk ke folder proyek
cd uas-pdd-semester5-2026
```
Lalu buka folder itu di VS Code: **File → Open Folder**.

> ⚠️ Kalau saat push kamu diminta **password**, password akun GitHub **tidak bisa** dipakai. Pilihannya: gunakan **Cara A** (lewat VS Code), atau buat *Personal Access Token* di GitHub (**Settings → Developer settings → Personal access tokens**) lalu masukkan token itu sebagai password.

## 4. Siapkan Python & library (sekali saja)

Jalankan di **Terminal VS Code** (menu **Terminal → New Terminal**). Pastikan terminal sudah berada di folder proyek.

```bash
# 1. Buat "virtual environment" (wadah library khusus proyek ini)
python3 -m venv .venv              # Windows: python -m venv .venv

# 2. Aktifkan
source .venv/bin/activate          # Windows (Git Bash): source .venv/Scripts/activate
                                   # Windows (PowerShell): .venv\Scripts\activate

# 3. Install semua library (butuh beberapa menit)
pip install -r requirements.txt
```

Kalau berhasil, di awal baris terminal akan muncul tulisan **`(.venv)`** ✅

> 💡 Setiap kali membuka terminal baru, **aktifkan lagi venv** (langkah 2) sebelum bekerja.
>
> 💡 Saat membuka notebook `.ipynb` di VS Code, klik **Select Kernel** di pojok kanan atas, lalu pilih **`.venv`**.

---

## 5. Alur kerja setiap giliran (ULANGI SETIAP KALI MENGERJAKAN)

### Gambaran branch di repo ini
```
branch kamu (feat/...)  ──PR──▶  dev  ──▶  main
     ↑ kamu bekerja di sini        ↑ pemilik repo yang merge ke dev dan main
```
- **`main`**: versi final yang dideploy. Kamu **tidak bisa dan tidak boleh** mengubahnya.
- **`dev`**: tempat menggabungkan pekerjaan semua anggota. Kamu **tidak bisa push langsung** ke sini.
- **`feat/...`**: branch milikmu. **Semua pekerjaanmu dilakukan di sini.**

### 🚫 Aturan wajib
1. **JANGAN bekerja di `main` atau `dev`.** Selalu buat branch sendiri dari `dev`.
2. **Commit sedikit-sedikit**, setiap kali satu langkah kecil selesai. Jangan semua pekerjaan dalam satu commit di akhir.
3. **Pull Request selalu ke `dev`**, bukan ke `main`. Yang melakukan merge hanya pemilik repo.
4. Hanya ubah file yang menjadi bagianmu (lihat pembagian tugas di [docs/RANCANGAN.md](RANCANGAN.md)).

### Langkah 1 — Ambil versi terbaru dari `dev` (WAJIB sebelum mulai)
```bash
git checkout dev
git pull origin dev
```

### Langkah 2 — Buat branch untuk tugasmu (dari `dev`)
```bash
git checkout -b <nama-branch>
```
Nama branch sesuai peran:

| Peran | Nama branch |
|---|---|
| A1 | `feat/eda-preprocessing` |
| A2 | `feat/klasifikasi` |
| A3 | `feat/clustering` |
| A4 | `feat/app-deploy` |

Cek posisi branch kapan saja dengan `git branch`. Branch yang aktif ditandai dengan `*`.

### Langkah 3 — Kerjakan & commit bertahap
Setiap kali satu langkah kecil selesai:
```bash
# lihat file apa saja yang berubah
git status

# masukkan perubahan
git add .

# simpan dengan pesan yang jelas
git commit -m "feat: grafik distribusi label"
```
Ulangi langkah ini setiap kali ada kemajuan. Contoh rangkaian commit yang baik:
```
feat: tambah notebook EDA
feat: grafik distribusi label dan clickbait per portal
feat: fungsi bersihkan_teks di src/preprocessing.py
fix: jangan hapus tanda seru saat preprocessing
```

### Langkah 4 — Kirim ke GitHub
Pertama kali push branch:
```bash
git push -u origin <nama-branch>
```
Push berikutnya cukup:
```bash
git push
```

### Langkah 5 — Buat Pull Request (PR)
1. Buka halaman repo di GitHub. Akan muncul tombol kuning **"Compare & pull request"**. Klik tombol itu.
2. ⚠️ Pastikan **base: `dev`** ← **compare: `<nama-branch>`**. Kalau base masih `main`, klik lalu ganti ke `dev`.
3. Tulis judul dan penjelasan singkat tentang apa yang kamu kerjakan.
4. Klik **Create pull request**.
5. **Kabari pemilik repo di grup** bahwa PR sudah siap. Tombol Merge memang terkunci untukmu, dan pemilik repo yang akan melakukannya.

Kalau pemilik repo meminta revisi, cukup perbaiki, lalu `git add .`, `git commit`, dan `git push` lagi di branch yang sama. PR akan otomatis ter-update.

### Langkah 6 — Setelah PR di-merge
Pemilik repo akan mengabari grup, lalu anggota berikutnya mulai dari **Langkah 1**.

---

## 6. Masalah yang sering terjadi

| Masalah | Solusi |
|---|---|
| `git: command not found` | Git belum terinstall. Ulangi bagian 1, lalu tutup dan buka lagi terminal |
| `python3: command not found` (Windows) | Pakai `python`, bukan `python3`. Kalau tetap gagal, install ulang Python dan **centang "Add to PATH"** |
| PowerShell: *running scripts is disabled* | Jalankan `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, ketik `Y`, lalu aktifkan venv lagi |
| `ModuleNotFoundError: No module named ...` | venv belum aktif. Jalankan `source .venv/bin/activate` (atau versi Windows-nya), lalu ulangi |
| Push ditolak: `Permission denied` / `403` | Undangan belum di-accept, atau login GitHub belum benar. Cek email undangan, lalu gunakan Cara A di bagian 3 |
| Ternyata sudah terlanjur bekerja di `dev` atau `main` | **Jangan panik.** Jalankan `git checkout -b <nama-branch>`: perubahanmu yang belum di-commit ikut pindah ke branch baru, lalu commit di sana |
| Push ditolak: *repository rule violations* / *protected branch* | Kamu mencoba push ke `dev`/`main`. Cek dengan `git branch`, lalu pindah ke branch `feat/...` milikmu |
| Muncul *conflict* | Jangan panik dan jangan hapus apa pun. Hubungi pemilik repo |
| Bingung sedang di branch mana | `git branch` (yang ditandai `*` adalah branch aktif) |

## 7. Menjalankan aplikasi

Setelah aplikasi dibuat (giliran A4), jalankan:
```bash
streamlit run app/app.py
```
Browser akan terbuka otomatis di `http://localhost:8501`. Untuk menghentikan, tekan `Ctrl + C` di terminal.

"""Design system aplikasi: warna, ikon, gaya, dan komponen yang dipakai bersama.

`pasang_gaya()` sudah dipanggil di app/app.py, jadi setiap halaman di app/halaman/
otomatis memakai gaya ini.

Komponen yang langsung tampil:

    from tampilan import banner, kartu_statistik, kartu_judul, kartu_langkah, kartu_hasil, kartu_pesan

    banner("Judul", "Deskripsi", label_atas="Label kecil", ringkas=True)
    kartu_statistik([{"label": "Akurasi", "nilai": "91%", "catatan": "data uji"}])
    kartu_judul([("Judul berita ...", True), ("Judul lain ...", False)])
    kartu_langkah([("ketik", "Judul langkah", "Penjelasan")])

Potongan HTML untuk menyusun dashboard sendiri (gabungkan, lalu tampilkan dengan st.html):

    html_statistik(...), html_berita(...), html_langkah_baris(...), chip(...), ikon(...)
    Grid 12 kolom: <div class="cb-dash"><div class="span-8">...</div><div class="span-4">...</div></div>

Untuk membungkus elemen Streamlit (input, tombol, grafik) dalam kartu putih,
pakai container dengan key yang diawali "kartu":

    with st.container(key="kartu_input"):
        st.text_input(...)

Aturan: jangan pakai emoji. Ikon hanya dari IKON di bawah (ikon garis/outline).

Skala spasi (padding, margin, gap) memakai grid 4 px. Pakai HANYA nilai berikut:
    2px = 0.125rem  (jarak sangat kecil, mis. antar-baris teks kecil)
    4px = 0.25rem   8px = 0.5rem   12px = 0.75rem   16px = 1rem
    20px = 1.25rem  24px = 1.5rem  32px = 2rem      (kelipatan 4 px lainnya bila perlu)
Jangan memakai nilai seperti 0.35rem atau 0.9rem: jaraknya jadi tidak seragam antar-kartu.
"""

import base64
from html import escape

import streamlit as st

# ------------------------------------------------------------------ Warna
UNGU = "#6D4AE8"
UNGU_MUDA = "#EDE9FE"
AUBERGINE = "#2A1748"
TEKS = "#1F1A33"
TEKS_PUDAR = "#6B6880"
GARIS = "#ECE8F8"

# ------------------------------------------------------------------ Ikon outline
# Ikon garis 24x24 dengan ketebalan garis seragam (gaya Lucide, lisensi ISC).
IKON = {
    "ketik": '<path d="M12 20h9"/><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4Z"/>',
    "proses": (
        '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/>'
        '<path d="M15 2v2M15 20v2M2 15h2M2 9h2M20 15h2M20 9h2M9 2v2M9 20v2"/>'
    ),
    "grafik": '<path d="M3 3v18h18"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
    "cari": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "data": (
        '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14a9 3 0 0 0 18 0V5"/>'
        '<path d="M3 12a9 3 0 0 0 18 0"/>'
    ),
    "aman": '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/>',
    "waspada": (
        '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/>'
        '<path d="M12 9v4"/><path d="M12 17h.01"/>'
    ),
    "tim": (
        '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/>'
        '<path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>'
    ),
}


def ikon(nama: str, ukuran: int = 22, warna: str = UNGU) -> str:
    """HTML <img> berisi ikon outline dari IKON.

    st.html membuang tag <svg> demi keamanan, jadi SVG dikemas sebagai gambar
    (data URI) yang tetap diizinkan.
    """
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{ukuran}" height="{ukuran}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{warna}" stroke-width="1.75" '
        f'stroke-linecap="round" stroke-linejoin="round">{IKON[nama]}</svg>'
    )
    data = base64.b64encode(svg.encode()).decode()
    return f'<img src="data:image/svg+xml;base64,{data}" width="{ukuran}" height="{ukuran}" alt="">'


_CSS = f"""
<style>
:root {{
    --cb-ungu: {UNGU};
    --cb-ungu-muda: {UNGU_MUDA};
    --cb-aubergine: {AUBERGINE};
    --cb-teks: {TEKS};
    --cb-teks-pudar: {TEKS_PUDAR};
    --cb-garis: {GARIS};
    --cb-bayangan: 0 1px 2px rgba(42, 23, 72, 0.04), 0 4px 16px rgba(42, 23, 72, 0.05);
}}

/* ---------- Kerangka halaman: lebar penuh, jarak atas-bawah ringkas */
[data-testid="stMainBlockContainer"] {{
    max-width: 1440px;
    padding: 1.75rem 2rem 1.5rem;
}}

/* ---------- Tombol & menu sidebar: tinggi minimal 44px (target sentuh yang nyaman) */
.stButton button, .stFormSubmitButton button {{
    min-height: 44px;
    font-weight: 600;
}}
/* Pilihan contoh (pills): teks panjang turun ke baris berikutnya, tidak dipotong */
.stButtonGroup button {{ height: auto; min-height: 36px; white-space: normal; text-align: left; }}
.stButtonGroup button * {{ white-space: normal !important; overflow: visible !important; text-overflow: clip !important; }}
[data-testid="stSidebarNavLink"] {{
    min-height: 44px;
    display: flex;
    align-items: center;
    padding-left: 0.75rem;
    margin-bottom: 0.25rem;
}}

/* ---------- Tinggi area isi = tinggi layar dikurangi banner & jarak,
   supaya kartu memanjang sampai bawah tanpa membuat halaman bisa di-scroll */
:root {{ --cb-tinggi-isi: calc(100vh - 16.8rem); --cb-tinggi-dash: calc(100vh - 3.4rem); }}
[class*="st-key-kartu_input"], .cb-isi-penuh {{ min-height: var(--cb-tinggi-isi); box-sizing: border-box; }}

/* ---------- Dashboard dua area (kiri lebar, kanan sempit), panel terakhir memanjang */
.cb-dash.penuh {{ min-height: var(--cb-tinggi-dash); align-items: stretch; grid-template-rows: auto 1fr; }}
.cb-kolom {{ display: flex; flex-direction: column; gap: 1rem; min-height: 100%; }}
.cb-dash .cb-kolom > * {{ height: auto; }}
.cb-dash .cb-kolom > .cb-tumbuh {{ flex: 1; }}

/* ---------- Tabel ringkas (tim & sumber) */
.cb-tabel {{ width: 100%; border-collapse: collapse; font-size: 0.85rem; }}
.cb-tabel th {{
    text-align: left; font-size: 0.75rem; font-weight: 700; color: var(--cb-teks-pudar);
    padding: 0 0 0.5rem; border-bottom: 1px solid #F0EDFA;
}}
.cb-tabel td {{ padding: 0.5rem 0.5rem 0.5rem 0; border-bottom: 1px solid #F0EDFA; vertical-align: top; color: var(--cb-teks); line-height: 1.4; }}
.cb-tabel tr:last-child td {{ border-bottom: none; padding-bottom: 0; }}
.cb-tabel td.pudar {{ color: var(--cb-teks-pudar); white-space: nowrap; width: 1%; }}
.cb-tabel td.kanan {{ text-align: right; }}
.cb-tabel td:last-child, .cb-tabel th:last-child {{ padding-right: 0; }}
.cb-tabel .nim {{ display: block; font-size: 0.75rem; color: var(--cb-teks-pudar); }}
.cb-tabel a {{ color: var(--cb-ungu); font-weight: 600; text-decoration: none; }}

/* ---------- Kartu putih dasar (dipakai komponen & container key="kartu...") */
.cb-kartu, [class*="st-key-kartu"] {{
    background: #FFFFFF;
    border: 1px solid var(--cb-garis);
    border-radius: 1.25rem;
    box-shadow: var(--cb-bayangan);
}}
[class*="st-key-kartu"] {{ padding: 1.25rem 1.25rem 1rem; }}
/* Kotak input judul: lebih tinggi supaya judul panjang terlihat utuh */
.st-key-kartu_input textarea {{ height: 170px !important; min-height: 170px !important; }}

/* ---------- Banner */
.cb-banner {{
    position: relative;
    overflow: hidden;
    box-sizing: border-box;
    background: linear-gradient(120deg, var(--cb-aubergine) 0%, #4A2A8A 55%, var(--cb-ungu) 100%);
    color: #FFFFFF;
    padding: 2rem 2rem 1.75rem;
    border-radius: 1.5rem;
}}
.cb-banner::before, .cb-banner::after {{
    content: "";
    position: absolute;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.08);
}}
.cb-banner::before {{ width: 260px; height: 260px; right: -60px; top: -90px; }}
.cb-banner::after  {{ width: 160px; height: 160px; right: 140px; bottom: -90px; background: rgba(255, 181, 71, 0.18); }}
.cb-banner > * {{ position: relative; }}
.cb-eyebrow {{
    display: inline-block;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    background: rgba(255, 255, 255, 0.14);
    padding: 0.25rem 0.75rem;
    border-radius: 999px;
    margin: 0 0 0.75rem;
}}
.cb-banner h1 {{
    color: #FFFFFF;
    font-size: 2rem;
    font-weight: 800;
    line-height: 1.2;
    margin: 0 0 0.5rem;
    padding: 0;
}}
.cb-banner p {{ font-size: 0.98rem; line-height: 1.55; margin: 0; opacity: 0.85; max-width: 36rem; }}
.cb-banner.ringkas {{ padding: 1.25rem 1.75rem; border-radius: 1.25rem; }}
.cb-banner.ringkas h1 {{ font-size: 1.5rem; margin-bottom: 0.25rem; }}
.cb-banner.ringkas p {{ font-size: 0.92rem; }}

/* ---------- Grid */
.cb-grid {{ display: grid; gap: 1rem; margin: 0.25rem 0 0.5rem; }}
.cb-grid.k2 {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
.cb-grid.k3 {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}

.cb-dash {{ display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); gap: 1rem; }}
.cb-dash > .span-4  {{ grid-column: span 4; }}
.cb-dash > .span-5  {{ grid-column: span 5; }}
.cb-dash > .span-7  {{ grid-column: span 7; }}
.cb-dash > .span-8  {{ grid-column: span 8; }}
.cb-dash > .span-12 {{ grid-column: span 12; }}

/* ---------- Panel (kartu besar berjudul) */
.cb-panel {{ padding: 1.25rem 1.25rem; height: 100%; box-sizing: border-box; }}
.cb-panel h3 {{ font-size: 1.05rem; font-weight: 700; color: var(--cb-teks); margin: 0 0 0.25rem; padding: 0; }}
.cb-panel > p {{ font-size: 0.85rem; line-height: 1.5; color: var(--cb-teks-pudar); margin: 0 0 1rem; }}

/* ---------- Kartu statistik */
.cb-stat {{ padding: 1rem 1.25rem; height: 100%; box-sizing: border-box; }}
.cb-stat .cb-stat-label {{ font-size: 0.85rem; font-weight: 600; color: var(--cb-teks-pudar); margin: 0 0 0.25rem; }}
.cb-stat .cb-stat-nilai {{ font-size: 1.75rem; font-weight: 800; color: var(--cb-teks); margin: 0 0 0.5rem; line-height: 1.15; }}
.cb-stat .cb-stat-catatan {{ font-size: 0.78rem; color: var(--cb-teks-pudar); margin: 0; }}
.cb-stat.gelap {{ background: linear-gradient(150deg, var(--cb-aubergine), #3D2468); border-color: transparent; }}
.cb-stat.gelap .cb-stat-label, .cb-stat.gelap .cb-stat-catatan {{ color: rgba(255, 255, 255, 0.7); }}
.cb-stat.gelap .cb-stat-nilai {{ color: #FFFFFF; }}

/* ---------- Chip / pill */
.cb-chip {{
    display: inline-block;
    font-size: 0.72rem;
    font-weight: 700;
    padding: 0.25rem 0.5rem;
    border-radius: 999px;
    margin-right: 0.25rem;
}}
.cb-chip.oranye {{ background: #FFF1E0; color: #C2650A; }}
.cb-chip.hijau  {{ background: #E3F6E8; color: #23843F; }}
.cb-chip.ungu   {{ background: var(--cb-ungu-muda); color: var(--cb-ungu); }}
.cb-stat.gelap .cb-chip {{ background: rgba(255, 255, 255, 0.14); color: #FFFFFF; }}

/* ---------- Kartu judul berita */
.cb-berita {{ padding: 1rem 1rem; }}
.cb-berita p {{ font-size: 0.95rem; font-weight: 600; line-height: 1.45; color: var(--cb-teks); margin: 0.5rem 0 0; }}
.cb-panel .cb-berita {{ background: #FAF9FE; border: 1px solid #F0EDFA; border-radius: 0.9rem; padding: 0.75rem 1rem; }}
.cb-panel .cb-berita p {{ font-size: 0.9rem; }}

/* ---------- Kartu langkah */
.cb-langkah {{ padding: 1rem 1.25rem; }}
.cb-ikon {{
    width: 2.6rem; height: 2.6rem; flex: none;
    display: flex; align-items: center; justify-content: center;
    background: var(--cb-ungu-muda);
    border-radius: 0.9rem;
    margin-bottom: 0.75rem;
}}
.cb-langkah h4 {{ font-size: 1rem; font-weight: 700; color: var(--cb-teks); margin: 0 0 0.25rem; padding: 0; }}
.cb-langkah p {{ font-size: 0.86rem; line-height: 1.5; color: var(--cb-teks-pudar); margin: 0; }}

/* ---------- Baris langkah (versi ringkas di dalam panel) */
.cb-baris-langkah {{ display: flex; gap: 1rem; align-items: flex-start; padding: 0.75rem 0; border-top: 1px solid #F0EDFA; }}
.cb-baris-langkah:first-of-type {{ border-top: none; padding-top: 0.25rem; }}
.cb-baris-langkah .cb-ikon {{ margin: 0; }}
.cb-baris-langkah h4 {{ font-size: 0.95rem; font-weight: 700; color: var(--cb-teks); margin: 0.125rem 0 0.25rem; padding: 0; }}
.cb-baris-langkah p {{ font-size: 0.84rem; line-height: 1.45; color: var(--cb-teks-pudar); margin: 0; }}

/* ---------- Kartu hasil prediksi */
.cb-hasil {{ padding: 1.5rem 1.5rem; border-width: 1.5px; }}
.cb-hasil.oranye {{ border-color: #F5C89A; }}
.cb-hasil.hijau  {{ border-color: #A8DDB5; }}
.cb-hasil-atas {{ display: flex; align-items: center; gap: 1rem; margin-bottom: 1rem; }}
.cb-hasil-ikon {{
    width: 3rem; height: 3rem; flex: none;
    display: flex; align-items: center; justify-content: center;
    border-radius: 0.9rem;
}}
.cb-hasil.oranye .cb-hasil-ikon {{ background: #FFF1E0; }}
.cb-hasil.hijau  .cb-hasil-ikon {{ background: #E3F6E8; }}
.cb-hasil-kecil {{ font-size: 0.8rem; font-weight: 600; color: var(--cb-teks-pudar); margin: 0; }}
.cb-hasil-label {{ font-size: 1.5rem; font-weight: 800; margin: 0; line-height: 1.2; }}
.cb-hasil.oranye .cb-hasil-label {{ color: #C2650A; }}
.cb-hasil.hijau  .cb-hasil-label {{ color: #23843F; }}
.cb-hasil-judul {{
    font-size: 0.95rem; line-height: 1.5; color: var(--cb-teks);
    background: #FAF9FE; border-radius: 0.75rem; padding: 0.75rem 1rem; margin: 0 0 1rem;
}}
.cb-baris {{ display: flex; justify-content: space-between; font-size: 0.85rem; font-weight: 600; color: var(--cb-teks); margin: 0 0 0.5rem; }}
.cb-bar {{ height: 0.55rem; background: #F0EEF7; border-radius: 999px; overflow: hidden; margin-bottom: 1rem; }}
.cb-bar > div {{ height: 100%; border-radius: 999px; }}
.cb-hasil.oranye .cb-bar > div {{ background: #F08C2E; }}
.cb-hasil.hijau  .cb-bar > div {{ background: #37B24D; }}
.cb-hasil-sub {{ font-size: 0.8rem; font-weight: 600; color: var(--cb-teks-pudar); margin: 0 0 0.5rem; }}
.cb-hasil .cb-chip {{ margin-bottom: 0.25rem; }}
.cb-isi-penuh.ada-tombol {{ min-height: calc(var(--cb-tinggi-isi) - 3.65rem); }}
/* Bagian topik di kartu hasil: hasil model clustering untuk judul yang sama */
.cb-hasil-topik {{ border-top: 1px solid #F0EDFA; margin-top: 0.75rem; padding-top: 0.75rem; }}
.cb-hasil-topik .nama {{ font-size: 1.05rem; font-weight: 800; color: #2A1748; margin: 0 0 0.25rem; }}
.cb-hasil-topik .konteks {{ font-size: 0.82rem; line-height: 1.45; color: var(--cb-teks-pudar); margin: 0; }}
.cb-hasil-topik .konteks b {{ color: var(--cb-teks); }}

/* ---------- Kartu pesan (keadaan kosong / model belum ada) */
.cb-pesan {{ display: flex; gap: 1rem; align-items: flex-start; padding: 1rem 1.25rem; }}
.cb-pesan .cb-ikon {{ margin: 0; }}
.cb-pesan h4 {{ font-size: 1rem; font-weight: 700; color: var(--cb-teks); margin: 0 0 0.25rem; padding: 0; }}
.cb-pesan p {{ font-size: 0.88rem; line-height: 1.5; color: var(--cb-teks-pudar); margin: 0; }}
.cb-pesan code {{ font-size: 0.8rem; background: var(--cb-ungu-muda); color: var(--cb-ungu); padding: 0.125rem 0.25rem; border-radius: 0.35rem; }}
.cb-pesan.besar {{ flex-direction: column; align-items: center; text-align: center; justify-content: center; padding: 2rem; }}

/* ---------- Kotak info di bawah sidebar */
.cb-sidebar-info {{ background: #F5F3FF; border-radius: 1rem; padding: 1rem 1rem; }}
.cb-sidebar-info h4 {{ font-size: 0.85rem; font-weight: 700; color: var(--cb-teks); margin: 0 0 0.25rem; padding: 0; }}
.cb-sidebar-info p {{ font-size: 0.78rem; line-height: 1.45; color: var(--cb-teks-pudar); margin: 0; }}

/* ---------- Riwayat pengecekan: kartu setinggi layar, daftarnya scroll sendiri */
.cb-riwayat {{
    display: flex; flex-direction: column; box-sizing: border-box;
    padding: 1rem 1.25rem;
    height: var(--cb-tinggi-isi);
}}
.cb-riwayat.ada-tombol {{ height: calc(var(--cb-tinggi-isi) - 3.65rem); }}
.cb-riwayat-kepala {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem; }}
.cb-riwayat-kepala h3 {{ font-size: 1rem; font-weight: 700; color: var(--cb-teks); margin: 0; padding: 0; }}
.cb-riwayat-daftar {{ flex: 1; min-height: 0; overflow-y: auto; margin-right: -0.5rem; padding-right: 0.5rem; }}
.cb-riwayat-item {{ padding: 0.75rem 0; border-top: 1px solid #F0EDFA; }}
.cb-riwayat-item:first-child {{ border-top: none; padding-top: 0.125rem; }}
.cb-riwayat-item p {{
    font-size: 0.85rem; font-weight: 600; line-height: 1.4; color: var(--cb-teks); margin: 0.25rem 0 0;
    display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
}}
.cb-riwayat-item .cb-persen {{ font-size: 0.75rem; font-weight: 600; color: var(--cb-teks-pudar); }}
.cb-riwayat-item .cb-topik {{ font-size: 0.74rem; font-weight: 600; color: var(--cb-ungu); margin: 0.125rem 0 0; }}
.cb-riwayat-kosong {{ font-size: 0.85rem; line-height: 1.5; color: var(--cb-teks-pudar); margin: 0; }}

/* ---------- Kolom setinggi area isi (dipakai halaman Tentang Model) */
.cb-kolom.isi-penuh {{ min-height: var(--cb-tinggi-isi); box-sizing: border-box; }}
.cb-kolom.isi-penuh.ada-tombol {{ min-height: calc(var(--cb-tinggi-isi) - 3.65rem); }}
.cb-kolom > .cb-tumbuh {{ flex: 1; }}
.cb-grid.k4 {{ grid-template-columns: repeat(4, minmax(0, 1fr)); margin: 0; }}

/* ---------- Perbandingan algoritma: satu baris per algoritma, dua batang (Main & All-Agree) */
.cb-legenda {{ display: flex; gap: 1rem; font-size: 0.78rem; font-weight: 600; color: var(--cb-teks-pudar); margin: 0 0 0.5rem; }}
.cb-legenda i {{ display: inline-block; width: 0.7rem; height: 0.7rem; border-radius: 0.2rem; margin-right: 0.25rem; vertical-align: -0.05rem; }}
.cb-algo {{
    display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 6fr); gap: 1.25rem; align-items: center;
    padding: 0.75rem 0; border-top: 1px solid #F0EDFA;
}}
.cb-legenda + .cb-algo {{ border-top: none; padding-top: 0.25rem; }}
.cb-algo-kepala {{ display: flex; flex-wrap: wrap; align-items: center; gap: 0.25rem 0.5rem; margin: 0 0 0.25rem; }}
.cb-algo h4 {{ font-size: 0.95rem; font-weight: 700; color: var(--cb-teks); margin: 0; padding: 0; }}
.cb-algo p {{ font-size: 0.78rem; line-height: 1.4; color: var(--cb-teks-pudar); margin: 0; }}
.cb-batang {{ display: grid; grid-template-columns: 4.3rem 1fr 3rem; align-items: center; gap: 0.5rem; font-size: 0.78rem; margin: 0.25rem 0; }}
.cb-batang span:first-child {{ color: var(--cb-teks-pudar); font-weight: 600; }}
.cb-batang span:last-child {{ text-align: right; font-weight: 700; color: var(--cb-teks); }}
.cb-batang .cb-bar {{ margin: 0; height: 0.5rem; }}
.cb-batang .cb-bar > div.main {{ background: var(--cb-ungu); }}
.cb-batang .cb-bar > div.agree {{ background: #B9A6F5; }}

/* ---------- Confusion matrix 2x2 */
.cb-cm {{ display: grid; grid-template-columns: 6.2rem 1fr 1fr; gap: 0.5rem; font-size: 0.78rem; }}
.cb-cm .kepala {{ font-weight: 600; color: var(--cb-teks-pudar); text-align: center; align-self: end; }}
.cb-cm .sisi {{ font-weight: 600; color: var(--cb-teks-pudar); align-self: center; line-height: 1.3; }}
.cb-cm .sel {{ border-radius: 0.75rem; padding: 0.5rem 0.5rem; text-align: center; }}
.cb-cm .sel b {{ display: block; font-size: 1.2rem; font-weight: 800; line-height: 1.2; }}
.cb-cm .sel small {{ font-size: 0.72rem; font-weight: 600; }}
.cb-cm .benar {{ background: var(--cb-ungu-muda); color: #4A2A8A; }}
.cb-cm .salah {{ background: #FFF1E0; color: #C2650A; }}
.cb-panel > p.cb-catatan-kecil {{ font-size: 0.75rem; line-height: 1.45; color: var(--cb-teks-pudar); margin: 0.75rem 0 0; }}

/* ---------- Layar laptop yang pendek: lebih rapat supaya tetap muat satu layar */
@media (max-height: 760px) and (min-width: 901px) {{
    :root {{ --cb-tinggi-isi: calc(100vh - 11.5rem); --cb-tinggi-dash: calc(100vh - 2rem); }}
    [data-testid="stMainBlockContainer"] {{ padding: 1rem 2rem 0.75rem; }}
    .cb-kolom {{ gap: 0.75rem; }}
    .st-key-kartu_input textarea {{ height: 92px !important; min-height: 92px !important; }}
    .cb-tabel td {{ padding-top: 0.5rem; padding-bottom: 0.5rem; }}
    .cb-dash, .cb-grid {{ gap: 0.75rem; }}
    .cb-banner {{ padding: 1.25rem 1.75rem; }}
    .cb-banner .cb-eyebrow {{ display: none; }}
    .cb-banner h1 {{ font-size: 1.6rem; margin-bottom: 0.25rem; }}
    .cb-banner p {{ font-size: 0.9rem; }}
    .cb-banner.ringkas {{ padding: 1rem 1.5rem; }}
    .cb-banner.ringkas h1 {{ font-size: 1.35rem; }}
    .cb-stat {{ padding: 0.75rem 1rem; }}
    .cb-stat .cb-stat-nilai {{ font-size: 1.5rem; margin-bottom: 0.5rem; }}
    .cb-panel {{ padding: 1rem 1.25rem; }}
    .cb-panel > p {{ margin-bottom: 0.75rem; }}
    .cb-panel .cb-berita {{ padding: 0.75rem 0.75rem; }}
    .cb-panel .cb-berita p {{ font-size: 0.85rem; margin-top: 0.25rem; }}
    .cb-baris-langkah {{ padding: 0.5rem 0; }}
    .cb-algo {{ padding: 0.5rem 0; }}
    .cb-cm .sel {{ padding: 0.25rem 0.5rem; }}
    .cb-cm .sel b {{ font-size: 1.05rem; }}
}}

/* ---------- Sidebar ditutup: Streamlit memunculkan bilah atas (60px) berisi logo & tombol buka.
   Geser konten ke bawah supaya banner tidak tertutup, dan kurangi tinggi kartu sebanyak itu. */
:root:has(#stSidebar[data-collapsed="true"]) {{
    --cb-tinggi-isi: calc(100vh - 17.05rem);
    --cb-tinggi-dash: calc(100vh - 5.9rem);
}}
:root:has(#stSidebar[data-collapsed="true"]) [data-testid="stMainBlockContainer"] {{ padding-top: 4.25rem; }}
:root:has(#stSidebar[data-collapsed="true"]) .cb-banner .cb-eyebrow {{ display: none; }}
@media (max-height: 760px) and (min-width: 901px) {{
    :root:has(#stSidebar[data-collapsed="true"]) {{
        --cb-tinggi-isi: calc(100vh - 13.95rem);
        --cb-tinggi-dash: calc(100vh - 5.25rem);
    }}
    :root:has(#stSidebar[data-collapsed="true"]) .cb-banner {{ padding-top: 0.75rem; padding-bottom: 0.75rem; }}
    :root:has(#stSidebar[data-collapsed="true"]) .cb-dash,
    :root:has(#stSidebar[data-collapsed="true"]) .cb-kolom {{ gap: 0.5rem; }}
    :root:has(#stSidebar[data-collapsed="true"]) .cb-algo {{ padding: 0.5rem 0; }}
    :root:has(#stSidebar[data-collapsed="true"]) .cb-cm {{ gap: 0.25rem; }}
    :root:has(#stSidebar[data-collapsed="true"]) .cb-tabel td {{ padding-top: 0.25rem; padding-bottom: 0.25rem; }}
}}

/* ---------- Layar kecil (HP / tablet): susun ke bawah */
@media (max-width: 900px) {{
    :root {{ --cb-tinggi-isi: auto; --cb-tinggi-dash: auto; }}
    .cb-riwayat, .cb-riwayat.ada-tombol {{ height: auto; }}
    .cb-riwayat-daftar {{ max-height: 20rem; }}
    [data-testid="stMainBlockContainer"] {{ padding: 1.25rem 1rem; }}
    .cb-dash > [class*="span-"] {{ grid-column: span 12; }}
    .cb-grid.k2, .cb-grid.k3 {{ grid-template-columns: minmax(0, 1fr); }}
    .cb-grid.k4 {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    .cb-algo {{ grid-template-columns: minmax(0, 1fr); gap: 0.5rem; }}
    .cb-banner {{ padding: 1.5rem 1.25rem; }}
    .cb-banner h1 {{ font-size: 1.6rem; }}
}}
</style>
"""


def pasang_gaya() -> None:
    """Pasang CSS design system. Cukup dipanggil sekali di app/app.py."""
    st.html(_CSS)


# ------------------------------------------------------------------ Potongan HTML
def chip(teks: str, warna: str = "ungu") -> str:
    """HTML chip kecil. warna: 'ungu', 'hijau', atau 'oranye'."""
    return f'<span class="cb-chip {warna}">{escape(teks)}</span>'


def html_banner(judul: str, deskripsi: str, label_atas: str = "", ringkas: bool = False) -> str:
    atas = f'<span class="cb-eyebrow">{escape(label_atas)}</span>' if label_atas else ""
    kelas = "cb-banner ringkas" if ringkas else "cb-banner"
    return f'<div class="{kelas}">{atas}<h1>{escape(judul)}</h1><p>{escape(deskripsi)}</p></div>'


def html_statistik(label: str, nilai: str, catatan: str = "", isi_chip: str = "",
                   warna_chip: str = "ungu", gelap: bool = False) -> str:
    bawah = (chip(isi_chip, warna_chip) if isi_chip else "") + escape(catatan)
    kelas = "cb-kartu cb-stat gelap" if gelap else "cb-kartu cb-stat"
    return (
        f'<div class="{kelas}"><p class="cb-stat-label">{escape(label)}</p>'
        f'<p class="cb-stat-nilai">{escape(nilai)}</p><p class="cb-stat-catatan">{bawah}</p></div>'
    )


def html_berita(judul: str, clickbait: bool) -> str:
    label = chip("Clickbait", "oranye") if clickbait else chip("Bukan clickbait", "hijau")
    return f'<div class="cb-kartu cb-berita">{label}<p>{escape(judul)}</p></div>'


def html_langkah_baris(nama_ikon: str, judul: str, isi: str) -> str:
    return (
        f'<div class="cb-baris-langkah"><div class="cb-ikon">{ikon(nama_ikon)}</div>'
        f"<div><h4>{escape(judul)}</h4><p>{escape(isi)}</p></div></div>"
    )


# ------------------------------------------------------------------ Komponen siap tampil
def banner(judul: str, deskripsi: str, label_atas: str = "", ringkas: bool = False) -> None:
    """Banner bergradasi ungu di bagian atas halaman. ringkas=True untuk versi pendek."""
    st.html(html_banner(judul, deskripsi, label_atas, ringkas))


def kartu_statistik(daftar: list[dict]) -> None:
    """Deretan kartu angka. Kartu pertama berwarna gelap sebagai sorotan.

    Setiap item: {"label": str, "nilai": str, "catatan": str, "chip": str, "warna_chip": str}
    ("catatan", "chip", dan "warna_chip" boleh tidak diisi).
    """
    kartu = [
        html_statistik(d["label"], d["nilai"], d.get("catatan", ""), d.get("chip", ""),
                       d.get("warna_chip", "ungu"), gelap=(i == 0))
        for i, d in enumerate(daftar)
    ]
    st.html(f'<div class="cb-grid k3">{"".join(kartu)}</div>')


def kartu_judul(daftar: list[tuple[str, bool]]) -> None:
    """Kartu contoh judul berita. Setiap item: (judul, apakah_clickbait)."""
    st.html(f'<div class="cb-grid k2">{"".join(html_berita(j, c) for j, c in daftar)}</div>')


def kartu_langkah(daftar: list[tuple[str, str, str]]) -> None:
    """Kartu langkah ber-ikon. Setiap item: (nama_ikon, judul, penjelasan).

    nama_ikon diambil dari IKON: ketik, proses, grafik, cari, data, aman, waspada, tim.
    """
    kartu = [
        f'<div class="cb-kartu cb-langkah"><div class="cb-ikon">{ikon(nama)}</div>'
        f"<h4>{escape(judul)}</h4><p>{escape(isi)}</p></div>"
        for nama, judul, isi in daftar
    ]
    st.html(f'<div class="cb-grid k3">{"".join(kartu)}</div>')


def kartu_hasil(
    judul: str,
    clickbait: bool,
    keyakinan: float | None = None,
    kata_penting: list[str] | None = None,
    topik: dict | None = None,
    ada_tombol: bool = False,
) -> None:
    """Kartu hasil prediksi.

    keyakinan   : peluang untuk label yang diprediksi (0-1), atau None kalau model
                  tidak menyediakan peluang.
    kata_penting: kata yang paling mendorong keputusan model (boleh kosong).
    topik       : hasil model topik untuk judul yang sama, {"nama", "rasio", "rata_rata"},
                  atau None kalau model topik belum ada (bagian topik tidak ditampilkan).
                  Ini KONTEKS, bukan penilaian ulang: topik tidak mengubah hasil clickbait.
    ada_tombol  : True kalau di bawah kartu ada tombol (kartu dibuat lebih pendek supaya muat).
    """
    warna = "oranye" if clickbait else "hijau"
    label = "Clickbait" if clickbait else "Bukan clickbait"
    nama_ikon, warna_ikon = ("waspada", "#C2650A") if clickbait else ("aman", "#23843F")

    bagian_keyakinan = ""
    if keyakinan is not None:
        persen = f"{keyakinan * 100:.0f}%"
        bagian_keyakinan = (
            f'<p class="cb-baris"><span>Keyakinan model</span><span>{persen}</span></p>'
            f'<div class="cb-bar"><div style="width:{keyakinan * 100:.1f}%"></div></div>'
        )

    bagian_kata = ""
    if kata_penting:
        chips = "".join(chip(k, warna) for k in kata_penting)
        bagian_kata = f'<p class="cb-hasil-sub">Kata yang paling berpengaruh</p><div>{chips}</div>'

    bagian_topik = ""
    if topik:
        rasio = f"{topik['rasio'] * 100:.1f}%".replace(".", ",")
        rata = f"{topik['rata_rata'] * 100:.1f}%".replace(".", ",")
        warna_topik = "oranye" if topik["rasio"] >= topik["rata_rata"] else "hijau"
        bagian_topik = (
            '<div class="cb-hasil-topik"><p class="cb-hasil-sub">Topik berita</p>'
            f'<p class="nama">{escape(topik["nama"])}</p>'
            f'<p class="konteks">{chip(f"{rasio} clickbait", warna_topik)} '
            f"di topik ini (rata-rata <b>{rata}</b>)</p></div>"
        )

    kelas_tombol = " ada-tombol" if ada_tombol else ""
    st.html(
        f'<div class="cb-kartu cb-hasil cb-isi-penuh{kelas_tombol} {warna}">'
        f'<div class="cb-hasil-atas"><div class="cb-hasil-ikon">{ikon(nama_ikon, 26, warna_ikon)}</div>'
        f'<div><p class="cb-hasil-kecil">Hasil pemeriksaan</p><p class="cb-hasil-label">{label}</p></div></div>'
        f'<p class="cb-hasil-judul">{escape(judul)}</p>'
        f"{bagian_keyakinan}{bagian_kata}{bagian_topik}</div>"
    )


def kartu_pesan(nama_ikon: str, judul: str, isi_html: str, besar: bool = False) -> None:
    """Kartu pesan ber-ikon untuk keadaan kosong atau informasi.

    besar=True untuk versi tengah yang mengisi area kosong.
    isi_html boleh berisi tag sederhana seperti <code> atau <b>; jangan masukkan input pengguna.
    """
    kelas = "cb-kartu cb-pesan besar cb-isi-penuh" if besar else "cb-kartu cb-pesan"
    st.html(
        f'<div class="{kelas}"><div class="cb-ikon">{ikon(nama_ikon)}</div>'
        f"<div><h4>{escape(judul)}</h4><p>{isi_html}</p></div></div>"
    )



def kartu_riwayat(daftar: list[dict], ada_tombol: bool = False) -> None:
    """Riwayat pengecekan (terbaru di atas). Kartu setinggi layar; daftarnya scroll sendiri.

    Setiap item: {"Judul": str, "Hasil": "Clickbait"/"Bukan clickbait", "Keyakinan": float|None,
                  "Topik": str|None (opsional)}
    ada_tombol=True kalau di bawah kartu ada tombol (kartu dibuat lebih pendek supaya muat).
    """
    if daftar:
        item = []
        for d in daftar:
            cb = d["Hasil"] == "Clickbait"
            persen = (
                f'<span class="cb-persen">{d["Keyakinan"] * 100:.0f}%</span>'
                if d["Keyakinan"] is not None else ""
            )
            topik = f'<p class="cb-topik">{escape(d["Topik"])}</p>' if d.get("Topik") else ""
            item.append(
                f'<div class="cb-riwayat-item">{chip(d["Hasil"], "oranye" if cb else "hijau")}{persen}'
                f'{topik}<p>{escape(d["Judul"])}</p></div>'
            )
        isi = f'<div class="cb-riwayat-daftar">{"".join(item)}</div>'
    else:
        isi = '<p class="cb-riwayat-kosong">Judul yang sudah diperiksa akan muncul di sini.</p>'
    kelas = "cb-kartu cb-riwayat ada-tombol" if ada_tombol else "cb-kartu cb-riwayat"
    st.html(
        f'<div class="{kelas}"><div class="cb-riwayat-kepala">'
        f'<h3>Riwayat cek</h3>{chip(f"{len(daftar)} judul")}</div>{isi}</div>'
    )

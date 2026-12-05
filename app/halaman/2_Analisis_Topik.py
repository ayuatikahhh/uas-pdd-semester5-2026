"""Halaman Analisis Topik: pengelompokan topik judul berita (K-Means) & tingkat clickbait.

Halaman ini TIDAK punya kotak input sendiri. Judul diketik sekali di Cek Judul; hasilnya
(st.session_state.hasil, termasuk topiknya) dipakai di sini untuk menyorot topik judul terakhir.
Model & data topik dibaca lewat app/topik.py (dipakai bersama dengan Cek Judul), berasal dari
notebook 03_clustering.ipynb (Anggota 3).

Susunan satu layar (tanpa scroll di laptop):
    kiri  (7 kolom): 3 kartu statistik ringkas + proporsi clickbait per topik (topik judul terakhir disorot)
    kanan (5 kolom): judul terakhir yang dicek + kata kunci & contoh judul per topik + tombol peta topik
"""

from html import escape

import altair as alt
import pandas as pd
import streamlit as st

from tampilan import banner, chip, html_statistik, kartu_pesan
from topik import HALAMAN_CEK, INFO_PATH, SUMMARY_PATH, muat_peta, muat_ringkasan, rata_rata_clickbait


def persen(x: float, desimal: int = 1) -> str:
    return f"{x * 100:.{desimal}f}%".replace(".", ",")


def angka(n: int) -> str:
    return f"{int(n):,}".replace(",", ".")


def warna_rasio(rasio: float, rata_rata: float) -> str:
    """Satu aturan warna untuk semua tempat: oranye = di atas rata-rata, hijau = di bawahnya."""
    return "oranye" if rasio >= rata_rata else "hijau"


def html_contoh(judul: str, clickbait: bool) -> str:
    """Contoh judul versi ringkas (label sebaris dengan judul) supaya kolom kanan muat satu layar."""
    label = chip("Clickbait", "oranye") if clickbait else chip("Bukan clickbait", "hijau")
    return (
        '<div style="background:#FAF9FE; border:1px solid #F0EDFA; border-radius:0.75rem; padding:0.5rem 0.75rem;">'
        f'<p style="font-size:0.84rem; font-weight:600; line-height:1.45; color:#1F1A33; margin:0;">'
        f"{label} {escape(judul)}</p></div>"
    )


def daftar_kata(teks: str, jumlah: int) -> list[str]:
    return [k.strip() for k in str(teks).split(",")[:jumlah] if k.strip()]


@st.dialog("Peta topik judul berita", width="large")
def tampilkan_peta(peta: pd.DataFrame) -> None:
    st.caption(
        "Setiap titik adalah satu judul (2.000 judul acak), warnanya menunjukkan topik hasil K-Means. "
        "Posisi dihitung dengan t-SNE agar judul yang mirip berdekatan. Peta ini hanya gambaran: "
        "jarak antar-kelompok tidak bisa dibaca sebagai ukuran yang tepat. Arahkan kursor ke titik untuk melihat judulnya."
    )
    grafik = (
        alt.Chart(peta)
        .mark_circle(size=22, opacity=0.75)
        .encode(
            x=alt.X("x:Q", axis=None),
            y=alt.Y("y:Q", axis=None),
            color=alt.Color("topik:N", legend=alt.Legend(orient="bottom", columns=3, title=None, labelLimit=260)),
            tooltip=[alt.Tooltip("topik:N", title="Topik"), alt.Tooltip("judul:N", title="Judul")],
        )
        .properties(height=460)
    )
    st.altair_chart(grafik, width="stretch")


# ------------------------------------------------------------------ Data
if not INFO_PATH.exists() or not SUMMARY_PATH.exists():
    banner("Analisis Topik", "Pengelompokan topik judul berita menggunakan K-Means.",
           label_atas="Praktikum Penambangan Data · UGM")
    kartu_pesan(
        "proses",
        "Hasil clustering belum tersedia",
        "Jalankan notebook <code>03_clustering.ipynb</code> untuk membuat "
        "<code>models/kmeans.pkl</code>, <code>models/cluster_info.json</code>, dan "
        "<code>models/cluster_summary.csv</code>.",
        besar=True,
    )
    st.stop()

info, df_topik = muat_ringkasan()
rata_rata = rata_rata_clickbait(info, df_topik)

# Hasil terakhir dari halaman Cek Judul (disimpan di session_state, jadi tidak perlu input ulang)
hasil_cek = st.session_state.get("hasil")
if not (isinstance(hasil_cek, dict) and hasil_cek.get("status") == "ok" and hasil_cek.get("topik")):
    hasil_cek = None
topik_disorot = hasil_cek["topik"]["nama"] if hasil_cek else None
df_urut = df_topik.sort_values("persen_clickbait", ascending=False).reset_index(drop=True)
top_tertinggi = df_urut.iloc[0]
top_terendah = df_urut.iloc[-1]

# ------------------------------------------------------------------ Banner
banner(
    "Analisis Topik",
    f"Pengelompokan {angka(info['total_headlines'])} judul berita menjadi {info['n_clusters']} topik "
    "menggunakan K-Means, untuk melihat topik mana yang paling sering memakai judul clickbait.",
    label_atas="Praktikum Penambangan Data · UGM",
)

# ------------------------------------------------------------------ Kolom Kiri (Statistik & Proporsi)
kartu_stat_html = "".join([
    html_statistik(
        "Jumlah topik",
        f"{info['n_clusters']} topik",
        "K-Means + SVD",
        gelap=True,
    ),
    html_statistik(
        "Paling sering clickbait",
        persen(top_tertinggi["persen_clickbait"]),
        top_tertinggi["topik"],
    ),
    html_statistik(
        "Paling jarang clickbait",
        persen(top_terendah["persen_clickbait"]),
        top_terendah["topik"],
    ),
])

# Satu baris per topik: nama | batang | persen | jumlah judul (kata kunci muncul saat kursor di atas nama)
baris_topik_html = []
for idx, row in df_urut.iterrows():
    rasio = float(row["persen_clickbait"])
    warna = warna_rasio(rasio, rata_rata)
    warna_bar = "#F08C2E" if warna == "oranye" else "#37B24D"
    kata = escape(", ".join(daftar_kata(row["kata_kunci"], 6)), quote=True)
    disorot = row["topik"] == topik_disorot
    gaya_sorot = ("background:#F1ECFF; border-radius:0.6rem; box-shadow:inset 3px 0 0 #6D4AE8; "
                  if disorot else "")
    penanda = " &middot; judul kamu" if disorot else ""

    baris_topik_html.append(
        f'<div title="Kata kunci: {kata}" style="display:grid; grid-template-columns:minmax(0,1.5fr) minmax(0,1fr) 4.6rem 4.4rem; '
        f'align-items:center; gap:0.7rem; padding:0.36rem 0.55rem; margin:0 -0.55rem; {gaya_sorot}'
        f'border-top:{"none" if idx == 0 or disorot else "1px solid #F0EDFA"};">'
        f'<span style="font-size:0.86rem; font-weight:700; color:{"#5B3BD6" if disorot else "#1F1A33"}; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">'
        f'{escape(row["topik"])}<span style="font-weight:600; font-size:0.74rem;">{penanda}</span></span>'
        f'<div class="cb-bar" style="margin:0; height:0.42rem;">'
        f'<div style="width:{rasio * 100:.1f}%; background:{warna_bar};"></div></div>'
        f'<span style="font-size:0.84rem; font-weight:700; color:{warna_bar}; text-align:right;">{persen(rasio)}</span>'
        f'<span style="font-size:0.74rem; font-weight:600; color:#6B6880; text-align:right;">{angka(row["jumlah_judul"])} judul</span>'
        f"</div>"
    )

kiri_html = f"""
<div class="cb-kolom isi-penuh">
  <div class="cb-grid k3" style="margin:0;">{kartu_stat_html}</div>
  <div class="cb-kartu cb-panel cb-tumbuh">
    <h3>Proporsi clickbait per topik</h3>
    <p>Oranye = di atas rata-rata seluruh data ({persen(rata_rata)}), hijau = di bawahnya.</p>
    {"".join(baris_topik_html)}
  </div>
</div>
"""

# ------------------------------------------------------------------ Layout 2 Kolom
kiri, kanan = st.columns([7, 5], gap="small")

with kiri:
    st.html(kiri_html)

with kanan:
    # Kartu 1: judul terakhir yang dicek di halaman Cek Judul (input hanya ada di satu tempat)
    with st.container(key="kartu_judul_terakhir"):
        if hasil_cek:
            cb = hasil_cek["clickbait"]
            keyakinan = hasil_cek.get("keyakinan")
            teks_yakin = f" {keyakinan * 100:.0f}%" if keyakinan is not None else ""
            label_hasil = chip(("Clickbait" if cb else "Bukan clickbait") + teks_yakin, "oranye" if cb else "hijau")
            st.html(
                '<p style="font-size:0.8rem; font-weight:600; color:#6B6880; margin:0 0 0.35rem;">Judul terakhir yang kamu cek</p>'
                '<p style="font-size:0.9rem; font-weight:700; line-height:1.4; color:#1F1A33; margin:0 0 0.5rem; '
                'display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden;">'
                f"{escape(hasil_cek['judul'])}</p>"
                '<div style="display:flex; flex-wrap:wrap; align-items:center; gap:0.4rem;">'
                f'{label_hasil}<span style="font-size:0.84rem; color:#6B6880;">topik '
                f'<b style="color:#5B3BD6;">{escape(topik_disorot)}</b></span></div>'
            )
        else:
            st.html(
                '<p style="font-size:0.9rem; font-weight:700; color:#1F1A33; margin:0 0 0.25rem;">Belum ada judul yang dicek</p>'
                '<p style="font-size:0.82rem; line-height:1.45; color:#6B6880; margin:0;">Cek sebuah judul di halaman '
                "Cek Judul. Topiknya akan disorot di daftar sebelah kiri.</p>"
            )
            if st.button("Cek judul berita", icon=":material/manage_search:", width="stretch"):
                st.switch_page(HALAMAN_CEK)

    # Kartu 2: kata kunci & contoh judul yang paling mewakili topik yang dipilih
    with st.container(key="kartu_detail_topik"):
        opsi_topik = df_urut["topik"].tolist()
        # Saat halaman dibuka, dropdown langsung menunjuk topik judul terakhir. Setelah itu
        # pengguna bebas memilih topik lain (pilihannya disimpan Streamlit lewat key).
        indeks_awal = opsi_topik.index(topik_disorot) if topik_disorot in opsi_topik else 0
        pilihan_topik = st.selectbox(
            "Kata kunci & contoh judul per topik",
            options=opsi_topik,
            index=indeks_awal,
            key="pilih_topik",
        )
        detail = df_urut[df_urut["topik"] == pilihan_topik].iloc[0]
        contoh_html = "<div>" + "".join(chip(k, "ungu") for k in daftar_kata(detail["kata_kunci"], 4)) + "</div>"
        for kolom, clickbait in [("contoh_clickbait", True), ("contoh_bukan", False)]:
            if pd.notna(detail[kolom]) and str(detail[kolom]).strip():
                contoh_html += html_contoh(str(detail[kolom]), clickbait)

        st.html(
            f'<div style="display:flex; flex-direction:column; gap:0.45rem;">'
            f"{contoh_html}"
            f"</div>"
        )

        peta = muat_peta()
        if peta is not None and st.button("Lihat peta topik", icon=":material/scatter_plot:", width="stretch"):
            tampilkan_peta(peta)

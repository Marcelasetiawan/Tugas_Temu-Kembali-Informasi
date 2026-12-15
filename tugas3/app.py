"""
Prototipe Tugas 3: Semantic Search dan Hybrid Search artikel budaya Indonesia.

Cara menjalankan (dari folder Tugas 3):
    .venv\\Scripts\\activate
    streamlit run app.py

Model dan embedding dokumen tidak dihitung ulang, tapi dimuat dari folder
model_tersimpan/ yang dibuat oleh notebook Tugas3_Hybrid_Search.ipynb (bagian 9.1).
"""

from pathlib import Path

import streamlit as st

from src.app_utils import MODEL_DIR, get_engines
from src.ui import inject_css, nav_aktif, page_footer, page_header, sidebar_brand, sidebar_footer, sidebar_section

st.set_page_config(page_title="Pustaka Budaya · Tugas 3", page_icon=str(Path(__file__).parent / "static" / "logo_kecil.png"), layout="wide")

# (judul menu, file, ikon, subjudul, petunjuk pemakaian)
MENU = {
    "": [
        ("Dashboard", "app_pages/beranda.py", ":material/home:",
         "Ringkasan koleksi dokumen dan hasil evaluasi",
         None),
    ],
    "Data": [
        ("Dataset", "app_pages/dataset.py", ":material/database:",
         "Struktur dataset Tugas 1, hasil pembersihan, dan daftar dokumen",
         None),
        ("Query dan ground truth", "app_pages/query_uji.py", ":material/fact_check:",
         "Query uji, kriteria relevansi, dan dokumen yang dianggap benar",
         None),
    ],
    "Model": [
        ("Model tersimpan", "app_pages/model.py", ":material/memory:",
         "Isi folder model_tersimpan, chunk, dan peta embedding dokumen",
         "Semua isi halaman ini dibaca dari folder model_tersimpan/ yang dibuat notebook. "
         "Di bagian bawah ada kotak untuk mencoba mengubah teks jadi vektor dengan model yang sama."),
        ("Dokumen mirip", "app_pages/mirip.py", ":material/hub:",
         "Dokumen lain yang vektornya paling dekat dengan dokumen pilihan",
         None),
    ],
    "Pencarian": [
        ("Cari dokumen", "app_pages/cari.py", ":material/search:",
         "Ketik query, sistem menampilkan dokumen teratas beserta skornya",
         "1. Ketik query lalu tekan Enter, atau klik salah satu contoh.\n"
         "2. Pilih metode. Semantic memakai embedding, BM25 memakai kecocokan kata, "
         "Hybrid menggabungkan keduanya.\n"
         "3. Atur jumlah hasil dengan slider Top-k (bawaannya 5).\n\n"
         "Teks di bawah judul adalah bagian dokumen (chunk) yang paling mirip dengan query. "
         "Bagian itu yang membuat dokumen muncul di hasil. Skor hanya untuk mengurutkan, bukan persen."),
        ("Bandingkan metode", "app_pages/bandingkan.py", ":material/compare_arrows:",
         "Query yang sama dijalankan dengan BM25, Semantic, dan Hybrid",
         "Pilih query uji dari daftar atau ketik query sendiri. Kalau memilih query uji, "
         "dokumen yang benar menurut ground truth diberi tanda relevan, dan nilai P@5 tiap "
         "metode ditampilkan di atas kolomnya."),
        ("Cara kerja Hybrid", "app_pages/rrf.py", ":material/merge:",
         "Hitungan Reciprocal Rank Fusion untuk setiap dokumen",
         None),
        ("Tanya jawab (RAG)", "app_pages/tanya.py", ":material/forum:",
         "Jawaban disusun oleh Gemini dari dokumen hasil Hybrid Search",
         "Halaman ini butuh API key Gemini (gratis dari Google AI Studio). Key hanya dipakai "
         "selama halaman dibuka dan tidak disimpan ke file. Jawaban yang sudah pernah dibuat "
         "disimpan di index/rag_cache.json supaya kuota tidak cepat habis."),
    ],
    "Analisis": [
        ("Evaluasi", "app_pages/evaluasi.py", ":material/analytics:",
         "Precision, Recall, MRR, dan MAP pada semua query uji",
         "Angka di halaman ini diambil dari hasil notebook (folder evaluation/).\n"
         "- P@5: dari 5 hasil teratas, berapa bagian yang benar.\n"
         "- R@10: dari semua dokumen yang benar, berapa bagian yang masuk 10 besar.\n"
         "- MRR: seberapa cepat dokumen benar pertama muncul.\n"
         "- MAP: rata-rata presisi di setiap posisi dokumen benar.\n\n"
         "Semua nilai 0 sampai 1, makin tinggi makin baik."),
        ("Analisis per query", "app_pages/analisis.py", ":material/query_stats:",
         "Query yang hasilnya paling berbeda antara metode modern dan klasik",
         None),
    ],
    "Info": [
        ("Tentang sistem", "app_pages/tentang.py", ":material/info:",
         "Model, parameter, versi library, dan batasan sistem",
         None),
    ],
}

pages, subtitles, helps = {}, {}, {}
for section, items in MENU.items():
    for title, path, icon, sub, help_text in items:
        pages[path] = st.Page(path, title=title, icon=icon, default=(path == "app_pages/beranda.py"))
        subtitles[path], helps[path] = sub, help_text

# navigasi bawaan disembunyikan, menu disusun sendiri di sidebar
page = st.navigation(list(pages.values()), position="hidden")

inject_css()
if not (MODEL_DIR / "config.json").exists():
    st.error("Folder model_tersimpan belum ada. Jalankan dulu notebook Tugas3_Hybrid_Search.ipynb "
             "sampai bagian 9.1 (menyimpan model), lalu buka lagi aplikasi ini.",
             title="Model belum disimpan", icon=":material/error:")
    st.stop()
engines = get_engines()

with st.sidebar:
    sidebar_brand()
    for section, items in MENU.items():
        if section:
            sidebar_section(section)
        for title, path, icon, *_ in items:
            # dibungkus container ber-key supaya menu yang sedang dibuka bisa diberi warna
            with st.container(key=f"nav_{Path(path).stem}"):
                st.page_link(pages[path], label=title, icon=icon)
    sidebar_footer(engines)

current = next(p for p, pg in pages.items() if pg.title == page.title)
nav_aktif(Path(current).stem)
page_header(page.title, subtitles[current])
if helps[current]:
    with st.expander("Cara memakai halaman ini", icon=":material/help:"):
        st.markdown(helps[current])
page.run()
page_footer()

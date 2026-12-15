# Semua angka di halaman ini dibaca dari model_tersimpan/config.json, embeddings.npy,
# dataset, dan file di folder evaluation/. Tidak ada angka yang diketik langsung.
import altair as alt
import streamlit as st

from src.app_utils import CONTOH_QUERY, get_engines, get_eval_files, get_queries
from src.ui import (HIJAU, MAHONI, TEKS, card_title, fmt_angka, hero, kpi_cards, steps_row,
                    transparent)

engines = get_engines()
cfg = engines.config
sem = engines.semantic
ringkasan, per_jenis, _ = get_eval_files()
queries = get_queries()
df = engines.df
r = ringkasan.set_index("metode")

terbaik = r["MAP"].idxmax()
nama_model = cfg["model_name"].split("/")[-1]
kategori = df["kategori"].value_counts()

hero("SEMANTIC · HYBRID SEARCH · BUDAYA INDONESIA",
     "Menelusuri <em>kekayaan budaya</em> Indonesia lewat <em>makna</em>, bukan sekadar kata",
     f"Lanjutan Tugas 2. Selain BM25, pencarian sekarang memakai embedding dari model {nama_model} "
     "yang sudah disimpan, lalu peringkat keduanya digabung dengan Reciprocal Rank Fusion.",
     [(len(df), "artikel tradisi dan kesenian"),
      (len(queries), "query uji dengan ground truth"),
      (f"{r.loc[terbaik, 'MAP']:.3f}", f"MAP tertinggi ({terbaik})")])

st.space("small")
kpi_cards([
    {"label": "Jumlah dokumen", "value": len(df), "icon": "file", "color": MAHONI, "pct": 100,
     "sub": " · ".join(f"{k} {v}" for k, v in kategori.items())},
    {"label": "Chunk di model tersimpan", "value": fmt_angka(cfg["jumlah_chunk"]), "icon": "layers",
     "color": MAHONI, "pct": 100,
     "sub": f"{cfg['chunk_words']} kata per chunk, overlap {cfg['overlap']}"},
    {"label": "Dimensi vektor", "value": cfg["dimensi"], "icon": "hash", "color": MAHONI, "pct": 100,
     "sub": f"matriks embedding {sem.embeddings.shape[0]} x {sem.embeddings.shape[1]}"},
    {"label": "Query uji", "value": len(queries), "icon": "target", "color": MAHONI, "pct": 100,
     "sub": " · ".join(f"{k} {v}" for k, v in queries["jenis"].value_counts().items())},
])

st.space("small")
with st.container(key="card_status_model"):
    card_title("Model yang sedang dipakai", "Dibaca dari model_tersimpan/config.json")
    for kol, (label, isi) in zip(st.columns(4), [
            ("Model embedding", cfg["model_name"]),
            ("Disimpan notebook", cfg.get("disimpan", "-")),
            ("Awalan query", f'"{cfg["query_prefix"]}"'),
            ("Awalan dokumen", f'"{cfg["passage_prefix"]}"')]):
        with kol:
            st.caption(label)
            st.markdown(f"**{isi}**")

st.space("small")
with st.container(key="card_alur"):
    card_title("Alur pencarian")
    steps_row([
        ("Query", "Pengguna mengetik query bebas, misalnya pertunjukan dengan topeng harimau."),
        ("Embedding query", f"Query diberi awalan \"{cfg['query_prefix'].strip()}\" lalu diubah jadi "
                            f"vektor {cfg['dimensi']} dimensi oleh {nama_model}."),
        ("Cosine similarity", f"Vektor query dibandingkan dengan {fmt_angka(cfg['jumlah_chunk'])} vektor "
                              "chunk di embeddings.npy."),
        ("BM25", f"Query juga dicari dengan BM25 (k1 = {engines.classical.bm25.k1}, "
                 f"b = {engines.classical.bm25.b}) dari Tugas 2."),
        ("RRF", f"Peringkat BM25 dan Semantic digabung dengan Reciprocal Rank Fusion, "
                f"k = {engines.hybrid.k}."),
    ])

kiri, kanan = st.columns([3, 2])
with kiri:
    with st.container(key="card_map", height="stretch"):
        card_title("MAP tiap metode", f"Rata-rata dari {len(queries)} query uji, batang hijau = nilai tertinggi")
        chart = alt.Chart(ringkasan).mark_bar(cornerRadiusEnd=3).encode(
            y=alt.Y("metode:N", sort=None, title=None, axis=alt.Axis(labelLimit=220)),
            x=alt.X("MAP:Q", scale=alt.Scale(domain=[0, 1])),
            color=alt.condition(alt.datum.metode == terbaik, alt.value(HIJAU), alt.value(MAHONI)),
            tooltip=["metode", alt.Tooltip("MAP:Q", format=".3f")])
        text = chart.mark_text(align="left", dx=4, color=TEKS).encode(text=alt.Text("MAP:Q", format=".3f"))
        st.altair_chart(transparent((chart + text).properties(height=260, padding={"left": 20, "right": 10, "top": 5, "bottom": 5})), width="stretch")
with kanan:
    with st.container(key="card_jenis", height="stretch"):
        card_title("Metode terbaik per jenis query", "Dari map_per_jenis_query.csv")
        for _, row in per_jenis.iterrows():
            nilai = row.drop("jenis").astype(float)
            st.markdown(f"**{row['jenis']}**: {nilai.idxmax()} ({nilai.max():.3f})")
        st.caption("Contoh query yang bisa dicoba")
        for q in CONTOH_QUERY[:3]:
            st.markdown(f"- {q}")
        st.page_link("app_pages/cari.py", label="Buka halaman Cari dokumen", icon=":material/arrow_forward:")

with st.container(key="card_peta_menu"):
    card_title("Isi aplikasi", "Urutan menu mengikuti tahapan di perintah Tugas 3")
    menu = [
        ("app_pages/dataset.py", ":material/database:", "Dataset", "Struktur data, pembersihan, dan daftar dokumen"),
        ("app_pages/query_uji.py", ":material/fact_check:", "Query dan ground truth", "Query uji, kriteria, dan dokumen relevan"),
        ("app_pages/model.py", ":material/memory:", "Model tersimpan", "Isi folder model, chunk, dan peta embedding"),
        ("app_pages/mirip.py", ":material/hub:", "Dokumen mirip", "Dokumen yang vektornya paling dekat"),
        ("app_pages/cari.py", ":material/search:", "Cari dokumen", "Prototipe pencarian Top-k"),
        ("app_pages/bandingkan.py", ":material/compare_arrows:", "Bandingkan metode", "BM25, Semantic, Hybrid berdampingan"),
        ("app_pages/rrf.py", ":material/merge:", "Cara kerja Hybrid", "Hitungan RRF langkah demi langkah"),
        ("app_pages/tanya.py", ":material/forum:", "Tanya jawab (RAG)", "Jawaban Gemini dari dokumen hasil pencarian"),
        ("app_pages/evaluasi.py", ":material/analytics:", "Evaluasi", "P@K, R@K, MRR, MAP semua metode"),
        ("app_pages/analisis.py", ":material/query_stats:", "Analisis per query", "Query yang hasilnya paling berbeda"),
    ]
    kolom = st.columns(2)
    for i, (path, icon, judul, ket) in enumerate(menu):
        with kolom[i % 2]:
            st.page_link(path, label=f"{judul}: {ket}", icon=icon)

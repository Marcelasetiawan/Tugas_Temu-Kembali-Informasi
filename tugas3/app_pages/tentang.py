import platform
from importlib.metadata import PackageNotFoundError, version

import pandas as pd
import streamlit as st

from src import rag
from src.app_utils import get_engines
from src.ui import card_title

engines = get_engines()
sem = engines.semantic
bm25 = engines.classical.bm25


def versi(nama):
    try:
        return version(nama)
    except PackageNotFoundError:
        return "tidak terpasang"


kiri, kanan = st.columns(2)
with kiri:
    with st.container(key="card_sky_model", height="stretch"):
        card_title("Model embedding")
        st.table(pd.DataFrame([
            ("Model", sem.model_name),
            ("Sumber", f"Hugging Face, huggingface.co/{sem.model_name}"),
            ("Dimensi vektor", str(sem.embeddings.shape[1])),
            ("Panjang maksimal", f"{sem.model.max_seq_length} token"),
            ("Awalan query / dokumen", f'"{sem.query_prefix}" / "{sem.passage_prefix}"'),
            ("Chunk", f"{sem.chunk_words} kata, overlap {sem.overlap} kata, judul ditempel di depan"
             if sem.use_chunks else "tanpa chunk, satu dokumen satu vektor"),
            ("Jumlah chunk", str(len(sem.chunk_texts))),
            ("Skor dokumen", "cosine similarity chunk terbaik"),
            ("Embedding dan chunk", "model_tersimpan/ (embeddings.npy, chunks.csv, config.json)"),
            ("Bobot model dimuat dari", sem.sumber_model),
            ("Disimpan oleh notebook", sem.config.get("disimpan", "-")),
        ], columns=["Bagian", "Isi"]).set_index("Bagian"))

with kanan:
    with st.container(key="card_peach_param", height="stretch"):
        card_title("Parameter metode lain")
        st.table(pd.DataFrame([
            ("BM25", f"k1 = {bm25.k1} dan b = {bm25.b} (sama dengan Tugas 2)"),
            ("TF-IDF", "idf = log10(N/df), cosine similarity"),
            ("Preprocessing BM25", "case folding, hapus stopword, stemming Sastrawi"),
            ("Hybrid", f"Reciprocal Rank Fusion, k = {engines.hybrid.k}"),
            ("Kedalaman RRF", f"{engines.hybrid.depth} dokumen teratas dari tiap metode"),
            ("RAG", f"{rag.TOP_K_KONTEKS} dokumen konteks, maks {rag.MAKS_KATA_PER_DOKUMEN} kata per dokumen, "
                    f"{rag.GEMINI_MODEL}"),
        ], columns=["Bagian", "Isi"]).set_index("Bagian"))

with st.container(key="card_mint_versi"):
    card_title("Versi library")
    libs = ["sentence-transformers", "transformers", "torch", "numpy", "pandas", "Sastrawi",
            "streamlit", "google-genai"]
    st.table(pd.DataFrame({"library": ["python"] + libs,
                           "versi": [platform.python_version()] + [versi(n) for n in libs]}).set_index("library"))

with st.container(key="card_rose_batasan"):
    card_title("Batasan")
    st.markdown(
        "- Sistem ini tidak memahami makna seperti manusia. Semantic Search hanya mencari vektor yang "
        "posisinya dekat dengan vektor query.\n"
        "- Embedding dokumen dihitung sekali oleh notebook dan disimpan di folder model_tersimpan/. "
        "Kalau dataset berubah, notebook bagian 9.1 perlu dijalankan lagi supaya model dan embedding ikut diperbarui.\n"
        "- Ground truth untuk query parafrase (Q19 sampai Q26) diambil dari query Tugas 2 yang topiknya "
        "sama, jadi bisa saja ada dokumen relevan yang belum tercatat.\n"
        "- Jawaban RAG bergantung pada 4 dokumen yang ditemukan. Kalau dokumennya kurang tepat, "
        "jawabannya juga bisa kurang tepat."
    )

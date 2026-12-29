"""Fungsi bersama untuk aplikasi Streamlit (dipakai app.py dan app_pages/)."""

import re
from types import SimpleNamespace

import numpy as np
import pandas as pd
import streamlit as st

from src.classical import ClassicalRetrieval
from src.hybrid import HybridSearch
from src.metrics import load_queries
from src.preprocessing import load_dataset
from src.semantic import ROOT, SemanticSearch

DATA_PATH = ROOT / "data" / "dataset_crawling_ir.csv"
EVAL_DIR = ROOT / "evaluation"
MODEL_DIR = ROOT / "model_tersimpan"   # dibuat oleh notebook bagian 9.1

METODE = {
    "Semantic": "semantic",
    "Hybrid (RRF)": "hybrid",
    "BM25": "bm25",
}

CONTOH_QUERY = [
    "pertunjukan dengan topeng kepala harimau berhias bulu merak",
    "upacara pernikahan adat",
    "boneka raksasa khas Betawi",
    "ritual pemakaman suku toraja",
    "alat musik bambu dari sunda",
]


@st.cache_resource(show_spinner="Memuat dataset, index BM25, dan model yang sudah disimpan ...")
def get_engines():
    """Semua mesin pencari dibuat sekali saja lalu dipakai bersama oleh semua halaman.
    Model dan embedding dokumen dimuat dari folder model_tersimpan/ yang dibuat
    oleh notebook, jadi di sini model hanya dipakai untuk mengubah query jadi vektor."""
    df, report = load_dataset(DATA_PATH)
    classical = ClassicalRetrieval(df)
    semantic = SemanticSearch.load(MODEL_DIR)
    hybrid = HybridSearch(classical, semantic, k=60, depth=100)
    return SimpleNamespace(df=df, docs=df.set_index("doc_id"), classical=classical,
                           semantic=semantic, hybrid=hybrid, report=report,
                           config=semantic.config)


@st.cache_data
def get_doc_vectors():
    """Vektor per dokumen = rata-rata vektor chunk-nya (dari embeddings.npy), lalu
    dinormalisasi lagi. Dipakai untuk peta embedding dan pencarian dokumen mirip."""
    sem = get_engines().semantic
    ids = pd.unique(sem.chunk_doc_ids)
    vecs = np.vstack([sem.embeddings[sem.chunk_doc_ids == d].mean(axis=0) for d in ids])
    vecs /= np.linalg.norm(vecs, axis=1, keepdims=True)
    return [str(d) for d in ids], vecs


@st.cache_data
def get_peta_embedding():
    """Vektor dokumen diproyeksikan ke 2 dimensi dengan PCA (SVD numpy)."""
    ids, vecs = get_doc_vectors()
    pusat = vecs - vecs.mean(axis=0)
    _, s, vt = np.linalg.svd(pusat, full_matrices=False)
    xy = pusat @ vt[:2].T
    varians = (s ** 2) / (s ** 2).sum()
    docs = get_engines().docs
    peta = pd.DataFrame({"doc_id": ids, "x": xy[:, 0], "y": xy[:, 1]})
    peta["judul"] = [docs.loc[d, "title"] for d in ids]
    peta["kategori"] = [docs.loc[d, "kategori"] for d in ids]
    return peta, varians[:2]


def isi_folder_model():
    """Daftar file di model_tersimpan/ beserta ukurannya."""
    rows = []
    for f in sorted(MODEL_DIR.rglob("*")):
        if f.is_file():
            rows.append({"file": f.relative_to(MODEL_DIR).as_posix(), "ukuran_mb": f.stat().st_size / 1e6})
    return pd.DataFrame(rows)


@st.cache_data
def get_queries():
    return load_queries(EVAL_DIR / "queries.csv")


@st.cache_data
def get_eval_files():
    ringkasan = pd.read_csv(EVAL_DIR / "ringkasan_evaluasi.csv")
    per_jenis = pd.read_csv(EVAL_DIR / "map_per_jenis_query.csv")
    per_query = pd.read_csv(EVAL_DIR / "hasil_evaluasi_per_query.csv")
    return ringkasan, per_jenis, per_query


def cari(engines, query, metode="hybrid", top_k=5):
    """Satu fungsi untuk ketiga metode. Hasilnya list dict yang siap ditampilkan.

    passage = potongan dokumen (chunk) yang paling mirip dengan query menurut
    model embedding. Untuk BM25 juga ditampilkan supaya bisa dibandingkan."""
    sem_all = engines.semantic.search_detail(query, top_k=None)
    passages = {r["doc_id"]: r["passage"] for r in sem_all}

    if metode == "semantic":
        rows = [dict(r) for r in sem_all[:top_k]]
    elif metode == "hybrid":
        rows = engines.hybrid.search_detail(query, top_k)
    else:
        rows = [{"doc_id": d, "score": s} for d, s in engines.classical.search(query, "bm25", top_k=top_k)]

    hasil = []
    for i, r in enumerate(rows, start=1):
        d = engines.docs.loc[r["doc_id"]]
        hasil.append({
            "rank": i,
            "doc_id": r["doc_id"],
            "score": float(r["score"]),
            "title": d["title"],
            "url": d["url"],
            "kategori": d.get("kategori", ""),
            "passage": r.get("passage") or passages.get(r["doc_id"], ""),
            "rank_bm25": r.get("rank_bm25"),
            "rank_semantic": r.get("rank_semantic"),
        })
    return hasil


def search_box(prefix, label, examples, **input_kwargs):
    """Kotak pencarian, tombol Kosongkan, dan contoh query yang bisa diklik."""
    key = f"{prefix}_query"
    # isi awal bisa dari URL, misalnya /cari?q=tari+topeng
    st.session_state.setdefault(key, st.query_params.get("q", ""))

    def set_query(text):
        st.session_state[key] = text

    with st.container(horizontal=True, vertical_alignment="bottom"):
        query = st.text_input(label, key=key, **input_kwargs)
        st.button("Kosongkan", icon=":material/close:", key=f"{prefix}_clear", on_click=set_query,
                  args=("",), disabled=not st.session_state[key], width="content")
    st.caption("Contoh query")
    with st.container(horizontal=True, gap="small", key=f"{prefix}_examples"):
        for i, ex in enumerate(examples):
            st.button(ex, key=f"{prefix}_ex_{i}", on_click=set_query, args=(ex,), width="content")
    return query.strip()


def potong(text, maks_kata=70):
    words = str(text).split()
    return " ".join(words[:maks_kata]) + (" ..." if len(words) > maks_kata else "")


def tebalkan(text, query):
    """Kata query yang muncul di teks ditebalkan. Hanya kata minimal 3 huruf."""
    text = text.replace("$", "\\$").replace("*", "")
    for w in sorted({w for w in re.findall(r"\w+", query.lower()) if len(w) >= 3}, key=len, reverse=True):
        text = re.sub(rf"\b({re.escape(w)})\b", r"**\1**", text, flags=re.IGNORECASE)
    return text


def label_skor(metode):
    return {"semantic": "Cosine similarity", "hybrid": "Skor RRF", "bm25": "Skor BM25"}[metode]


def tampilkan_hasil(hasil, query, metode, relevan=None, maks_kata=70, key_prefix="hasil"):
    """Hasil pencarian ditampilkan sebagai kartu."""
    if not hasil:
        st.warning("Tidak ada dokumen yang cocok dengan query ini.", icon=":material/search_off:")
        return
    for r in hasil:
        kartu_hasil(r, query, metode, relevan, maks_kata, key_prefix)


def kartu_hasil(r, query, metode, relevan=None, maks_kata=70, key_prefix="hasil", height="content"):
    """Satu kartu hasil. height="stretch" dipakai supaya kartu sebaris sama tinggi."""
    with st.container(key=f"card_hasil_{key_prefix}_{r['rank']}", height=height):
        with st.container(horizontal=True, vertical_alignment="center"):
            st.badge(f"#{r['rank']}", color="primary")
            st.markdown(f"**[{r['title']}]({r['url']})**")
            if relevan is not None and r["doc_id"] in relevan:
                st.badge("relevan", icon=":material/check:", color="green")
        info = f"{label_skor(metode)} {r['score']:.4f} · {r['doc_id']} · kategori {r['kategori']}"
        if metode == "hybrid":
            rb = f"#{r['rank_bm25']}" if r["rank_bm25"] else "tidak masuk 100 besar"
            rs = f"#{r['rank_semantic']}" if r["rank_semantic"] else "tidak masuk 100 besar"
            info += f" · peringkat di BM25 {rb}, di Semantic {rs}"
        st.caption(info)
        st.markdown(tebalkan(potong(r["passage"], maks_kata), query))

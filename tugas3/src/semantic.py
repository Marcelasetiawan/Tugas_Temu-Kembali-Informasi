"""
Semantic Search pakai embedding dari Sentence Transformers.

Dokumen dipecah dulu per 100 kata (chunk) karena model punya batas panjang
teks (512 token untuk E5, 128 token untuk MiniLM), sedangkan rata-rata
dokumen sekitar 550 kata. Judul dokumen ditempel di depan tiap chunk.

Skor dokumen diambil dari chunk yang paling mirip dengan query. Chunk itu
juga dipakai untuk menunjukkan kenapa dokumen tersebut muncul di hasil.

Embedding disimpan di folder index/ supaya tidak dihitung ulang setiap kali.
"""

import hashlib
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]

# model utama, khusus untuk retrieval dan mendukung bahasa Indonesia.
# query harus diawali "query: " dan dokumen diawali "passage: "
DEFAULT_MODEL = "intfloat/multilingual-e5-small"

# model dari notebook contoh praktikum, dipakai sebagai pembanding
MINILM_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def default_prefixes(model_name):
    # model E5 butuh awalan, model lain tidak
    if "e5" in model_name.lower():
        return "query: ", "passage: "
    return "", ""


def split_into_chunks(text, chunk_words=100, overlap=20):
    """Memecah teks per chunk_words kata, dengan overlap kata antar potongan."""
    words = str(text).split()
    if len(words) <= chunk_words:
        return [" ".join(words)]
    step = chunk_words - overlap
    chunks = []
    for start in range(0, len(words), step):
        chunks.append(" ".join(words[start:start + chunk_words]))
        if start + chunk_words >= len(words):
            break
    return chunks


class SemanticSearch:
    def __init__(self, df, model_name=DEFAULT_MODEL, use_chunks=True, chunk_words=100,
                 overlap=20, batch_size=64, cache_dir=ROOT / "index", model=None, verbose=True,
                 query_prefix=None, passage_prefix=None):
        from sentence_transformers import SentenceTransformer

        # kalau awalan tidak diisi, ditentukan dari nama model
        auto_q, auto_p = default_prefixes(model_name)
        query_prefix = auto_q if query_prefix is None else query_prefix
        passage_prefix = auto_p if passage_prefix is None else passage_prefix
        self.model_name = model_name
        self.model = model or SentenceTransformer(model_name)
        self.query_prefix = query_prefix
        self.passage_prefix = passage_prefix
        self.use_chunks = use_chunks
        self.chunk_words = chunk_words
        self.overlap = overlap
        self.batch_size = batch_size
        self.titles = dict(zip(df["doc_id"], df["title"]))

        # pecah dokumen jadi chunk, judul ditempel di depan
        chunk_doc_ids, chunk_texts = [], []
        for doc_id, title, content in zip(df["doc_id"], df["title"], df["content"]):
            pieces = split_into_chunks(content, chunk_words, overlap) if use_chunks else [content]
            for piece in pieces:
                chunk_doc_ids.append(doc_id)
                chunk_texts.append(f"{title}. {piece}")
        self.chunk_doc_ids = np.array(chunk_doc_ids)
        self.chunk_texts = chunk_texts

        # embedding dokumen, ambil dari file cache kalau sudah ada
        key = hashlib.md5((passage_prefix + "\n".join(chunk_texts)).encode("utf-8")).hexdigest()[:10]
        slug = re.sub(r"[^A-Za-z0-9]+", "-", model_name.split("/")[-1])
        mode = f"chunk{chunk_words}-{overlap}" if use_chunks else "nochunk"
        cache_path = Path(cache_dir) / f"emb_{slug}_{mode}_{key}.npy"
        if cache_path.exists():
            self.embeddings = np.load(cache_path)
            if verbose:
                print(f"Embedding dimuat dari cache: {cache_path.name}")
        else:
            if verbose:
                print(f"Menghitung embedding {len(chunk_texts)} teks ...")
            self.embeddings = self.encode([passage_prefix + t for t in chunk_texts],
                                          show_progress_bar=verbose)
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            np.save(cache_path, self.embeddings)
        self.cache_path = cache_path

    def save(self, folder):
        """Simpan model, embedding, dan daftar chunk ke satu folder.
        Folder ini yang nanti dimuat oleh aplikasi Streamlit."""
        import json
        import datetime
        import pandas as pd

        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        self.model.save(str(folder / "model"))
        np.save(folder / "embeddings.npy", self.embeddings)
        pd.DataFrame({
            "doc_id": self.chunk_doc_ids,
            "title": [self.titles[d] for d in self.chunk_doc_ids],
            "text": self.chunk_texts,
        }).to_csv(folder / "chunks.csv", index=False)
        config = {
            "model_name": self.model_name,
            "query_prefix": self.query_prefix,
            "passage_prefix": self.passage_prefix,
            "use_chunks": self.use_chunks,
            "chunk_words": self.chunk_words,
            "overlap": self.overlap,
            "jumlah_chunk": len(self.chunk_texts),
            "dimensi": int(self.embeddings.shape[1]),
            "disimpan": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        (folder / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, folder, batch_size=64):
        """Muat hasil save(). Embedding tidak dihitung ulang, model diambil dari
        folder lokal jadi tidak perlu download lagi dari Hugging Face."""
        import json
        import pandas as pd
        from sentence_transformers import SentenceTransformer

        folder = Path(folder)
        config = json.loads((folder / "config.json").read_text(encoding="utf-8"))
        chunks = pd.read_csv(folder / "chunks.csv", keep_default_na=False)

        obj = cls.__new__(cls)
        obj.model_name = config["model_name"]
        # folder model (449 MB) tidak ikut di GitHub. Kalau tidak ada, bobot yang sama
        # diunduh dari Hugging Face memakai nama di config.json (model tidak dilatih ulang)
        if (folder / "model" / "modules.json").exists():
            obj.model = SentenceTransformer(str(folder / "model"))
            obj.sumber_model = "model_tersimpan/model (lokal)"
        else:
            obj.model = SentenceTransformer(config["model_name"])
            obj.sumber_model = f"Hugging Face ({config['model_name']})"
        obj.query_prefix = config["query_prefix"]
        obj.passage_prefix = config["passage_prefix"]
        obj.use_chunks = config["use_chunks"]
        obj.chunk_words = config["chunk_words"]
        obj.overlap = config["overlap"]
        obj.batch_size = batch_size
        obj.chunk_doc_ids = chunks["doc_id"].to_numpy()
        obj.chunk_texts = chunks["text"].tolist()
        obj.titles = dict(zip(chunks["doc_id"], chunks["title"]))
        obj.embeddings = np.load(folder / "embeddings.npy")
        obj.cache_path = folder / "embeddings.npy"
        obj.config = config
        return obj

    def encode(self, texts, show_progress_bar=False):
        # vektor dinormalisasi supaya cosine similarity cukup dihitung dengan dot product
        return self.model.encode(texts, batch_size=self.batch_size, convert_to_numpy=True,
                                 normalize_embeddings=True, show_progress_bar=show_progress_bar)

    def search_detail(self, query, top_k=10):
        """Hasil berupa list dict berisi doc_id, score (cosine chunk terbaik),
        dan passage (isi chunk terbaik)."""
        q = self.encode([self.query_prefix + query])[0]
        sims = self.embeddings @ q
        results, seen = [], set()
        for idx in np.argsort(-sims):
            doc_id = self.chunk_doc_ids[idx]
            if doc_id in seen:      # satu dokumen cukup diwakili chunk terbaiknya
                continue
            seen.add(doc_id)
            passage = self.chunk_texts[idx][len(self.titles[doc_id]) + 2:]
            results.append({"doc_id": str(doc_id), "score": float(sims[idx]), "passage": passage})
            if top_k is not None and len(results) >= top_k:
                break
        return results

    def search(self, query, top_k=10):
        """Format hasil sama dengan metode klasik: [(doc_id, skor), ...]"""
        return [(r["doc_id"], r["score"]) for r in self.search_detail(query, top_k)]

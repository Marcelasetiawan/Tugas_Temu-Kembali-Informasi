"""
Metode klasik dari Tugas 2 (TF-IDF dan BM25).

File preprocessing.py, indexing.py, tfidf_retrieval.py, dan bm25.py disalin
langsung dari Tugas 2 tanpa diubah, jadi hasilnya sama dengan Tugas 2.
"""

from pathlib import Path

from src.bm25 import BM25
from src.indexing import InvertedIndex
from src.preprocessing import Preprocessor, detect_proper_nouns, preprocess_corpus
from src.tfidf_retrieval import TFIDFRetrieval

ROOT = Path(__file__).resolve().parents[1]
STEM_CACHE_PATH = ROOT / "index" / "stem_cache.json"


class ClassicalRetrieval:
    def __init__(self, df, k1=1.2, b=0.75):
        proper_nouns = detect_proper_nouns(df["content"])
        self.pre = Preprocessor(proper_nouns=proper_nouns, stem_cache_path=STEM_CACHE_PATH)
        self.df = preprocess_corpus(df, self.pre)
        docs = dict(zip(self.df["doc_id"], self.df["tokens"]))
        self.index = InvertedIndex().build(docs)
        self.tfidf = TFIDFRetrieval(self.index)
        self.bm25 = BM25(self.index, k1=k1, b=b)

    def search(self, query, method="bm25", top_k=10):
        """method bisa 'bm25' atau 'tfidf'. Hasil: [(doc_id, skor), ...]"""
        terms = self.pre.preprocess(query)
        engine = self.bm25 if method == "bm25" else self.tfidf
        return engine.search(terms, top_k=top_k)

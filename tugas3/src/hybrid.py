"""
Hybrid Search: menggabungkan hasil BM25 dan Semantic Search dengan
Reciprocal Rank Fusion (RRF).

    RRF(d) = jumlah dari 1 / (k + rank_i(d)) untuk setiap metode i

Yang digabung adalah peringkat, bukan skor, karena skala skor BM25 dan
cosine similarity berbeda. Nilai k = 60 mengikuti paper Cormack dkk. (2009).
"""


def reciprocal_rank_fusion(rankings, k=60, depth=100):
    """rankings berisi beberapa daftar doc_id yang sudah urut (satu per metode).
    Hanya `depth` peringkat teratas dari tiap metode yang ikut dihitung."""
    scores = {}
    for ranking in rankings:
        for rank, doc_id in enumerate(ranking[:depth], start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda x: x[1], reverse=True)


class HybridSearch:
    def __init__(self, classical, semantic, k=60, depth=100):
        self.classical = classical
        self.semantic = semantic
        self.k = k
        self.depth = depth

    def search_detail(self, query, top_k=10):
        """Hasil hybrid, ditambah peringkat dokumen di BM25 dan di Semantic."""
        bm25 = [d for d, _ in self.classical.search(query, "bm25", top_k=self.depth)]
        sem_detail = self.semantic.search_detail(query, top_k=self.depth)
        sem = [r["doc_id"] for r in sem_detail]
        passages = {r["doc_id"]: r["passage"] for r in sem_detail}
        fused = reciprocal_rank_fusion([bm25, sem], k=self.k, depth=self.depth)
        results = []
        for doc_id, score in fused[:top_k] if top_k else fused:
            results.append({
                "doc_id": doc_id, "score": score,
                "rank_bm25": bm25.index(doc_id) + 1 if doc_id in bm25 else None,
                "rank_semantic": sem.index(doc_id) + 1 if doc_id in sem else None,
                "passage": passages.get(doc_id, ""),
            })
        return results

    def search(self, query, top_k=10):
        return [(r["doc_id"], r["score"]) for r in self.search_detail(query, top_k)]

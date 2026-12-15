"""
Metrik evaluasi: Precision@K, Recall@K, MRR, dan MAP.

    Precision@K = jumlah relevan di Top-K / K
    Recall@K    = jumlah relevan di Top-K / jumlah semua dokumen relevan
    RR          = 1 / posisi dokumen relevan pertama (0 kalau tidak ada)
    AP          = rata-rata precision di setiap posisi dokumen relevan
    MRR dan MAP = rata-rata RR dan AP dari semua query

Daftar dokumen relevan tiap query ada di evaluation/queries.csv.
"""

import pandas as pd


def load_queries(path):
    q = pd.read_csv(path)
    q["relevant"] = q["relevant_docs"].str.split(";").map(lambda xs: [x.strip() for x in xs])
    return q


def precision_at_k(ranked, relevant, k):
    return sum(1 for d in ranked[:k] if d in relevant) / k


def recall_at_k(ranked, relevant, k):
    return sum(1 for d in ranked[:k] if d in relevant) / len(relevant)


def reciprocal_rank(ranked, relevant):
    for rank, d in enumerate(ranked, start=1):
        if d in relevant:
            return 1.0 / rank
    return 0.0


def average_precision(ranked, relevant):
    hits, total = 0, 0.0
    for rank, d in enumerate(ranked, start=1):
        if d in relevant:
            hits += 1
            total += hits / rank
    return total / len(relevant)


def evaluate_runs(runs, queries, ks=(5, 10)):
    """runs bentuknya {nama_metode: {qid: [doc_id urut]}}.
    Hasilnya tabel metrik untuk setiap query dan setiap metode."""
    rows = []
    for _, q in queries.iterrows():
        relevant = set(q["relevant"])
        for method, ranked_by_qid in runs.items():
            ranked = ranked_by_qid[q["qid"]]
            row = {"qid": q["qid"], "query": q["query"], "jenis": q["jenis"],
                   "metode": method, "jumlah_relevan": len(relevant)}
            for k in ks:
                row[f"P@{k}"] = precision_at_k(ranked, relevant, k)
                row[f"R@{k}"] = recall_at_k(ranked, relevant, k)
            row["RR"] = reciprocal_rank(ranked, relevant)
            row["AP"] = average_precision(ranked, relevant)
            rows.append(row)
    return pd.DataFrame(rows)


def summarize(eval_df, by=("metode",), order=None):
    """Rata-rata metrik per metode. Rata-rata RR jadi MRR, rata-rata AP jadi MAP."""
    metric_cols = [c for c in eval_df.columns if c[:2] in ("P@", "R@")] + ["RR", "AP"]
    out = eval_df.groupby(list(by))[metric_cols].mean().rename(columns={"RR": "MRR", "AP": "MAP"})
    if order is not None and list(by) == ["metode"]:
        out = out.reindex(order)
    return out.round(3)

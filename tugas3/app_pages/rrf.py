import pandas as pd
import streamlit as st

from src.app_utils import CONTOH_QUERY, get_engines, search_box
from src.ui import card_title, steps_row

engines = get_engines()
hy = engines.hybrid
k = hy.k

with st.container(key="card_rrf_rumus"):
    card_title("Rumus Reciprocal Rank Fusion")
    st.latex(r"RRF(d) = \sum_{i} \frac{1}{k + rank_i(d)}")
    steps_row([
        ("Ranking BM25", f"Ambil {hy.depth} dokumen teratas dari BM25."),
        ("Ranking Semantic", f"Ambil {hy.depth} dokumen teratas dari Semantic Search."),
        ("Hitung 1/(k+rank)", f"Untuk tiap metode, dokumen di peringkat r mendapat 1/({k}+r)."),
        ("Jumlahkan", "Nilai dari kedua metode dijumlah, lalu diurutkan dari yang terbesar."),
    ])
    st.caption("Yang digabung adalah peringkat, bukan skor, karena skala skor BM25 dan cosine similarity berbeda.")

with st.container(key="card_rrf_query"):
    query = search_box("rrf", "Query", CONTOH_QUERY, placeholder="ketik query lalu tekan Enter")
    top_k = st.slider("Tampilkan", 5, 20, 10, key="rrf_topk")

if not query:
    st.info("Ketik query untuk melihat hitungan RRF.", icon=":material/keyboard:")
else:
    hasil = hy.search_detail(query, top_k)
    rows = []
    for i, r in enumerate(hasil, start=1):
        bm, sm = r["rank_bm25"], r["rank_semantic"]
        rows.append({
            "rank hybrid": i,
            "doc_id": r["doc_id"],
            "judul": engines.docs.loc[r["doc_id"], "title"],
            "rank BM25": bm,
            "nilai BM25": 1 / (k + bm) if bm else 0.0,
            "rank Semantic": sm,
            "nilai Semantic": 1 / (k + sm) if sm else 0.0,
            "skor RRF": r["score"],
        })
    tabel = pd.DataFrame(rows)

    with st.container(key="card_rrf_tabel"):
        card_title("Hitungan per dokumen", f"nilai = 1/({k} + rank). Kosong di kolom rank berarti dokumen tidak masuk "
                   f"{hy.depth} besar metode itu, jadi nilainya 0")
        angka = {c: st.column_config.NumberColumn(format="%.5f") for c in ["nilai BM25", "nilai Semantic", "skor RRF"]}
        angka["judul"] = st.column_config.TextColumn("judul", width="medium")
        st.dataframe(tabel, hide_index=True, width="stretch", column_config=angka)

        a = tabel.iloc[0]
        st.markdown(f"Contoh baris pertama, **{a['doc_id']}**: "
                    f"{a['nilai BM25']:.5f} + {a['nilai Semantic']:.5f} = **{a['skor RRF']:.5f}**")
        naik = tabel[(tabel["rank BM25"].isna()) | (tabel["rank Semantic"].isna())]
        if len(naik):
            st.caption(f"{len(naik)} dokumen hanya ditemukan oleh salah satu metode, tetapi tetap masuk {top_k} besar.")

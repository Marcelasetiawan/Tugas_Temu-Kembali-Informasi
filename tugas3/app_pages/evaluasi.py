import streamlit as st

from src.app_utils import get_eval_files
from src.ui import bar_chart, card_title

ringkasan, per_jenis, per_query = get_eval_files()
r = ringkasan.set_index("metode")

# kartu angka: Hybrid dibandingkan dengan BM25 (metode terbaik dari Tugas 2)
with st.container(horizontal=True):
    for m in ["P@5", "R@10", "MRR", "MAP"]:
        st.metric(f"{m} Hybrid", f"{r.loc['Hybrid (RRF)', m]:.3f}",
                  delta=f"{r.loc['Hybrid (RRF)', m] - r.loc['BM25', m]:+.3f} dari BM25", border=True)

with st.container(key="card_sky_grafik"):
    card_title("Perbandingan metode", f"Rata-rata dari {per_query['qid'].nunique()} query uji, K = 5 dan K = 10, "
               "MAP dihitung dari 100 hasil teratas")
    pilih = st.pills("Metrik", ["P@5", "R@5", "P@10", "R@10", "MRR", "MAP"], selection_mode="multi",
                     default=["P@5", "R@10", "MAP"], key="eval_metrik")
    if pilih:
        long = ringkasan.melt(id_vars="metode", value_vars=pilih, var_name="metrik", value_name="nilai")
        bar_chart(long, "metrik", "nilai", color="metode", height=320)
    st.dataframe(ringkasan, hide_index=True,
                 column_config={c: st.column_config.NumberColumn(format="%.3f") for c in ringkasan.columns[1:]})

with st.container(key="card_mint_jenis"):
    card_title("MAP per jenis query",
               "umum = query biasa, pendek_spesifik = 1 sampai 2 kata, parafrase = kata-katanya berbeda dari isi dokumen")
    st.dataframe(per_jenis, hide_index=True,
                 column_config={c: st.column_config.NumberColumn(format="%.3f") for c in per_jenis.columns[1:]})
    st.caption("Pada query parafrase, TF-IDF turun jauh karena kata di query tidak ada di dokumen. "
               "Semantic dan Hybrid lebih tahan, tapi masih ada query yang gagal.")

with st.container(key="card_peach_query"):
    card_title("Detail per query")
    daftar = per_query[["qid", "query"]].drop_duplicates()
    label = [f"{q.qid} · {q.query}" for q in daftar.itertuples()]
    dipilih = st.selectbox("Pilih query", label, index=None, key="eval_query",
                           placeholder="Pilih query untuk melihat nilainya di setiap metode")
    if dipilih is not None:
        qid = dipilih.split(" · ")[0]
        detail = per_query[per_query["qid"] == qid].drop(columns=["qid", "query"])
        st.dataframe(detail, hide_index=True,
                     column_config={c: st.column_config.NumberColumn(format="%.3f")
                                    for c in ["P@5", "R@5", "P@10", "R@10", "RR", "AP"]})

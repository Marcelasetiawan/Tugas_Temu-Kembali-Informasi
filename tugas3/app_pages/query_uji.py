import pandas as pd
import streamlit as st

from src.app_utils import EVAL_DIR, get_engines, get_queries
from src.ui import bar_chart, card_title

engines = get_engines()
queries = get_queries()
jml_relevan = queries["relevant"].str.len()

with st.container(horizontal=True):
    st.metric("Jumlah query uji", len(queries), border=True)
    st.metric("Rata-rata dokumen relevan", f"{jml_relevan.mean():.1f}", border=True)
    st.metric("Paling sedikit / paling banyak", f"{jml_relevan.min()} / {jml_relevan.max()}", border=True)
    st.metric("Jenis query", queries["jenis"].nunique(), border=True)

kiri, kanan = st.columns([1, 2])
with kiri:
    with st.container(key="card_jenis_q", height="stretch"):
        card_title("Jumlah query per jenis")
        per_jenis = queries["jenis"].value_counts().rename_axis("jenis").reset_index(name="jumlah")
        bar_chart(per_jenis, "jenis", "jumlah", height=230)
with kanan:
    with st.container(key="card_sumber_q", height="stretch"):
        card_title("Sumber ground truth")
        sumber = (queries["sumber_ground_truth"].str.replace("Tugas 2 (penilaian manual)", "Penilaian manual",
                                                             regex=False)
                  .value_counts()).rename_axis("sumber").reset_index(name="jumlah query")
        st.dataframe(sumber, hide_index=True, width="stretch")
        st.caption("Query dan ground truth yang sama dipakai untuk semua metode, supaya perbandingannya adil.")

with st.container(key="card_daftar_q"):
    card_title("Daftar query uji", f"Dibaca dari {EVAL_DIR.name}/queries.csv")
    st.dataframe(queries.assign(jumlah_relevan=jml_relevan)[
        ["qid", "query", "jenis", "jumlah_relevan", "kriteria_relevansi"]],
        hide_index=True, width="stretch", height=360)

with st.container(key="card_detail_q"):
    card_title("Dokumen relevan untuk satu query")
    label = [f"{q.qid} · {q.query}" for q in queries.itertuples()]
    dipilih = st.selectbox("Pilih query", label, key="gt_query", index=None,
                           placeholder="Pilih query untuk melihat dokumen relevannya")
    if dipilih is not None:
        baris = queries.iloc[label.index(dipilih)]
        st.caption(f"Kriteria: {baris['kriteria_relevansi']}")
        docs = engines.docs
        st.dataframe(pd.DataFrame([
            {"doc_id": d, "judul": docs.loc[d, "title"], "kategori": docs.loc[d, "kategori"], "url": docs.loc[d, "url"]}
            for d in baris["relevant"] if d in docs.index]),
            hide_index=True, width="stretch",
            column_config={"url": st.column_config.LinkColumn("url", display_text="buka")})
    st.page_link("app_pages/bandingkan.py", label="Coba query ini di halaman Bandingkan metode",
                 icon=":material/arrow_forward:")

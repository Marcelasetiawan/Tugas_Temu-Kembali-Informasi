import streamlit as st

from src.app_utils import METODE, cari, get_engines, get_queries, kartu_hasil, tampilkan_hasil
from src.metrics import precision_at_k

engines = get_engines()
queries = get_queries()

KETIK_SENDIRI = "Ketik query sendiri"
pilihan = [KETIK_SENDIRI] + [f"{q.qid} · {q.query} ({q.jenis})" for q in queries.itertuples()]

with st.container(key="card_lavender_banding"):
    with st.container(horizontal=True, vertical_alignment="bottom"):
        dipilih = st.selectbox("Query uji", pilihan, index=None, key="banding_pilih",
                               placeholder="Pilih query uji, atau pilih Ketik query sendiri")
        top_k = st.slider("Top-k", 3, 10, 5, key="banding_topk")
    relevan = None
    if dipilih is None:
        query = ""
    elif dipilih == KETIK_SENDIRI:
        query = st.text_input("Query", key="banding_query",
                              placeholder="contoh: makanan khas dari daging sapi").strip()
    else:
        baris = queries.iloc[pilihan.index(dipilih) - 1]
        query = baris["query"]
        relevan = set(baris["relevant"])
        st.caption(f"Ground truth {baris['qid']}: {len(relevan)} dokumen relevan. "
                   f"Kriteria: {baris['kriteria_relevansi']}")

if not query:
    st.info("Pilih query uji atau ketik query sendiri untuk membandingkan ketiga metode.",
            icon=":material/keyboard:")
else:
    urutan = ["BM25", "Semantic", "Hybrid (RRF)"]
    semua = {label: cari(engines, query, METODE[label], top_k) for label in urutan}

    # berapa dokumen yang sama di ketiga metode
    id_per_metode = [{r["doc_id"] for r in semua[label]} for label in urutan]
    sama = set.intersection(*id_per_metode)
    st.caption(f"{len(sama)} dari {top_k} dokumen muncul di ketiga metode.")

    for col, label in zip(st.columns(3), urutan):
        with col:
            st.subheader(label)
            if relevan is not None:
                ids = [r["doc_id"] for r in semua[label]]
                st.metric(f"P@{top_k}", f"{precision_at_k(ids, relevan, top_k):.2f}")
            if not semua[label]:
                tampilkan_hasil([], query, METODE[label])

    # kartu disusun per baris (peringkat), jadi kartu yang sejajar tingginya sama
    for i in range(max(len(h) for h in semua.values())):
        for col, label in zip(st.columns(3), urutan):
            with col:
                if i < len(semua[label]):
                    kartu_hasil(semua[label][i], query, METODE[label], relevan=relevan, maks_kata=30,
                                key_prefix=METODE[label], height="stretch")

import time

import streamlit as st

from src.app_utils import CONTOH_QUERY, METODE, cari, get_engines, search_box, tampilkan_hasil

engines = get_engines()

with st.container(key="card_sky_cari"):
    query = search_box("cari", "Query", CONTOH_QUERY,
                       placeholder="contoh: tarian yang memakai topeng")
    with st.container(horizontal=True, vertical_alignment="bottom"):
        # metode awal bisa dari URL, misalnya ?metode=hybrid
        dari_url = {v: k for k, v in METODE.items()}.get(st.query_params.get("metode", ""), "Semantic")
        label = st.segmented_control("Metode", list(METODE), default=dari_url, key="cari_metode")
        top_k = st.slider("Top-k", 3, 20, 5, key="cari_topk")

metode = METODE[label or "Semantic"]

if not query:
    st.info("Ketik query di atas atau klik salah satu contoh untuk mulai mencari.",
            icon=":material/keyboard:")
else:
    mulai = time.perf_counter()
    hasil = cari(engines, query, metode, top_k)
    lama = time.perf_counter() - mulai

    st.caption(f"{len(hasil)} dokumen teratas untuk \"{query}\" dengan {label} · {lama:.2f} detik")
    tampilkan_hasil(hasil, query, metode, key_prefix="cari")

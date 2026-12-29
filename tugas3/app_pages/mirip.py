import numpy as np
import streamlit as st

from src.app_utils import get_doc_vectors, get_engines
from src.ui import card_title

engines = get_engines()
docs = engines.docs
ids, vecs = get_doc_vectors()

with st.container(key="card_mirip_pilih"):
    card_title("Pilih dokumen", "Vektor dokumen = rata-rata vektor semua chunk-nya di embeddings.npy")
    with st.container(horizontal=True, vertical_alignment="bottom"):
        dipilih = st.selectbox("Dokumen", [f"{d} · {docs.loc[d, 'title']}" for d in ids], key="mirip_doc",
                               index=None, placeholder="Pilih atau ketik judul dokumen")
        top_k = st.slider("Jumlah dokumen mirip", 5, 10, 5, key="mirip_topk")
    if dipilih is not None:
        doc_id = dipilih.split(" · ")[0]
        d = docs.loc[doc_id]
        st.caption(f"Kategori {d['kategori']} · [{d['url']}]({d['url']})")
        st.write(" ".join(str(d["content"]).split()[:60]) + " ...")

if dipilih is None:
    st.info("Pilih satu dokumen untuk melihat dokumen lain yang paling mirip.", icon=":material/touch_app:")
else:
    i = ids.index(doc_id)
    sims = vecs @ vecs[i]
    urut = [j for j in np.argsort(-sims) if j != i][:top_k]

    for rank, j in enumerate(urut, start=1):
        m = docs.loc[ids[j]]
        with st.container(key=f"card_hasil_mirip_{rank}"):
            with st.container(horizontal=True, vertical_alignment="center"):
                st.badge(f"#{rank}", color="primary")
                st.markdown(f"**[{m['title']}]({m['url']})**")
                if m["kategori"] == d["kategori"]:
                    st.badge("kategori sama", color="green")
            st.caption(f"Cosine similarity {sims[j]:.4f} · {ids[j]} · kategori {m['kategori']}")
            st.progress(float(max(0.0, min(1.0, sims[j]))))
            st.write(" ".join(str(m["content"]).split()[:45]) + " ...")

    sama = sum(docs.loc[ids[j], "kategori"] == d["kategori"] for j in urut)
    st.caption(f"{sama} dari {top_k} dokumen mirip punya kategori yang sama. Kemiripan dihitung dari jarak vektor, "
               "bukan dari pemahaman isi seperti manusia.")

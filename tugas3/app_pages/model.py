import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from src.app_utils import MODEL_DIR, get_engines, get_peta_embedding, isi_folder_model
from src.ui import EMAS, HIJAU, MAHONI, card_title, transparent

engines = get_engines()
sem = engines.semantic
cfg = engines.config

with st.container(horizontal=True):
    st.metric("Model", cfg["model_name"].split("/")[-1], border=True)
    st.metric("Ukuran embeddings.npy", f"{sem.embeddings.shape[0]} x {sem.embeddings.shape[1]}", border=True)
    st.metric("Panjang maksimal input", f"{sem.model.max_seq_length} token", border=True)
    st.metric("Disimpan", cfg.get("disimpan", "-"), border=True)

kiri, kanan = st.columns(2)
with kiri:
    with st.container(key="card_config", height="stretch"):
        card_title("Isi config.json", "Pengaturan yang ditulis notebook saat menyimpan model")
        st.json(cfg)
with kanan:
    with st.container(key="card_file", height="stretch"):
        card_title("Isi folder model_tersimpan", f"Total {isi_folder_model()['ukuran_mb'].sum():.0f} MB")
        st.dataframe(isi_folder_model(), hide_index=True, width="stretch", height=330,
                     column_config={"ukuran_mb": st.column_config.NumberColumn("ukuran (MB)", format="%.2f")})

with st.container(key="card_peta"):
    peta, varians = get_peta_embedding()
    card_title("Peta embedding dokumen",
               "Vektor tiap dokumen (rata-rata vektor chunk-nya) diperkecil jadi 2 dimensi dengan PCA. "
               f"Dua sumbu ini mewakili {100 * varians.sum():.1f}% variasi data, jadi hanya gambaran kasar")
    titik = alt.Chart(peta).mark_circle(size=60, opacity=0.75).encode(
        x=alt.X("x:Q", title="komponen 1", axis=alt.Axis(labels=False, ticks=False)),
        y=alt.Y("y:Q", title="komponen 2", axis=alt.Axis(labels=False, ticks=False)),
        color=alt.Color("kategori:N", scale=alt.Scale(range=[MAHONI, HIJAU, EMAS]),
                        legend=alt.Legend(orient="bottom", title=None)),
        tooltip=["doc_id", "judul", "kategori"])
    st.altair_chart(transparent(titik.properties(height=380)), width="stretch")
    st.caption("Dokumen yang letaknya berdekatan punya vektor yang mirip. Arahkan kursor ke titik untuk melihat judulnya.")

kiri, kanan = st.columns(2)
with kiri:
    with st.container(key="card_chunk_sebaran", height="stretch"):
        card_title("Jumlah chunk per dokumen", f"Dari chunks.csv, {cfg['chunk_words']} kata per chunk, overlap {cfg['overlap']}")
        per_doc = pd.Series(sem.chunk_doc_ids).value_counts().rename("jumlah_chunk").reset_index()
        hist = alt.Chart(per_doc).mark_bar(color=MAHONI, cornerRadiusTopLeft=2, cornerRadiusTopRight=2).encode(
            x=alt.X("jumlah_chunk:O", title="jumlah chunk", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("count():Q", title="jumlah dokumen"))
        st.altair_chart(transparent(hist.properties(height=240)), width="stretch")
with kanan:
    with st.container(key="card_chunk_isi", height="stretch"):
        card_title("Lihat chunk sebuah dokumen")
        docs = engines.docs
        pilihan = [f"{d} · {docs.loc[d, 'title']}" for d in pd.unique(sem.chunk_doc_ids)]
        dipilih = st.selectbox("Dokumen", pilihan, key="model_doc", index=None,
                               placeholder="Pilih dokumen untuk melihat chunk-nya")
        if dipilih is not None:
            idx = np.where(sem.chunk_doc_ids == dipilih.split(" · ")[0])[0]
            st.caption(f"{len(idx)} chunk, baris {idx[0]} sampai {idx[-1]} di embeddings.npy")
            nomor = st.radio("Chunk ke", list(range(1, len(idx) + 1)), horizontal=True, key="model_chunk")
            st.write(sem.chunk_texts[idx[nomor - 1]])

with st.container(key="card_coba_vektor"):
    card_title("Coba ubah teks jadi vektor", "Teks diproses oleh model yang dimuat dari model_tersimpan/model")
    teks = st.text_input("Teks", key="model_teks", placeholder="contoh: tari topeng dari Jawa Barat").strip()
    if teks:
        vec = sem.encode([sem.query_prefix + teks])[0]
        with st.container(horizontal=True):
            st.metric("Panjang vektor", len(vec), border=True)
            st.metric("Norma (panjang) vektor", f"{np.linalg.norm(vec):.4f}", border=True)
            st.metric("Nilai terkecil / terbesar", f"{vec.min():.3f} / {vec.max():.3f}", border=True)
        st.caption(f'Input ke model: "{sem.query_prefix}{teks}". Norma 1 karena vektor dinormalisasi, '
                   "jadi cosine similarity cukup dihitung dengan perkalian titik (dot product).")
        nilai = pd.DataFrame({"dimensi": np.arange(len(vec)), "nilai": vec})
        garis = alt.Chart(nilai).mark_bar(color=HIJAU).encode(
            x=alt.X("dimensi:Q", title="dimensi ke"), y=alt.Y("nilai:Q", title="nilai"),
            tooltip=["dimensi", alt.Tooltip("nilai:Q", format=".4f")])
        st.altair_chart(transparent(garis.properties(height=200)), width="stretch")
        sims = sem.embeddings @ vec
        top = np.argsort(-sims)[:5]
        st.dataframe(pd.DataFrame({
            "baris chunk": top,
            "doc_id": sem.chunk_doc_ids[top],
            "cosine": sims[top],
            "isi chunk": [sem.chunk_texts[i][:140] + " ..." for i in top],
        }), hide_index=True, width="stretch",
            column_config={"cosine": st.column_config.NumberColumn(format="%.4f")})

st.caption(f"Bobot model dimuat dari {sem.sumber_model}. Embedding dan chunk selalu dibaca dari {MODEL_DIR.name}/. "
           "Kalau folder ini dihapus, jalankan lagi notebook bagian 9.1.")

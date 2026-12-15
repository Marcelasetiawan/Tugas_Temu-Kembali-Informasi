import os

import streamlit as st

from src import rag
from src.app_utils import get_engines, potong

engines = get_engines()

CONTOH = [
    "Bagaimana prosesi pemakaman adat di Toraja?",
    "Apa itu ondel-ondel dan kapan biasanya ditampilkan?",
    "Terbuat dari apa angklung dan bagaimana cara memainkannya?",
    "Siapa pemenang Piala Dunia sepak bola tahun 2010?",
]

with st.container(key="card_butter_tanya"):
    # key diambil dari environment variable kalau ada, kalau tidak diketik di sini.
    # key hanya disimpan di session selama halaman dibuka, tidak ditulis ke file.
    key_env = os.environ.get("GEMINI_API_KEY", "")
    if key_env:
        st.caption("API key Gemini diambil dari environment variable GEMINI_API_KEY.")
        api_key = key_env
    else:
        api_key = st.text_input("API key Gemini", type="password", key="tanya_key",
                                help="Buat gratis di aistudio.google.com, menu Get API key.")

    st.session_state.setdefault("tanya_q", "")

    def isi(teks):
        st.session_state["tanya_q"] = teks

    pertanyaan = st.text_input("Pertanyaan", key="tanya_q",
                               placeholder="contoh: Apa makna motif pada kain batik?").strip()
    st.caption("Contoh pertanyaan (yang terakhir sengaja di luar topik)")
    with st.container(horizontal=True, gap="small", key="tanya_examples"):
        for i, c in enumerate(CONTOH):
            st.button(c, key=f"tanya_ex_{i}", on_click=isi, args=(c,), width="content")
    kirim = st.button("Tanya Gemini", icon=":material/send:", type="primary", key="tanya_kirim",
                      disabled=not pertanyaan)

if not pertanyaan:
    st.info("Tulis pertanyaan, lalu klik Tanya Gemini.", icon=":material/forum:")
    st.stop()

# langkah retrieval: 4 dokumen teratas dari Hybrid Search
hasil = engines.hybrid.search_detail(pertanyaan, rag.TOP_K_KONTEKS)
prompt = rag.susun_prompt(pertanyaan, rag.susun_konteks(engines.docs, hasil))
kunci = rag.kunci_cache(prompt)
cache = rag.baca_cache()

jawaban, dari_cache = None, False
if kunci in cache:
    jawaban, dari_cache = cache[kunci], True
elif kirim:
    if not api_key:
        st.warning("Isi API key Gemini dulu.", icon=":material/key:")
    else:
        try:
            with st.spinner("Menunggu jawaban Gemini ..."):
                jawaban = rag.panggil_gemini(
                    api_key, prompt,
                    saat_menunggu=lambda s: st.toast(f"Kena batas pemakaian, menunggu {s} detik ..."))
            rag.simpan_cache(kunci, jawaban)
        except Exception as e:
            st.error(str(e), title="Gagal memanggil Gemini", icon=":material/error:")

with st.container(key="card_hasil_jawaban"):
    st.subheader("Jawaban")
    if jawaban:
        st.markdown(jawaban.replace("$", "\\$"))
        st.caption(f"Model {rag.GEMINI_MODEL}" + (" · diambil dari cache" if dari_cache else ""))
    else:
        st.caption("Belum ada jawaban. Klik Tanya Gemini.")

st.subheader("Dokumen yang dipakai sebagai konteks")
st.caption("Hanya dokumen ini yang dikirim ke Gemini. Jawaban di atas sebaiknya dicek ke sumbernya.")
for i, r in enumerate(hasil, start=1):
    d = engines.docs.loc[r["doc_id"]]
    with st.container(key=f"card_hasil_konteks_{i}"):
        with st.container(horizontal=True, vertical_alignment="center"):
            st.badge(f"[{r['doc_id']}]", color="primary")
            st.markdown(f"**[{d['title']}]({d['url']})**")
        st.caption(f"Peringkat di BM25 #{r['rank_bm25'] or '-'}, di Semantic #{r['rank_semantic'] or '-'}")
        st.markdown(potong(r["passage"] or d["content"], 40).replace("$", "\\$"))

with st.expander("Lihat prompt yang dikirim"):
    st.text(rag.SYSTEM_INSTRUCTION)
    st.text(prompt[:3000] + (" ..." if len(prompt) > 3000 else ""))

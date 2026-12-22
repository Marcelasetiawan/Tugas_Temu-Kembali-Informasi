import altair as alt
import pandas as pd
import streamlit as st

from src.app_utils import DATA_PATH, get_engines
from src.ui import MAHONI, bar_chart, card_title, transparent

engines = get_engines()
df = engines.df
report = engines.report
kata = df["content"].str.split().str.len()

with st.container(horizontal=True):
    st.metric("Dokumen awal (hasil crawling)", report["Dokumen awal"], border=True)
    st.metric("Setelah dibersihkan", len(df), border=True)
    st.metric("Rata-rata kata per dokumen", f"{kata.mean():.0f}", border=True)
    st.metric("Kata terpendek / terpanjang", f"{kata.min()} / {kata.max()}", border=True)

kiri, kanan = st.columns(2)
with kiri:
    with st.container(key="card_bersih", height="stretch"):
        card_title("Pembersihan data", "Hasil fungsi load_dataset() saat aplikasi dibuka")
        kosong = report["Nilai kosong per kolom wajib"]
        st.table(pd.DataFrame([
            ("Dokumen awal", str(report["Dokumen awal"])),
            ("Nilai kosong (title / content)", f"{kosong.get('title', 0)} / {kosong.get('content', 0)}"),
            ("Setelah buang content kosong", str(report["Setelah buang content kosong"])),
            ("Setelah buang duplikat", str(report["Setelah buang duplikat (doc_id, url, content)"])),
        ], columns=["Tahap", "Jumlah"]).set_index("Tahap"))
        st.caption(f"Sumber: {DATA_PATH.relative_to(DATA_PATH.parents[1]).as_posix()}")
with kanan:
    with st.container(key="card_kategori", height="stretch"):
        card_title("Jumlah dokumen per kategori")
        per_kat = df["kategori"].value_counts().rename_axis("kategori").reset_index(name="jumlah")
        bar_chart(per_kat, "kategori", "jumlah", height=220)

with st.container(key="card_panjang"):
    card_title("Sebaran panjang dokumen", "Jumlah kata per dokumen. Ini alasan dokumen dipecah jadi chunk, "
               f"karena batas model {engines.semantic.model.max_seq_length} token")
    hist = alt.Chart(pd.DataFrame({"jumlah_kata": kata})).mark_bar(color=MAHONI, cornerRadiusTopLeft=2,
                                                                   cornerRadiusTopRight=2).encode(
        x=alt.X("jumlah_kata:Q", bin=alt.Bin(maxbins=30), title="jumlah kata"),
        y=alt.Y("count():Q", title="jumlah dokumen"))
    st.altair_chart(transparent(hist.properties(height=230)), width="stretch")

with st.container(key="card_struktur"):
    card_title("Struktur kolom")
    contoh = df.iloc[0]
    st.dataframe(pd.DataFrame({
        "kolom": df.columns[:8],
        "tipe": [str(df[c].dtype) for c in df.columns[:8]],
        "contoh isi": [str(contoh[c])[:80] for c in df.columns[:8]],
    }), hide_index=True, width="stretch")

def reset_kalau_kategori_kosong():
    # kategori dihapus semua: daftar kembali ke awal
    if not st.session_state["ds_kat"]:
        st.session_state["ds_cari"] = ""
        st.session_state["ds_doc"] = None


with st.container(key="card_jelajah"):
    card_title("Jelajah dokumen")
    with st.container(horizontal=True, vertical_alignment="bottom"):
        # type search memberi tombol x untuk menghapus seluruh teks
        cari_judul = st.text_input("Cari judul", placeholder="contoh: reog", key="ds_cari",
                                   type="search", live=True)
        pilih_kat = st.multiselect("Kategori", sorted(df["kategori"].unique()), key="ds_kat",
                                   placeholder="Semua kategori", on_change=reset_kalau_kategori_kosong)
    tampil = df.assign(jumlah_kata=kata)
    if cari_judul:
        tampil = tampil[tampil["title"].str.contains(cari_judul, case=False, regex=False)]
    if pilih_kat:
        tampil = tampil[tampil["kategori"].isin(pilih_kat)]
    st.caption(f"{len(tampil)} dokumen")
    st.dataframe(tampil[["doc_id", "title", "kategori", "jumlah_kata", "url"]], hide_index=True,
                 width="stretch", height=320,
                 column_config={"url": st.column_config.LinkColumn("url", display_text="buka")})
    if len(tampil):
        doc = st.selectbox("Baca isi dokumen", tampil["doc_id"] + " · " + tampil["title"], key="ds_doc",
                           index=None, placeholder="Pilih dokumen yang mau dibaca")
        if doc:
            d = engines.docs.loc[doc.split(" · ")[0]]
            with st.expander(d["title"], expanded=True):
                st.write(d["content"])

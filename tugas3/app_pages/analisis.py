# Semua isi halaman ini dihitung dari evaluation/hasil_evaluasi_per_query.csv
import altair as alt
import streamlit as st

from src.app_utils import get_eval_files
from src.ui import EMAS, HIJAU, MAHONI, card_title, transparent

_, _, per_query = get_eval_files()
metode = list(dict.fromkeys(per_query["metode"]))

with st.container(key="card_heat"):
    card_title("Average Precision tiap query", "Makin gelap makin baik. Arahkan kursor untuk melihat nilainya")
    pilih = st.multiselect("Metode", metode, default=[m for m in ["TF-IDF", "BM25", "Semantic", "Hybrid (RRF)"]
                                                      if m in metode], key="an_metode")
    data = per_query[per_query["metode"].isin(pilih)]
    heat = alt.Chart(data).mark_rect(cornerRadius=2).encode(
        x=alt.X("metode:N", sort=pilih, title=None, axis=alt.Axis(labelAngle=0, orient="top")),
        y=alt.Y("qid:N", sort=list(dict.fromkeys(per_query["qid"])), title=None),
        color=alt.Color("AP:Q", scale=alt.Scale(domain=[0, 1], range=["#F6ECDA", EMAS, MAHONI]),
                        legend=alt.Legend(orient="bottom", title="AP")),
        tooltip=["qid", "query", "jenis", "metode", alt.Tooltip("AP:Q", format=".3f")])
    teks = heat.mark_text(fontSize=10).encode(
        text=alt.Text("AP:Q", format=".2f"),
        color=alt.condition(alt.datum.AP > 0.6, alt.value("#FFF7E6"), alt.value("#2B1A12")))
    st.altair_chart(transparent((heat + teks).properties(height=26 * per_query["qid"].nunique())), width="stretch")

with st.container(key="card_selisih"):
    card_title("Selisih Semantic dan metode klasik", "Selisih AP per query, positif berarti Semantic lebih baik")
    with st.container(horizontal=True):
        a = st.selectbox("Metode modern", metode, index=metode.index("Semantic") if "Semantic" in metode else 0, key="an_a")
        b = st.selectbox("Metode klasik", metode, index=metode.index("BM25") if "BM25" in metode else 0, key="an_b")
    lebar = per_query.pivot_table(index=["qid", "query", "jenis"], columns="metode", values="AP").reset_index()
    # dibulatkan 2 angka seperti tabel AP di laporan, selisih yang sangat kecil dianggap sama
    lebar["selisih"] = (lebar[a].round(2) - lebar[b].round(2)).round(2)
    lebar = lebar.sort_values("selisih")
    batang = alt.Chart(lebar).mark_bar(cornerRadiusEnd=2).encode(
        x=alt.X("selisih:Q", title=f"AP {a} dikurangi AP {b}"),
        y=alt.Y("qid:N", sort=list(lebar["qid"]), title=None, axis=alt.Axis(labelOverlap=False)),
        color=alt.condition(alt.datum.selisih > 0, alt.value(HIJAU), alt.value(MAHONI)),
        tooltip=["qid", "query", "jenis", alt.Tooltip("selisih:Q", format=".3f")])
    st.altair_chart(transparent(batang.properties(height=22 * len(lebar))), width="stretch")
    menang = int((lebar["selisih"] > 0).sum())
    kalah = int((lebar["selisih"] < 0).sum())
    st.caption(f"{a} lebih baik di {menang} query, {b} lebih baik di {kalah} query, "
               f"sama di {len(lebar) - menang - kalah} query.")

kiri, kanan = st.columns(2)
for kunci, kol, judul, baris in [("a", kiri, f"Query di mana {a} paling unggul", lebar.tail(2).iloc[::-1]),
                                 ("b", kanan, f"Query di mana {b} paling unggul", lebar.head(2))]:
    with kol:
        with st.container(key=f"card_contoh_{kunci}", height="stretch"):
            card_title(judul, "Dipilih otomatis dari selisih AP terbesar")
            for _, q in baris.iterrows():
                st.markdown(f"**{q['qid']} · {q['query']}** ({q['jenis']})")
                st.caption(f"AP {a} {q[a]:.3f} · AP {b} {q[b]:.3f}")
            st.page_link("app_pages/bandingkan.py", label="Lihat hasilnya di Bandingkan metode",
                         icon=":material/arrow_forward:")

with st.container(key="card_gagal"):
    card_title("Query yang masih sulit", "AP di bawah 0,5 untuk metode yang dipilih di atas")
    sulit = lebar[(lebar[a] < 0.5) | (lebar[b] < 0.5)][["qid", "query", "jenis", a, b]]
    if len(sulit):
        st.dataframe(sulit, hide_index=True, width="stretch",
                     column_config={c: st.column_config.NumberColumn(format="%.3f") for c in [a, b]})
    else:
        st.success("Tidak ada query dengan AP di bawah 0,5.")

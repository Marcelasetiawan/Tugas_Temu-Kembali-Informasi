# Semua angka di halaman ini dibaca dari model_tersimpan/config.json, embeddings.npy,
# dataset, dan file di folder evaluation/. Tidak ada angka yang diketik langsung.
import datetime

import altair as alt
import streamlit as st

from src.app_utils import CONTOH_QUERY, get_engines, get_eval_files, get_queries, potong
from src.ui import (EMAS, HIJAU, MAHONI, TEKS, UNGU, aksi_tile, bar_list, card_title, fmt_angka, hero,
                    kpi_cards, steps_row, transparent)

engines = get_engines()
cfg = engines.config
sem = engines.semantic
ringkasan, per_jenis, _ = get_eval_files()
queries = get_queries()
df = engines.df
r = ringkasan.set_index("metode")

terbaik = r["MAP"].idxmax()
nama_model = cfg["model_name"].split("/")[-1]
kategori = df["kategori"].value_counts()
hybrid = r.loc["Hybrid (RRF)"]


def ke_cari(teks):
    # query dibawa ke halaman Cari dokumen dengan metode Hybrid
    st.session_state["cari_query"] = teks
    st.switch_page("app_pages/cari.py", query_params={"q": teks, "metode": "hybrid"})


hero("HALO, SELAMAT DATANG",
     "Mau kenalan dengan <em>budaya</em> apa hari ini?",
     "Ketik saja yang kamu ingat, misalnya \"tarian pakai topeng harimau\". Tidak perlu tahu "
     "nama tradisinya, Pustaka Budaya akan mencarikan artikel yang paling nyambung dengan maksudmu.",
     [(len(df), "artikel budaya siap dibaca"),
      (len(kategori), "kategori: " + " dan ".join(kategori.index)),
      (f"{hybrid['P@5'] * 100:.0f}%", "hasil teratas yang tepat sasaran")])

st.space("small")
with st.container(key="card_cari_cepat"):
    card_title("Langsung cari, yuk!", "Tulis seperti sedang bercerita ke teman")
    with st.form("form_cari_cepat", border=False, enter_to_submit=True):
        with st.container(horizontal=True, vertical_alignment="bottom"):
            teks = st.text_input("Kamu mau cari apa?", placeholder="contoh: upacara adat saat panen padi",
                                 label_visibility="collapsed")
            kirim = st.form_submit_button("Cari", icon=":material/search:", type="primary", width="content")
    if kirim and teks.strip():
        ke_cari(teks.strip())
    elif kirim:
        st.toast("Tulis dulu yang mau dicari, ya.", icon=":material/edit:")
    st.caption("Atau coba salah satu ini")
    with st.container(horizontal=True, gap="small", key="beranda_examples"):
        for i, ex in enumerate(CONTOH_QUERY):
            if st.button(ex, key=f"beranda_ex_{i}", width="content"):
                ke_cari(ex)

st.space("small")
st.html('<div class="tb-judul-bagian">Mau ngapain hari ini?</div>')
aksi = [
    ("card_aksi_cari", "search", MAHONI, "Cari artikel", "Ketik pertanyaan, dapatkan artikel yang paling pas.",
     "app_pages/cari.py"),
    ("card_aksi_banding", "target", HIJAU, "Bandingkan cara mencari",
     "Lihat hasil tiga cara mencari secara berdampingan.", "app_pages/bandingkan.py"),
    ("card_aksi_koleksi", "landmark", EMAS, "Jelajah koleksi", "Baca langsung isi artikel per kategori.",
     "app_pages/dataset.py"),
    ("card_aksi_mirip", "layers", UNGU, "Temukan yang mirip",
     "Suka satu artikel? Cari artikel lain yang serupa.", "app_pages/mirip.py"),
]
for kol, (key, icon, warna, judul, ket, path) in zip(st.columns(4), aksi):
    with kol:
        with st.container(key=key, height="stretch"):
            aksi_tile(judul, ket, icon, warna)
            st.page_link(path, label="Buka", icon=":material/arrow_forward:")

st.space("small")
with st.container(key="card_alur"):
    card_title("Begini cara kami mencarikan untukmu", "Semua terjadi dalam hitungan detik")
    steps_row([
        ("Kamu bercerita", "Tulis yang kamu cari dengan kalimat bebas, boleh panjang boleh pendek."),
        ("Kami pahami maksudnya", "Kalimatmu diubah jadi angka yang mewakili maknanya, "
                                  "jadi kata yang beda tapi artinya mirip tetap ketemu."),
        ("Kami cocokkan katanya", "Artikel yang memuat kata-kata dari kalimatmu juga ikut dicari."),
        ("Hasilnya digabung", "Dua daftar tadi digabung, artikel yang unggul di keduanya naik ke atas."),
        ("Tinggal baca", "Artikel teratas muncul lengkap dengan potongan teks yang paling nyambung."),
    ])

kiri, kanan = st.columns([3, 2])
with kiri:
    with st.container(key="card_pilihan", height="stretch"):
        hari_ini = datetime.date.today()
        card_title("Artikel pilihan hari ini", "Berganti setiap hari, siapa tahu ada yang baru buatmu")
        pilihan = df.sample(3, random_state=hari_ini.toordinal())
        for _, d in pilihan.iterrows():
            st.markdown(f"**[{d['title']}]({d['url']})** :orange-badge[{d['kategori']}]")
            st.caption(potong(d["content"], 28))
with kanan:
    with st.container(key="card_koleksi", height="stretch"):
        card_title("Isi koleksi", "Jumlah artikel di tiap kategori")
        bar_list(list(kategori.items()), [MAHONI, HIJAU, EMAS, UNGU])
        st.caption(f"Rata-rata {df['jumlah_kata'].mean():.0f} kata per artikel, "
                   "semuanya dari indonesiakaya.com")
        st.page_link("app_pages/dataset.py", label="Lihat semua artikel", icon=":material/arrow_forward:")

kiri, kanan = st.columns([3, 2])
with kiri:
    with st.container(key="card_map", height="stretch"):
        card_title("Cara mencari mana yang paling tepat?",
                   f"Diuji dengan {len(queries)} pertanyaan. Makin panjang batangnya, makin tepat urutan hasilnya")
        chart = alt.Chart(ringkasan).mark_bar(cornerRadiusEnd=3).encode(
            y=alt.Y("metode:N", sort=None, title=None, axis=alt.Axis(labelLimit=220)),
            x=alt.X("MAP:Q", scale=alt.Scale(domain=[0, 1]), title="skor MAP (0 sampai 1)"),
            color=alt.condition(alt.datum.metode == terbaik, alt.value(HIJAU), alt.value(MAHONI)),
            tooltip=["metode", alt.Tooltip("MAP:Q", format=".3f")])
        text = chart.mark_text(align="left", dx=4, color=TEKS).encode(text=alt.Text("MAP:Q", format=".3f"))
        st.altair_chart(transparent((chart + text).properties(height=260, padding={"left": 20, "right": 10, "top": 5, "bottom": 5})), width="stretch")
with kanan:
    with st.container(key="card_jenis", height="stretch"):
        card_title("Tips memilih cara mencari", "Dari hasil uji tiap jenis pertanyaan")
        nama_jenis = {"umum": "Kalimat biasa", "pendek_spesifik": "Nama tradisi yang singkat",
                      "parafrase": "Pakai kata-katamu sendiri"}
        dipakai = ["BM25", "Semantic", "Hybrid (RRF)"]
        for _, row in per_jenis.iterrows():
            nilai = row[dipakai].astype(float)
            st.markdown(f"**{nama_jenis.get(row['jenis'], row['jenis'])}**  \n"
                        f"pakai {nilai.idxmax()} (skor {nilai.max():.3f})")
        st.page_link("app_pages/evaluasi.py", label="Lihat hasil uji lengkap", icon=":material/arrow_forward:")

with st.expander("Untuk yang penasaran: detail teknis", icon=":material/tune:"):
    kpi_cards([
        {"label": "Jumlah dokumen", "value": len(df), "icon": "file", "color": MAHONI, "pct": 100,
         "sub": " · ".join(f"{k} {v}" for k, v in kategori.items())},
        {"label": "Chunk di model tersimpan", "value": fmt_angka(cfg["jumlah_chunk"]), "icon": "layers",
         "color": HIJAU, "pct": 100,
         "sub": f"{cfg['chunk_words']} kata per chunk, overlap {cfg['overlap']}"},
        {"label": "Dimensi vektor", "value": cfg["dimensi"], "icon": "hash", "color": EMAS, "pct": 100,
         "sub": f"matriks embedding {sem.embeddings.shape[0]} x {sem.embeddings.shape[1]}"},
        {"label": "Query uji", "value": len(queries), "icon": "target", "color": UNGU, "pct": 100,
         "sub": " · ".join(f"{k} {v}" for k, v in queries["jenis"].value_counts().items())},
    ])
    st.space("small")
    st.markdown(
        f"- Model embedding: **{cfg['model_name']}**, disimpan {cfg.get('disimpan', '-')}\n"
        f"- Awalan query \"{cfg['query_prefix']}\" dan awalan dokumen \"{cfg['passage_prefix']}\"\n"
        f"- BM25 dengan k1 = {engines.classical.bm25.k1} dan b = {engines.classical.bm25.b}\n"
        f"- Hasil BM25 dan Semantic digabung dengan Reciprocal Rank Fusion, k = {engines.hybrid.k}")
    st.page_link("app_pages/tentang.py", label="Selengkapnya di Tentang sistem", icon=":material/info:")

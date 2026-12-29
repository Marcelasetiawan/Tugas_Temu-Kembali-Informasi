"""
Komponen tampilan dashboard. Gayanya seperti stiker: garis tepi coklat tua tebal,
bayangan padat, warna batik sogan (coklat soga, merah bata, emas, nila), pola kawung di latar.
Gambar pola dan logo ada di folder static/ (lihat .streamlit/config.toml).
"""

import base64
import datetime
import html

import altair as alt
import streamlit as st

# nama lama tetap dipakai supaya halaman lain tidak perlu diubah
MAHONI = "#B4462F"    # merah bata
HIJAU = "#3F6E4A"     # hijau daun tua
EMAS = "#D9A033"      # emas
TERAKOTA = "#C4553A"
COKLAT = "#6B4430"
DAUN = "#7FA65A"
UNGU = "#2F4E78"     # nila
TEKS = "#2E1D14"

POLA = "app/static/pola_kawung.png"
POLA_PUTIH = "app/static/pola_putih.png"
LOGO = "app/static/logo_kecil.png"
LOGO_BESAR = "app/static/logo.png"

CSS = """
<style>
:root { --ink:#2E1D14; --krem:#F6E9CF; --kertas:#FFF8EA; --terakota:#B4462F;
        --toska:#6A3B22; --kunyit:#E9B949; }

/* ---------- latar halaman: krem dengan pola kawung ---------- */
[data-testid="stAppViewContainer"] { background: url("__POLA__") 0 0 / 120px repeat, var(--krem); }
[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 3.6rem; }
h1, h2, h3 { color: var(--ink); }

/* ---------- sidebar toska ---------- */
section[data-testid="stSidebar"] { background: url("__POLA_PUTIH__") 0 0 / 120px repeat, var(--toska);
                                   border-right: 3px solid var(--ink); }
section[data-testid="stSidebar"] > div { background: transparent; }
section[data-testid="stSidebar"] [data-testid="stPageLink"] a {
    border-radius: 14px; padding: 0.3rem 0.75rem; margin: 4px 0;
    background: rgba(255,255,255,0.10); border: 2px solid rgba(255,255,255,0.38);
    transition: transform .12s ease, background .12s ease;
}
section[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover { background: rgba(255,255,255,0.22); transform: translateX(3px); }
section[data-testid="stSidebar"] [data-testid="stPageLink"] a p { font-weight: 700; }
.sb-brand { display:flex; align-items:center; gap:14px; padding: 6px 4px 18px 4px;
            border-bottom: 2px dashed rgba(255,255,255,0.5); margin-bottom: 4px; }
.sb-brand img { width:60px; height:60px; flex-shrink:0; background: var(--krem); border:3px solid var(--ink);
                border-radius:18px; padding:5px; box-shadow: 3px 3px 0 var(--ink); transform: rotate(-5deg); }
.sb-title { font-family:'Fredoka', sans-serif; font-weight:700; font-size:1.45rem; line-height:1.05; color:#FFFFFF;
            -webkit-text-stroke: 1.2px var(--ink); paint-order: stroke fill; text-shadow: 2px 2px 0 var(--ink); }
.sb-sub { color:#F2C55C; font-size:0.8rem; font-weight:700; margin-top:4px; }
.sb-section { color:#F2C55C; font-size:0.76rem; font-weight:800; letter-spacing:0.14em;
              text-transform:uppercase; margin: 18px 0 2px 6px; }
.sb-foot { color:#FFFFFF; font-size:0.78rem; line-height:1.65; background: rgba(0,0,0,0.16);
           border: 2px dashed rgba(255,255,255,0.55); border-radius:16px; padding: 10px 12px; margin-top: 16px; }
.sb-foot b { color:#F2C55C; font-weight:800; }

/* ---------- header halaman: pita terakota berbintik ---------- */
.tb-header { display:flex; justify-content:space-between; align-items:center; gap:18px;
             background: radial-gradient(rgba(255,255,255,0.30) 2px, transparent 2.6px) 0 0 / 18px 18px, #B84A30;
             border:3px solid var(--ink); border-radius:26px; padding:20px 26px;
             box-shadow: 6px 6px 0 var(--ink); margin: 0 6px 12px 0; }
.tb-title { font-family:'Fredoka', sans-serif; font-weight:700; font-size:2.05rem; line-height:1.12; color:#FFFFFF;
            -webkit-text-stroke: 1.5px var(--ink); paint-order: stroke fill; text-shadow: 3px 3px 0 var(--ink); }
.tb-sub { color:#FFFFFF; font-weight:700; font-size:0.95rem; margin-top:6px; }
.tb-chip { display:flex; align-items:center; gap:10px; background: var(--kunyit); border:3px solid var(--ink);
           border-radius:18px; padding:8px 18px 8px 8px; box-shadow: 4px 4px 0 var(--ink);
           transform: rotate(2.5deg); white-space:nowrap; }
.tb-chip img { width:38px; height:38px; }
.tb-chip-name { font-family:'Fredoka', sans-serif; font-weight:600; font-size:0.98rem; color: var(--ink); line-height:1.2; }
.tb-chip-date { font-size:0.8rem; color: var(--ink); font-weight:700; }
@media (max-width: 900px) { .tb-header { flex-direction:column; align-items:flex-start; } .tb-chip { transform:none; } }

/* ---------- hero di Dashboard ---------- */
.tb-hero { display:grid; grid-template-columns: 1.6fr 1fr; gap:26px; align-items:center;
           background: url("__POLA_PUTIH__") 0 0 / 120px repeat, #DCE3EC;
           border:3px solid var(--ink); border-radius:30px; padding:32px 38px;
           box-shadow: 7px 7px 0 var(--ink); margin-right:7px; }
.tb-badge { display:inline-block; background: var(--toska); color:#FFFFFF; border:2.5px solid var(--ink);
            border-radius:999px; padding:5px 14px; font-size:0.72rem; font-weight:800; letter-spacing:0.12em;
            box-shadow: 3px 3px 0 var(--ink); transform: rotate(-1.5deg); }
.tb-hero-title { font-family:'Fredoka', sans-serif; font-size:2.45rem; font-weight:700; line-height:1.15;
                 color: var(--ink); margin:20px 0 12px 0; }
.tb-hero-title em { font-style:normal; color: var(--terakota); padding: 0 4px;
                    background: linear-gradient(transparent 60%, #F0CE7E 60%); }
.tb-hero-text { color:#4A3528; font-size:1rem; font-weight:600; line-height:1.6; max-width:600px; }
.tb-hero-stats { display:grid; grid-template-columns: repeat(3, 1fr); gap:14px; margin-top:24px; max-width:620px; }
.tb-stat { border:3px solid var(--ink); border-radius:18px; padding:12px 14px; box-shadow: 4px 4px 0 var(--ink); }
.tb-stat:nth-child(1) { background:#EDB39B; transform: rotate(-1.5deg); }
.tb-stat:nth-child(2) { background:#B9C8DC; }
.tb-stat:nth-child(3) { background:#F0CE7E; transform: rotate(1.5deg); }
.tb-stat-v { font-family:'Fredoka', sans-serif; font-size:1.75rem; font-weight:700; color: var(--ink); line-height:1.1; }
.tb-stat-l { font-size:0.8rem; color: var(--ink); font-weight:700; margin-top:2px; }
.tb-hero-logo { text-align:center; }
.tb-hero-logo img.tb-logo { width:min(210px, 100%); background: var(--kunyit); border:3px solid var(--ink); border-radius:50%;
                    padding:20px; box-shadow: 6px 6px 0 var(--ink); animation: goyang 5s ease-in-out infinite; }
.tb-hero-cap { display:inline-block; font-family:'Fredoka', sans-serif; font-weight:600; color: var(--ink);
               background: var(--kertas); border:2.5px solid var(--ink); border-radius:999px;
               padding:3px 14px; margin-top:16px; box-shadow: 2px 2px 0 var(--ink); }
@keyframes goyang { 0%, 100% { transform: rotate(-4deg); } 50% { transform: rotate(4deg); } }
@media (prefers-reduced-motion: reduce) { .tb-hero-logo img.tb-logo { animation: none; } }
@media (max-width: 900px) { .tb-hero { grid-template-columns: 1fr; } .tb-hero-logo { display:none; }
                            .tb-hero-stats { grid-template-columns: 1fr; } }

/* ---------- banner biasa ---------- */
.tb-banner { background: radial-gradient(rgba(255,255,255,0.28) 2px, transparent 2.6px) 0 0 / 18px 18px, #B84A30;
             border:3px solid var(--ink); border-radius:24px; padding:24px 28px; color:#FFFFFF;
             box-shadow: 6px 6px 0 var(--ink); }
.tb-banner-date { font-size:0.78rem; font-weight:800; letter-spacing:0.08em; color:#FFFFFF; text-transform:uppercase; }
.tb-banner-title { font-family:'Fredoka', sans-serif; font-size:1.6rem; font-weight:700; margin:8px 0 6px 0;
                   -webkit-text-stroke: 1px var(--ink); paint-order: stroke fill; text-shadow: 2px 2px 0 var(--ink); }
.tb-banner-sub { font-size:0.92rem; font-weight:700; }

/* ---------- langkah bernomor ---------- */
.tb-steps { display:grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap:16px; margin-bottom:6px; }
.tb-step { border:2.5px solid var(--ink); border-radius:18px; padding:14px 16px; box-shadow: 4px 4px 0 var(--ink); }
.tb-step:nth-child(5n+1) { background:#F2D2C2; }
.tb-step:nth-child(5n+2) { background:#D9E0EC; }
.tb-step:nth-child(5n+3) { background:#F5E2AE; }
.tb-step:nth-child(5n+4) { background:#E8D5CB; }
.tb-step:nth-child(5n+5) { background:#DDE5C8; }
.tb-step-num { width:34px; height:34px; border-radius:50%; background: var(--terakota); color:#FFFFFF;
               border:2.5px solid var(--ink); font-family:'Fredoka', sans-serif; font-weight:700;
               display:flex; align-items:center; justify-content:center; margin-bottom:8px; }
.tb-step-title { font-family:'Fredoka', sans-serif; font-weight:600; font-size:1.05rem; color: var(--ink); margin-bottom:4px; }
.tb-step-text { color:#4A3528; font-size:0.86rem; line-height:1.45; }

/* ---------- kartu angka ---------- */
.tb-grid { display:grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap:18px; margin-right:6px; }
.tb-card { background: var(--kertas); border:3px solid var(--ink); border-radius:22px; padding:16px 18px 16px 18px;
           box-shadow: 5px 5px 0 var(--ink); transition: transform .15s ease, box-shadow .15s ease; }
.tb-card:hover { transform: translate(-2px, -2px); box-shadow: 7px 7px 0 var(--ink); }
.tb-card:nth-child(4n+1) { background:#F2D2C2; }
.tb-card:nth-child(4n+2) { background:#DDE5C8; }
.tb-card:nth-child(4n+3) { background:#F5E2AE; }
.tb-card:nth-child(4n+4) { background:#E8D5CB; }
.tb-card-top { display:flex; justify-content:space-between; align-items:flex-start; }
.tb-card-label { color:#6E5A4C; font-size:0.86rem; font-weight:700; }
.tb-card-value { font-family:'Fredoka', sans-serif; font-size:2rem; font-weight:700; color: var(--ink); margin-top:2px; line-height:1.1; }
.tb-card-sub { color:#6E5A4C; font-size:0.8rem; font-weight:600; margin-top:4px; min-height:1.1rem; }
.tb-icon { width:46px; height:46px; border-radius:14px; display:flex; align-items:center; justify-content:center;
           border:2.5px solid var(--ink); box-shadow: 2px 2px 0 var(--ink); transform: rotate(6deg); }
.tb-track { height:12px; background:#F6E6C4; border:2px solid var(--ink); border-radius:99px; margin-top:12px; overflow:hidden; }
.tb-fill { height:100%; border-radius:99px;
           background-image: repeating-linear-gradient(-45deg, rgba(255,255,255,0.25) 0 6px, transparent 6px 12px) !important; }

/* ---------- daftar batang ---------- */
.tb-row { display:grid; grid-template-columns: 34% 1fr 64px; align-items:center; gap:12px; padding:5px 0; }
.tb-row-label { color: var(--ink); font-size:0.9rem; font-weight:700; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
.tb-row-val { text-align:right; font-weight:800; color: var(--ink); font-size:0.9rem; }

/* ---------- kartu Streamlit (container ber-key "card...") ---------- */
div[class*="st-key-card"] { background:#F5E2AE; border:3px solid var(--ink) !important; border-radius:24px;
                            padding: 20px 22px; box-shadow: 6px 6px 0 var(--ink); margin-right:6px; }
__WARNA_KARTU__
div[class*="st-key-card_hasil"] { box-shadow: 4px 4px 0 var(--ink); }
div[class*="st-key-card"] [data-baseweb="input"], div[class*="st-key-card"] [data-baseweb="base-input"],
div[class*="st-key-card"] [data-baseweb="input"] input, div[class*="st-key-card"] [data-baseweb="select"] > div {
    background: #FFFFFF !important;
}
.tb-card-title { font-family:'Fredoka', sans-serif; font-weight:700; font-size:1.25rem; color: var(--ink); }
.tb-card-title::before { content:""; display:inline-block; width:13px; height:13px; border-radius:50%;
                         background: var(--terakota); border:2px solid var(--ink); margin-right:9px; vertical-align:2px; }
.tb-card-caption { color:#6E5A4C; font-size:0.84rem; font-weight:600; margin-bottom:6px; }

/* ---------- kotak pilihan menu di Dashboard ---------- */
.tb-judul-bagian { font-family:'Fredoka', sans-serif; font-weight:700; font-size:1.45rem; color: var(--ink);
                   display:inline-block; background: var(--kunyit); border:3px solid var(--ink); border-radius:999px;
                   padding:4px 20px; box-shadow: 4px 4px 0 var(--ink); transform: rotate(-1.5deg); margin-bottom:4px; }
div[class*="st-key-card_aksi"] { transition: transform .15s ease, box-shadow .15s ease; }
div[class*="st-key-card_aksi"]:hover { transform: translate(-3px, -3px) rotate(-0.6deg); box-shadow: 9px 9px 0 var(--ink); }
.tb-aksi-ico { width:58px; height:58px; border-radius:50%; display:flex; align-items:center; justify-content:center;
               border:3px solid var(--ink); box-shadow: 3px 3px 0 var(--ink); transform: rotate(-8deg); margin-bottom:10px; }
.tb-aksi-t { font-family:'Fredoka', sans-serif; font-weight:700; font-size:1.2rem; color: var(--ink); line-height:1.2; }
.tb-aksi-d { color:#4A3528; font-size:0.88rem; font-weight:600; line-height:1.45; margin-top:4px; }
div[class*="st-key-card_cari_cepat"] [data-baseweb="input"] { border:2.5px solid var(--ink) !important; border-radius:16px; }

/* ---------- tombol ---------- */
[data-testid="stBaseButton-primary"] { border:2.5px solid var(--ink) !important; box-shadow: 4px 4px 0 var(--ink);
                                        transition: transform .08s ease, box-shadow .08s ease; }
[data-testid="stBaseButton-primary"] p { font-family:'Fredoka', sans-serif; font-weight:600; font-size:1.02rem; }
[data-testid="stBaseButton-secondary"] { background: var(--kertas); border:2.5px solid var(--ink) !important;
                                          box-shadow: 3px 3px 0 var(--ink); transition: transform .08s ease, box-shadow .08s ease; }
[data-testid="stBaseButton-primary"]:active, [data-testid="stBaseButton-secondary"]:active {
    transform: translate(3px, 3px); box-shadow: 0 0 0 var(--ink); }
/* tombol contoh query: pil putih bergaris */
div[class*="_examples"] button { border-radius:999px; min-height:34px; padding:2px 16px;
                                 background:#FFFFFF !important; border:2.5px solid var(--ink) !important;
                                 box-shadow: 2px 2px 0 var(--ink); }
div[class*="_examples"] button p { font-size:0.88rem; font-weight:700; color: var(--ink) !important; }
div[class*="_examples"] button:hover { background:#F3D9A0 !important; }
div[class*="_clear"] button { background:#FFFFFF !important; }
div[class*="_clear"] button p, div[class*="_clear"] button span { color: var(--terakota) !important; font-weight:700; }
div[class*="_clear"] button:disabled { opacity:0.55; }

/* ---------- expander dan metric ---------- */
[data-testid="stExpander"] details { background: var(--kertas); border:2.5px solid var(--ink) !important;
                                     border-radius:18px; box-shadow: 4px 4px 0 var(--ink); }
[data-testid="stExpander"] summary p { font-family:'Fredoka', sans-serif; font-weight:600; color: var(--ink); }
div[data-testid="stMetric"] { background:#F5E2AE; border:2.5px solid var(--ink); border-radius:18px;
                              padding:10px 16px; box-shadow: 4px 4px 0 var(--ink); }
/* metric yang berjajar diberi warna bergantian */
[data-testid="stElementContainer"]:nth-child(4n+1) div[data-testid="stMetric"] { background:#F2D2C2; }
[data-testid="stElementContainer"]:nth-child(4n+2) div[data-testid="stMetric"] { background:#DDE5C8; }
[data-testid="stElementContainer"]:nth-child(4n+3) div[data-testid="stMetric"] { background:#F5E2AE; }
[data-testid="stElementContainer"]:nth-child(4n+4) div[data-testid="stMetric"] { background:#E8D5CB; }
[data-testid="stColumn"]:nth-child(4n+1) div[data-testid="stMetric"] { background:#F2D2C2; }
[data-testid="stColumn"]:nth-child(4n+2) div[data-testid="stMetric"] { background:#DDE5C8; }
[data-testid="stColumn"]:nth-child(4n+3) div[data-testid="stMetric"] { background:#F5E2AE; }
[data-testid="stColumn"]:nth-child(4n+4) div[data-testid="stMetric"] { background:#E8D5CB; }
div[data-testid="stMetricValue"] > div { font-family:'Fredoka', sans-serif; font-size:1.6rem; font-weight:700; color: var(--ink); }

/* ---------- stiker budaya: di sekitar logo Dashboard dan parade di atas footer ---------- */
.tb-hero-logo { container-type: inline-size; }
.tb-rumpun { position: relative; width: 360px; height: 262px; margin: 0 auto; }
.tb-rumpun img.tb-logo { position: absolute; left: 75px; top: 16px; width: 210px; height: 210px; box-sizing: border-box; }
/* kolom agak sempit: logo dan stiker diperkecil bersama, jadi jaraknya tetap sama */
@container (max-width: 359px) and (min-width: 280px) {
    .tb-rumpun { transform: scale(0.78); transform-origin: top center;
                 margin: 0 0 -58px calc((100% - 360px) / 2); }
}
/* kolom terlalu sempit: stiker disembunyikan dan logo kembali biasa supaya tidak menabrak */
@container (max-width: 279px) {
    .tb-stk { display: none; }
    .tb-rumpun { width: auto; height: auto; }
    .tb-rumpun img.tb-logo { position: static; width: min(210px, 100%); height: auto; }
}
.tb-stk { position: absolute; z-index: 2; filter: drop-shadow(2.5px 2.5px 0 rgba(46,29,20,0.85));
          animation: bb-melayang var(--d, 6s) ease-in-out var(--t, 0s) infinite; }
.tb-stk.putar { animation: bb-putar var(--d, 24s) linear var(--t, 0s) infinite; }
.tb-stk.ayun { transform-origin: 50% 0; animation: bb-ayun var(--d, 4s) ease-in-out var(--t, 0s) infinite; }
.tb-parade { display: flex; justify-content: center; align-items: flex-end; flex-wrap: wrap; gap: 6px 26px;
             margin: 34px 6px 0 0; }
.tb-parade img { height: 44px; width: auto; filter: drop-shadow(2px 2px 0 rgba(46,29,20,0.85));
                 animation: bb-lompat 2.6s ease-in-out var(--t, 0s) infinite; }
@keyframes bb-melayang { 0%, 100% { transform: translateY(0) rotate(var(--r, 0deg)); }
                         50% { transform: translateY(-10px) rotate(calc(var(--r, 0deg) + 6deg)); } }
@keyframes bb-putar { to { transform: rotate(360deg); } }
@keyframes bb-ayun { 0%, 100% { transform: rotate(-9deg); } 50% { transform: rotate(9deg); } }
@keyframes bb-lompat { 0%, 60%, 100% { transform: translateY(0); } 30% { transform: translateY(-9px) rotate(-4deg); } }
@media (prefers-reduced-motion: reduce) { .tb-stk, .tb-parade img { animation: none !important; } }

/* ---------- footer ---------- */
.tb-foot { margin: 12px 6px 0 0; padding: 14px 18px; border-radius: 20px; text-align:center; font-size:0.82rem;
           font-weight:600; color:#FFFFFF; border:3px solid var(--ink); box-shadow: 5px 5px 0 var(--ink);
           background: url("__POLA_PUTIH__") 0 0 / 120px repeat, var(--toska); }
.tb-foot b { color:#F2C55C; }
</style>
"""

# warna pastel tiap kartu, supaya tidak sama dengan latar krem
PASTEL = {"butter": "#F5E2AE", "peach": "#F2D2C2", "mint": "#DDE5C8", "sky": "#D9E0EC",
          "lavender": "#E8D5CB", "rose": "#F0CFC6", "lime": "#E7E1BE"}
WARNA_KARTU = {
    # warna yang sudah tertulis di nama key
    "card_sky": "sky", "card_peach": "peach", "card_mint": "mint", "card_rose": "rose",
    "card_lavender": "lavender", "card_butter": "butter",
    # Dashboard
    "card_cari_cepat": "butter", "card_aksi_cari": "peach", "card_aksi_banding": "mint",
    "card_aksi_koleksi": "sky", "card_aksi_mirip": "lavender", "card_alur": "sky",
    "card_pilihan": "rose", "card_koleksi": "lime", "card_map": "peach", "card_jenis": "mint",
    # Dataset
    "card_bersih": "butter", "card_kategori": "mint", "card_panjang": "sky", "card_struktur": "peach",
    "card_jelajah": "lavender",
    # Query dan ground truth
    "card_jenis_q": "butter", "card_sumber_q": "mint", "card_daftar_q": "sky", "card_detail_q": "peach",
    # Model tersimpan
    "card_config": "butter", "card_file": "mint", "card_peta": "sky", "card_chunk_sebaran": "peach",
    "card_chunk_isi": "lavender", "card_coba_vektor": "rose",
    # Dokumen mirip, Cara kerja Hybrid, Analisis
    "card_mirip_pilih": "sky", "card_hasil": "lime",
    "card_rrf_rumus": "butter", "card_rrf_query": "sky", "card_rrf_tabel": "mint",
    "card_heat": "butter", "card_selisih": "mint", "card_contoh": "peach", "card_gagal": "rose",
}
# key yang berakhiran nomor atau nama lain dicocokkan dengan awalan, sisanya harus sama persis
AWALAN = {"card_sky", "card_peach", "card_mint", "card_rose", "card_lavender", "card_butter",
          "card_hasil", "card_contoh"}
CSS = (CSS.replace("__WARNA_KARTU__", "\n".join(
           (f'div[class*="st-key-{k}"]' if k in AWALAN else f"div.st-key-{k}") + f" {{ background:{PASTEL[w]}; }}"
           for k, w in WARNA_KARTU.items()))
       .replace("__POLA_PUTIH__", POLA_PUTIH).replace("__POLA__", POLA))

# Ikon garis (gaya Lucide), digambar dengan stroke coklat tua di atas kotak berwarna
ICONS = {
    "file": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M16 13H8"/><path d="M16 17H8"/>',
    "landmark": '<line x1="3" x2="21" y1="22" y2="22"/><line x1="6" x2="6" y1="18" y2="11"/><line x1="10" x2="10" y1="18" y2="11"/><line x1="14" x2="14" y1="18" y2="11"/><line x1="18" x2="18" y1="18" y2="11"/><polygon points="12 2 20 7 4 7"/>',
    "palette": '<circle cx="13.5" cy="6.5" r="1"/><circle cx="17.5" cy="10.5" r="1"/><circle cx="8.5" cy="7.5" r="1"/><circle cx="6.5" cy="12.5" r="1"/><path d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.9 0 1.6-.7 1.6-1.7 0-.4-.2-.8-.4-1.1-.3-.3-.4-.7-.4-1.1a1.6 1.6 0 0 1 1.7-1.7h2c3 0 5.5-2.5 5.5-5.5C22 6 17.5 2 12 2z"/>',
    "hash": '<line x1="4" x2="20" y1="9" y2="9"/><line x1="4" x2="20" y1="15" y2="15"/><line x1="10" x2="8" y1="3" y2="21"/><line x1="16" x2="14" y1="3" y2="21"/>',
    "layers": '<path d="m12.8 2.2a2 2 0 0 0-1.7 0L2.6 6.1a1 1 0 0 0 0 1.8l8.6 3.9a2 2 0 0 0 1.7 0l8.6-3.9a1 1 0 0 0 0-1.8Z"/><path d="m22 17.6-9.2 4.2a2 2 0 0 1-1.7 0L2 17.6"/><path d="m22 12.6-9.2 4.2a2 2 0 0 1-1.7 0L2 12.6"/>',
    "ruler": '<path d="M21.3 15.3a2.4 2.4 0 0 1 0 3.4l-2.6 2.6a2.4 2.4 0 0 1-3.4 0L2.7 8.7a2.4 2.4 0 0 1 0-3.4l2.6-2.6a2.4 2.4 0 0 1 3.4 0Z"/><path d="m14.5 12.5 2-2"/><path d="m11.5 9.5 2-2"/><path d="m8.5 6.5 2-2"/><path d="m17.5 15.5 2-2"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "award": '<circle cx="12" cy="8" r="6"/><path d="M15.5 12.9 17 22l-5-3-5 3 1.5-9.1"/>',
    "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
}

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus",
         "September", "Oktober", "November", "Desember"]


def tanggal_hari_ini():
    d = datetime.date.today()
    return f"{HARI[d.weekday()]}, {d.day} {BULAN[d.month - 1]} {d.year}"


def fmt_angka(x):
    return f"{x:,}".replace(",", ".")


def svg(name, color=TEKS, size=22):
    """Ikon sebagai <img> data URI (tag <svg> langsung dibuang oleh penyaring st.html)."""
    raw = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
           f'fill="none" stroke="{color}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
           f'{ICONS[name]}</svg>')
    b64 = base64.b64encode(raw.encode("utf-8")).decode("ascii")
    return f'<img src="data:image/svg+xml;base64,{b64}" width="{size}" height="{size}" alt="">'


# Gambar budaya untuk latar, gaya stiker: isi berwarna dan garis coklat tua
GARIS = 'stroke="#2E1D14" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"'
BUDAYA = {
    "gunungan": ("0 0 60 82",
        '<path d="M30 4C44 18 54 34 54 52C54 66 44 74 30 76C16 74 6 66 6 52C6 34 16 18 30 4Z" fill="#B84A30"/>'
        '<path d="M30 20V66M30 34l-9-6M30 34l9-6M30 46l-12-6M30 46l12-6M30 58l-8-4M30 58l8-4" fill="none"/>'
        '<rect x="20" y="64" width="20" height="9" rx="2" fill="#E9B949"/><path d="M30 76v5"/>'),
    "angklung": ("0 0 64 72",
        '<rect x="6" y="6" width="6" height="58" rx="2" fill="#C98B4E"/><rect x="52" y="6" width="6" height="58" rx="2" fill="#C98B4E"/>'
        '<rect x="6" y="8" width="52" height="6" rx="2" fill="#C98B4E"/><rect x="4" y="60" width="56" height="8" rx="3" fill="#8B5A3C"/>'
        '<rect x="17" y="24" width="11" height="34" rx="4" fill="#E9B949"/><rect x="35" y="16" width="11" height="42" rx="4" fill="#E9B949"/>'
        '<path d="M17 36h11M35 30h11M35 44h11" fill="none"/>'),
    "rumah": ("0 0 80 66",
        '<rect x="16" y="34" width="48" height="22" rx="2" fill="#B84A30"/>'
        '<path d="M4 12C16 30 28 30 40 24C52 30 64 30 76 12L68 36H12Z" fill="#8B5A3C"/>'
        '<rect x="34" y="40" width="12" height="16" rx="2" fill="#E9B949"/>'
        '<path d="M20 56v8M60 56v8M30 56v8M50 56v8M20 44h8M52 44h8" fill="none"/>'),
    "kawung": ("0 0 60 60",
        '<ellipse cx="30" cy="15" rx="9" ry="13" fill="#E9B949"/><ellipse cx="30" cy="45" rx="9" ry="13" fill="#E9B949"/>'
        '<ellipse cx="15" cy="30" rx="13" ry="9" fill="#3C6A9A"/><ellipse cx="45" cy="30" rx="13" ry="9" fill="#3C6A9A"/>'
        '<circle cx="30" cy="30" r="4.5" fill="#B84A30"/>'),
    "kipas": ("0 0 72 54",
        '<path d="M36 48L5 22A40 40 0 0 1 67 22Z" fill="#E39A86"/>'
        '<path d="M36 48L13 15M36 48L24 9M36 48V7M36 48L48 9M36 48L59 15" fill="none"/>'
        '<circle cx="36" cy="48" r="4.5" fill="#E9B949"/>'),
    "topeng": ("0 0 60 70",
        '<path d="M30 4C48 4 56 18 56 34C56 54 44 66 30 66C16 66 4 54 4 34C4 18 12 4 30 4Z" fill="#FFF8EA"/>'
        '<path d="M14 29Q20 22 26 29Q20 33 14 29ZM34 29Q40 22 46 29Q40 33 34 29Z" fill="#2E1D14"/>'
        '<path d="M12 20Q20 13 27 19M33 19Q40 13 48 20M22 48Q30 55 38 48" fill="none"/>'
        '<circle cx="16" cy="40" r="4" fill="#E39A86" stroke="none"/><circle cx="44" cy="40" r="4" fill="#E39A86" stroke="none"/>'
        '<path d="M30 8l4 5-4 5-4-5Z" fill="#B84A30"/>'),
    "layangan": ("0 0 60 84",
        '<path d="M30 4L54 30L30 60L6 30Z" fill="#3C6A9A"/><path d="M30 4V60M6 30H54" fill="none"/>'
        '<path d="M30 60Q22 68 32 72Q42 76 30 82" fill="none"/>'
        '<path d="M26 68l-5-3 1 6ZM34 76l5-3-1 6Z" fill="#B84A30"/>'),
    "gong": ("0 0 64 70",
        '<path d="M20 4H44" fill="none"/><path d="M26 4l6 10 6-10" fill="none"/>'
        '<circle cx="32" cy="40" r="26" fill="#E8A928"/><circle cx="32" cy="40" r="16" fill="none"/>'
        '<circle cx="32" cy="40" r="7" fill="#E9B949"/>'),
    "keris": ("0 0 30 92",
        '<path d="M11 26C9 18 10 10 15 4C20 10 21 18 19 26Z" fill="#8B5A3C"/>'
        '<path d="M10 31C16 37 4 45 10 53C16 61 6 69 15 89C24 69 14 61 20 53C26 45 14 37 20 31Z" fill="#CFC8BB"/>'
        '<rect x="5" y="26" width="20" height="6" rx="2" fill="#E9B949"/>'),
    "kamboja": ("0 0 60 60",
        "".join(f'<ellipse cx="30" cy="15" rx="8" ry="13" fill="#FFF8EA" transform="rotate({i * 72} 30 30)"/>'
                for i in range(5))
        + '<circle cx="30" cy="30" r="6.5" fill="#E9B949"/>'),
    "ketupat": ("0 0 60 66",
        '<path d="M30 12L52 36L30 60L8 36Z" fill="#7FA65A"/>'
        '<path d="M19 24L41 48M41 24L19 48M24 18L46 42M36 18L14 42" fill="none"/>'
        '<path d="M30 12Q26 3 18 5M30 12Q34 3 42 5" fill="none"/>'),
}

# Stiker yang mengelilingi logo di Dashboard
# Area logo berukuran tetap 360 x 262 px, logo 210 px di tengah (pusat 180, 121).
# Posisi dipilih supaya stiker tetap di luar lingkaran logo walau sedang bergerak.
# (gambar, kiri px, atas px, lebar px, kelas animasi, durasi s, jeda s, miring deg)
SEKITAR_LOGO = [
    ("topeng", 6, 0, 54, "", 6, 0, -10), ("kipas", 286, 0, 64, "", 7, -2, 12),
    ("angklung", 312, 112, 46, "ayun", 4, -1, 0), ("gong", 296, 214, 44, "ayun", 5, -2, 0),
    ("gunungan", 8, 104, 40, "", 6.5, -3, -6), ("kamboja", 30, 212, 34, "putar", 20, 0, 0),
]
PARADE = ["gunungan", "angklung", "topeng", "kawung", "kipas", "rumah", "gong", "keris",
          "layangan", "kamboja", "ketupat"]


def gambar_budaya(nama):
    kotak, isi = BUDAYA[nama]
    raw = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{kotak}" {GARIS}>{isi}</svg>'
    return "data:image/svg+xml;base64," + base64.b64encode(raw.encode("utf-8")).decode("ascii")


def inject_css():
    st.html(CSS)


def sidebar_brand():
    st.html(f"""
    <div class="sb-brand">
      <img src="{LOGO}" alt="Logo">
      <div><div class="sb-title">Pustaka<br>Budaya</div>
           <div class="sb-sub">Semantic dan Hybrid Search</div></div>
    </div>""")


def nav_aktif(nama):
    """Menu sidebar halaman yang sedang dibuka dibuat jadi stiker terakota."""
    st.html(f"""<style>
    .st-key-nav_{nama} a {{ background:#B84A30 !important; border:2.5px solid #2E1D14 !important;
                           box-shadow:3px 3px 0 #2E1D14; }}
    .st-key-nav_{nama} a * {{ color:#FFFFFF !important; font-weight:800; }}
    </style>""")


def sidebar_section(label):
    st.html(f'<div class="sb-section">{html.escape(label)}</div>')


def sidebar_footer(engines):
    cfg, bm25 = engines.config, engines.classical.bm25
    st.html(f'<div class="sb-foot"><b>{len(engines.df)}</b> dokumen · <b>{fmt_angka(cfg["jumlah_chunk"])}</b> chunk<br>'
            f'Model: {html.escape(cfg["model_name"].split("/")[-1])}<br>'
            f'BM25: k1 = {bm25.k1} · b = {bm25.b}<br>RRF: k = {engines.hybrid.k}<br>'
            f'Model disimpan {html.escape(cfg.get("disimpan", "-"))}</div>')


def page_header(title, subtitle):
    st.html(f"""
    <div class="tb-header">
      <div><div class="tb-title">{html.escape(title)}</div>
           <div class="tb-sub">{html.escape(subtitle)}</div></div>
      <div class="tb-chip">
        <img src="{LOGO}" alt="">
        <div><div class="tb-chip-name">Tugas 3 · Temu Kembali Informasi</div>
             <div class="tb-chip-date">{tanggal_hari_ini()}</div></div>
      </div>
    </div>""")


def hero(badge, title_html, text, stats):
    """Bagian pembuka Dashboard. title_html boleh berisi <em> untuk kata yang disorot.
    stats: list (nilai, keterangan)."""
    items = "".join(f'<div class="tb-stat"><div class="tb-stat-v">{html.escape(str(v))}</div>'
                    f'<div class="tb-stat-l">{html.escape(l)}</div></div>' for v, l in stats)
    stiker = "".join(
        f'<img class="tb-stk {k}" src="{gambar_budaya(n)}" alt="" width="{w}" '
        f'style="left:{x}px;top:{y}px;--d:{d}s;--t:{t}s;--r:{r}deg">'
        for n, x, y, w, k, d, t, r in SEKITAR_LOGO)
    st.html(f"""
    <div class="tb-hero">
      <div>
        <span class="tb-badge">{html.escape(badge)}</span>
        <div class="tb-hero-title">{title_html}</div>
        <div class="tb-hero-text">{html.escape(text)}</div>
        <div class="tb-hero-stats">{items}</div>
      </div>
      <div class="tb-hero-logo"><div class="tb-rumpun"><img class="tb-logo" src="{LOGO_BESAR}" alt="Logo Pustaka Budaya">{stiker}</div>
        <div><span class="tb-hero-cap">Kawung · motif batik Jawa</span></div></div>
    </div>""")


def page_footer():
    parade = "".join(f'<img src="{gambar_budaya(n)}" alt="" style="--t:{i * 0.18:.2f}s">'
                     for i, n in enumerate(PARADE))
    st.html(f'<div class="tb-parade">{parade}</div>'
            '<div class="tb-foot"><b>Pustaka Budaya</b> · Tugas 3 Temu Kembali Informasi · '
            'Informatika, Universitas Muhammadiyah Malang · 2026<br>'
            'Data artikel dari indonesiakaya.com</div>')


def banner(title, subtitle):
    st.html(f"""
    <div class="tb-banner">
      <div class="tb-banner-date">{tanggal_hari_ini()}</div>
      <div class="tb-banner-title">{html.escape(title)}</div>
      <div class="tb-banner-sub">{html.escape(subtitle)}</div>
    </div>""")


def kpi_cards(cards):
    """cards: list dict {label, value, sub, icon, color, pct (0-100)}."""
    items = []
    for c in cards:
        pct = max(0.0, min(100.0, float(c.get("pct", 0))))
        items.append(f"""
        <div class="tb-card">
          <div class="tb-card-top">
            <div><div class="tb-card-label">{html.escape(c['label'])}</div>
                 <div class="tb-card-value">{html.escape(str(c['value']))}</div></div>
            <div class="tb-icon" style="background:{c['color']}">{svg(c['icon'], "#FFFFFF")}</div>
          </div>
          <div class="tb-card-sub">{html.escape(c.get('sub', ''))}</div>
          <div class="tb-track"><div class="tb-fill" style="width:{pct:.1f}%;background-color:{c['color']}"></div></div>
        </div>""")
    st.html(f'<div class="tb-grid">{"".join(items)}</div>')


def aksi_tile(judul, teks, icon, warna):
    """Isi kotak pilihan menu di Dashboard: ikon bulat, judul, dan keterangan singkat."""
    st.html(f'<div class="tb-aksi-ico" style="background:{warna}">{svg(icon, "#FFFFFF", 28)}</div>'
            f'<div class="tb-aksi-t">{html.escape(judul)}</div>'
            f'<div class="tb-aksi-d">{html.escape(teks)}</div>')


def steps_row(steps):
    """steps: list (judul, keterangan). Kartu bernomor berjajar untuk menjelaskan alur."""
    items = "".join(
        f'<div class="tb-step"><div class="tb-step-num">{i}</div>'
        f'<div class="tb-step-title">{html.escape(t)}</div>'
        f'<div class="tb-step-text">{html.escape(d)}</div></div>'
        for i, (t, d) in enumerate(steps, 1))
    st.html(f'<div class="tb-steps">{items}</div>')


def transparent(chart):
    """Latar grafik dibuat transparan agar menyatu dengan warna kartu."""
    return (chart.configure(background="transparent", font="Nunito, Segoe UI, sans-serif")
            .configure_view(stroke=None)
            .configure_axis(labelColor=TEKS, titleColor=TEKS, labelFontWeight="bold", gridColor="#EBD9BC"))


def bar_chart(df, x, y, color=None, height=260, single_color=MAHONI):
    """Grafik batang (berkelompok jika ada `color`) dengan urutan sumbu x sesuai data."""
    enc = {"x": alt.X(f"{x}:N", sort=None, title=x, axis=alt.Axis(labelAngle=0)),
           "y": alt.Y(f"{y}:Q", title=y),
           "tooltip": [x, y] + ([color] if color else [])}
    if color:
        enc.update(color=alt.Color(f"{color}:N", legend=alt.Legend(orient="bottom", title=None)),
                   xOffset=f"{color}:N")
    mark = alt.Chart(df).mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5, stroke=TEKS, strokeWidth=1.5,
                                  **({} if color else {"color": single_color}))
    st.altair_chart(transparent(mark.encode(**enc).properties(height=height)), width="stretch")


def card_title(title, caption=""):
    st.html(f'<div class="tb-card-title">{html.escape(title)}</div>'
            + (f'<div class="tb-card-caption">{html.escape(caption)}</div>' if caption else ""))


def bar_list(rows, colors):
    """rows: list (label, nilai). Menampilkan daftar dengan batang horizontal."""
    top = max(v for _, v in rows) or 1
    out = []
    for i, (label, value) in enumerate(rows):
        color = colors[i % len(colors)]
        out.append(f"""
        <div class="tb-row">
          <div class="tb-row-label">{html.escape(str(label))}</div>
          <div class="tb-track" style="margin-top:0;height:12px">
            <div class="tb-fill" style="width:{100 * value / top:.1f}%;background-color:{color}"></div></div>
          <div class="tb-row-val">{fmt_angka(value)}</div>
        </div>""")
    st.html("".join(out))

"""
Komponen tampilan dashboard dengan tema budaya (coklat mahogany, hijau, emas).
Gambar latar dan logo diambil dari folder static/ (lihat .streamlit/config.toml).
"""

import base64
import datetime
import html

import altair as alt
import streamlit as st

MAHONI = "#7A2E1C"
HIJAU = "#2F6B45"
EMAS = "#C08A2E"
TERAKOTA = "#C2573A"
COKLAT = "#5A3A28"
DAUN = "#5E8F68"
TEKS = "#2B1A12"

# alamat file di folder static/ (relatif terhadap halaman)
BG_GELAP = "app/static/bg_gelap.jpg"
BG_TERANG = "app/static/bg_terang.jpg"
LOGO = "app/static/logo_kecil.png"
LOGO_BESAR = "app/static/logo.png"

CSS = """
<style>
/* ---------- area konten: latar batik warna pasir ---------- */
[data-testid="stAppViewContainer"] {
    background: url("__BG_TERANG__") center / cover fixed, #EAD8B6;
}
[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 4.2rem; }
h1, h2, h3 { color: #4A1A10; }

/* ---------- sidebar: mahogany gelap dengan motif ---------- */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(42,14,8,0.80) 0%, rgba(42,14,8,0.88) 60%, rgba(23,58,36,0.92) 100%),
                url("__BG_GELAP__") 20% center / cover;
}
section[data-testid="stSidebar"] > div { background: transparent; }
section[data-testid="stSidebar"] [data-testid="stPageLink"] a {
    border-radius: 10px; padding: 0.15rem 0.6rem; margin: 1px 0;
}
section[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover { background: rgba(232,204,138,0.16); }
.sb-brand { display:flex; align-items:center; gap:12px; padding: 4px 4px 14px 4px;
            border-bottom: 1px solid rgba(232,204,138,0.35); margin-bottom: 6px; }
.sb-brand img { width:52px; height:52px; flex-shrink:0; filter: drop-shadow(0 3px 6px rgba(0,0,0,0.35)); }
.sb-title { color:#FFF7E6; font-family:'Playfair Display', serif; font-weight:700; font-size:1.15rem; line-height:1.2; }
.sb-sub { color:#E8CC8A; font-size:0.76rem; }
.sb-section { color:#E8CC8A; font-size:0.68rem; font-weight:700; letter-spacing:0.12em;
              text-transform:uppercase; margin: 14px 0 2px 8px; opacity:0.9; }
.sb-foot { color:rgba(247,235,211,0.8); font-size:0.75rem; line-height:1.6;
           background: rgba(255,247,230,0.07); border:1px solid rgba(232,204,138,0.3);
           border-radius:12px; padding: 10px 12px; margin-top: 14px; }
.sb-foot b { color:#E8CC8A; font-weight:700; }

/* ---------- header halaman ---------- */
.tb-header { display:flex; justify-content:space-between; align-items:center; gap:16px;
             background: linear-gradient(100deg, rgba(58,20,12,0.94) 0%, rgba(74,26,16,0.86) 60%, rgba(23,58,36,0.90) 100%),
                         url("__BG_GELAP__") center / cover;
             border:1px solid rgba(201,163,90,0.45); border-radius:16px;
             padding:16px 22px; margin-bottom: 4px; box-shadow: 0 8px 22px rgba(58,20,12,0.25); }
.tb-title { font-family:'Playfair Display', serif; font-size:1.5rem; font-weight:700; color:#FFF7E6; line-height:1.25; }
.tb-sub { color:#EBDCC0; font-size:0.86rem; }
.tb-chip { display:flex; align-items:center; gap:10px; border:1px solid rgba(232,204,138,0.45); border-radius:999px;
           padding:5px 16px 5px 5px; background:rgba(255,247,230,0.08); white-space:nowrap; }
.tb-chip img { width:36px; height:36px; }
.tb-chip-name { font-weight:700; font-size:0.84rem; color:#FFF7E6; line-height:1.2; }
.tb-chip-date { font-size:0.74rem; color:#E8CC8A; }

/* ---------- hero di Dashboard ---------- */
.tb-hero { display:grid; grid-template-columns: 1.6fr 1fr; gap:24px; align-items:center;
           background: linear-gradient(90deg, rgba(42,14,8,0.55) 0%, rgba(42,14,8,0.05) 100%),
                       url("__BG_GELAP__") center / cover;
           border:1px solid rgba(201,163,90,0.5); border-radius:22px; padding:34px 38px;
           box-shadow: 0 14px 36px rgba(58,20,12,0.32); }
.tb-badge { display:inline-block; border:1px solid rgba(232,204,138,0.75); color:#E8CC8A; border-radius:999px;
            padding:5px 14px; font-size:0.7rem; font-weight:700; letter-spacing:0.14em; }
.tb-hero-title { font-family:'Playfair Display', serif; font-size:2.35rem; font-weight:800; line-height:1.15;
                 color:#FFF7E6; margin:16px 0 10px 0; }
.tb-hero-title em { font-style:normal; color:#E8CC8A; }
.tb-hero-text { color:#EBDCC0; font-size:0.95rem; line-height:1.6; max-width:600px; }
.tb-hero-stats { display:grid; grid-template-columns: repeat(3, 1fr); gap:12px; margin-top:22px; max-width:600px; }
.tb-stat { background: rgba(255,247,230,0.09); border:1px solid rgba(232,204,138,0.38); border-radius:14px;
           padding:12px 14px; backdrop-filter: blur(3px); }
.tb-stat-v { font-size:1.55rem; font-weight:800; color:#E8CC8A; line-height:1.1; }
.tb-stat-l { font-size:0.78rem; color:#EBDCC0; margin-top:2px; }
.tb-hero-logo { text-align:center; }
.tb-hero-logo img { width:min(240px, 100%); filter: drop-shadow(0 12px 24px rgba(0,0,0,0.45)); }
.tb-hero-cap { color:#E8CC8A; font-size:0.8rem; margin-top:10px; letter-spacing:0.04em; }
@media (max-width: 900px) { .tb-hero { grid-template-columns: 1fr; } .tb-hero-logo { display:none; } }

/* ---------- banner biasa ---------- */
.tb-banner { background: linear-gradient(110deg, rgba(74,26,16,0.92), rgba(23,58,36,0.88)), url("__BG_GELAP__") center / cover;
             border-radius:18px; padding:26px 28px; color:#FFF7E6; border:1px solid rgba(201,163,90,0.45);
             box-shadow: 0 8px 24px rgba(58,20,12,0.25); }
.tb-banner-date { font-size:0.75rem; font-weight:700; letter-spacing:0.08em; color:#E8CC8A; text-transform:uppercase; }
.tb-banner-title { font-family:'Playfair Display', serif; font-size:1.5rem; font-weight:700; margin:8px 0 6px 0; }
.tb-banner-sub { font-size:0.9rem; opacity:0.9; }

/* ---------- langkah bernomor (panduan) ---------- */
.tb-steps { display:grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap:14px; }
.tb-step { background:#F6ECDA; border:1px solid #E6D5B5; border-radius:14px; padding:14px 16px; }
.tb-step-num { width:28px; height:28px; border-radius:50%; background:#7A2E1C; color:#FFF7E6;
               font-weight:700; display:flex; align-items:center; justify-content:center; margin-bottom:8px; }
.tb-step-title { font-weight:700; color:#2B1A12; margin-bottom:4px; }
.tb-step-text { color:#5C4636; font-size:0.86rem; line-height:1.45; }

/* ---------- kartu angka ---------- */
.tb-grid { display:grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap:16px; }
.tb-card { background:#FBF5EA; border:1px solid #E2CFAB; border-radius:16px; padding:16px 18px 14px 18px;
           box-shadow: 0 4px 14px rgba(74,26,16,0.10); }
.tb-card-top { display:flex; justify-content:space-between; align-items:flex-start; }
.tb-card-label { color:#7A6655; font-size:0.84rem; }
.tb-card-value { font-size:1.7rem; font-weight:800; color:#2B1A12; margin-top:4px; line-height:1.15; }
.tb-card-sub { color:#7A6655; font-size:0.8rem; margin-top:4px; min-height:1.1rem; }
.tb-icon { width:40px; height:40px; border-radius:12px; display:flex; align-items:center; justify-content:center; }
.tb-track { height:5px; background:rgba(122,46,28,0.10); border-radius:99px; margin-top:12px; overflow:hidden; }
.tb-fill { height:100%; border-radius:99px; }

/* ---------- daftar batang ---------- */
.tb-row { display:grid; grid-template-columns: 34% 1fr 64px; align-items:center; gap:12px; padding:5px 0; }
.tb-row-label { color:#3D2A1E; font-size:0.88rem; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
.tb-row-val { text-align:right; font-weight:700; color:#2B1A12; font-size:0.88rem; }

/* ---------- kartu Streamlit (container ber-key "card...") dan metric ---------- */
/* semua kartu satu warna krem */
div[class*="st-key-card"] { background:#FBF5EA; border:1px solid #E2CFAB !important; border-radius:16px;
                            padding: 18px 20px; box-shadow: 0 6px 18px rgba(74,26,16,0.12); }
div[class*="st-key-card_hasil"] { background:#FFFBF4; }
/* kotak input di dalam kartu tetap terang */
div[class*="st-key-card"] [data-baseweb="input"], div[class*="st-key-card"] [data-baseweb="base-input"],
div[class*="st-key-card"] [data-baseweb="input"] input, div[class*="st-key-card"] [data-baseweb="select"] > div {
    background:#FFFDF8 !important;
}
/* tombol contoh query: pil krem polos */
div[class*="_examples"] button { border-radius:999px; min-height:32px; padding:2px 14px;
                                 background:#F3E7D0 !important; border:1px solid #E2CFAB !important; }
div[class*="_examples"] button p { font-size:0.86rem; font-weight:600; color:#5A2A1A !important; }
div[class*="_examples"] button:hover { background:#EADBBE !important; }
/* tombol Kosongkan */
div[class*="_clear"] button { background:#F3E7D0 !important; border:1px solid #E2CFAB !important; }
div[class*="_clear"] button p, div[class*="_clear"] button span { color:#7A2E1C !important; font-weight:600; }
div[class*="_clear"] button:disabled { opacity:0.55; }
[data-testid="stExpander"] details { background:#FBF5EA; border-radius:14px; }
[data-testid="stExpander"] summary p { font-weight:600; color:#5A2A1A; }
div[data-testid="stMetric"] { background:#FBF5EA; border:1px solid #E2CFAB; border-radius:14px; padding:10px 16px; }
div[data-testid="stMetricValue"] > div { font-size:1.55rem; font-weight:700; color:#2B1A12; }
.tb-card-title { font-family:'Playfair Display', serif; font-weight:700; font-size:1.12rem; color:#4A1A10; }
.tb-card-caption { color:#7A6655; font-size:0.8rem; margin-bottom:6px; }

/* ---------- footer ---------- */
.tb-foot { margin-top: 26px; padding: 14px 18px; border-radius: 14px; text-align:center; font-size:0.8rem;
           color:#EBDCC0; background: linear-gradient(90deg, rgba(58,20,12,0.92), rgba(23,58,36,0.9)),
           url("__BG_GELAP__") center / cover; }
.tb-foot b { color:#E8CC8A; }
</style>
""".replace("__BG_GELAP__", BG_GELAP).replace("__BG_TERANG__", BG_TERANG)

# Ikon garis (gaya Lucide), digambar dengan stroke putih di atas kotak berwarna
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


def svg(name, color="#FFFFFF", size=20):
    """Ikon sebagai <img> data URI (tag <svg> langsung dibuang oleh penyaring st.html)."""
    raw = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
           f'fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
           f'{ICONS[name]}</svg>')
    b64 = base64.b64encode(raw.encode("utf-8")).decode("ascii")
    return f'<img src="data:image/svg+xml;base64,{b64}" width="{size}" height="{size}" alt="">' 


def inject_css():
    st.html(CSS)


def sidebar_brand():
    st.html(f"""
    <div class="sb-brand">
      <img src="{LOGO}" alt="Logo">
      <div><div class="sb-title">Pustaka Budaya</div>
           <div class="sb-sub">Semantic dan Hybrid Search</div></div>
    </div>""")


def nav_aktif(nama):
    """Menu sidebar halaman yang sedang dibuka dibuat jadi pil krem."""
    st.html(f"""<style>
    .st-key-nav_{nama} a {{ background:#FBF5EA !important; box-shadow:0 3px 10px rgba(0,0,0,0.25); }}
    .st-key-nav_{nama} a * {{ color:#7A2E1C !important; font-weight:700; }}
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
    """Bagian pembuka Dashboard. title_html boleh berisi <em> untuk kata berwarna emas.
    stats: list (nilai, keterangan)."""
    items = "".join(f'<div class="tb-stat"><div class="tb-stat-v">{html.escape(str(v))}</div>'
                    f'<div class="tb-stat-l">{html.escape(l)}</div></div>' for v, l in stats)
    st.html(f"""
    <div class="tb-hero">
      <div>
        <span class="tb-badge">{html.escape(badge)}</span>
        <div class="tb-hero-title">{title_html}</div>
        <div class="tb-hero-text">{html.escape(text)}</div>
        <div class="tb-hero-stats">{items}</div>
      </div>
      <div class="tb-hero-logo"><img src="{LOGO_BESAR}" alt="Logo Pustaka Budaya">
        <div class="tb-hero-cap">Kawung · motif batik Jawa</div></div>
    </div>""")


def page_footer():
    st.html('<div class="tb-foot"><b>Pustaka Budaya</b> · Tugas 3 Temu Kembali Informasi · '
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
            <div class="tb-icon" style="background:{c['color']}">{svg(c['icon'])}</div>
          </div>
          <div class="tb-card-sub">{html.escape(c.get('sub', ''))}</div>
          <div class="tb-track"><div class="tb-fill" style="width:{pct:.1f}%;background:{c['color']}"></div></div>
        </div>""")
    st.html(f'<div class="tb-grid">{"".join(items)}</div>')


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
    return chart.configure(background="transparent").configure_view(stroke=None)


def bar_chart(df, x, y, color=None, height=260, single_color=MAHONI):
    """Grafik batang (berkelompok jika ada `color`) dengan urutan sumbu x sesuai data."""
    enc = {"x": alt.X(f"{x}:N", sort=None, title=x, axis=alt.Axis(labelAngle=0)),
           "y": alt.Y(f"{y}:Q", title=y),
           "tooltip": [x, y] + ([color] if color else [])}
    if color:
        enc.update(color=alt.Color(f"{color}:N", legend=alt.Legend(orient="bottom", title=None)),
                   xOffset=f"{color}:N")
    mark = alt.Chart(df).mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3,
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
          <div class="tb-track" style="margin-top:0;height:8px">
            <div class="tb-fill" style="width:{100 * value / top:.1f}%;background:{color}"></div></div>
          <div class="tb-row-val">{fmt_angka(value)}</div>
        </div>""")
    st.html("".join(out))

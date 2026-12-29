# Temu Kembali Informasi: Mesin Pencari Budaya Indonesia

Repository ini berisi Tugas 1 sampai Tugas 3 mata kuliah Temu Kembali Informasi. Ketiganya memakai koleksi yang sama, yaitu 516 artikel budaya Indonesia (tradisi dan kesenian) dari Indonesia Kaya.

| Tugas | Topik | Hasil | Lokasi |
|---|---|---|---|
| Tugas 1 | Crawling data | Notebook crawling dan dataset 516 artikel budaya | folder `tugas1/` |
| Tugas 2 | Mesin pencari klasik | TF-IDF + cosine, BM25, Boolean retrieval, CLI, dan dashboard | folder utama repository |
| Tugas 3 | Semantic Search dan Hybrid Search | Embedding e5-small, Hybrid RRF, evaluasi 26 query, dashboard Pustaka Budaya | folder `tugas3/` |

Aplikasi Tugas 2 dan Tugas 3 bisa dicoba langsung secara online:

| Aplikasi | Link |
|---|---|
| Tugas 2: Mesin Pencari Budaya | https://tugas2-mesin-pencari-budaya-tki.streamlit.app/ |
| Tugas 3: Pustaka Budaya | https://pustaka-budaya-tki.streamlit.app/ |

## Daftar isi

1. [Tugas 1: Crawling Data](#tugas-1-crawling-data)
2. [Tugas 2: Mesin Pencari Sederhana](#tugas-2-mesin-pencari-sederhana)
3. [Tugas 3: Semantic Search dan Hybrid Search](#tugas-3-semantic-search-dan-hybrid-search)
4. [Laporan](#laporan)

---

## Tugas 1: Crawling Data

Data diambil dari Indonesia Kaya (`https://indonesiakaya.com`), rubrik Pustaka Indonesia, kategori Tradisi dan Kesenian.

```
Seed URL (halaman kategori + paginasi) → Crawling (ekstraksi link artikel) → Ekstraksi dokumen → Cleaning → Dataset CSV
```

- robots.txt situs mengizinkan semua halaman di-crawl. Crawling tetap diberi jeda 1 detik per request dan retry kalau server sibuk.
- Dari setiap artikel diambil judul, URL kanonik, isi paragraf, tanggal update, dan kategori.
- Cleaning: merapikan spasi, membuang kalimat kredit (Sumber, Foto, Penulis), membuang dokumen yang terlalu pendek, dan menghapus duplikat.
- Hasil: 518 artikel mentah, menjadi 516 dokumen bersih (kesenian 339, tradisi 177), rata-rata sekitar 550 kata per dokumen.

Kolom dataset: `doc_id`, `title`, `url`, `content`, `crawl_date`, `kategori`, `tanggal_update`, `jumlah_kata`.

```
tugas1/
├── Crawling_Budaya_IndonesiaKaya.ipynb      notebook crawling dan cleaning
├── dataset_budaya_indonesiakaya_raw.csv     hasil crawling mentah (518 artikel)
└── dataset_budaya_indonesiakaya_ir.csv      hasil cleaning (516 dokumen)
```

Dataset bersih yang sama dipakai Tugas 2 dan Tugas 3 dengan nama `dataset_crawling_ir.csv`. Untuk menjalankan ulang, buka notebook lalu Run All. Library yang dipakai: requests, beautifulsoup4, pandas.

---

## Tugas 2: Mesin Pencari Sederhana

Mesin pencari berbasis classical Information Retrieval untuk koleksi 516 artikel hasil Tugas 1.

Metode ranking: **TF-IDF + Vector Space Model (cosine similarity)** dan **BM25** (k1 = 1,2; b = 0,75), ditambah Boolean retrieval sebagai pelengkap. Semua metode diimplementasikan sendiri dengan Python.

Link aplikasi online: https://tugas2-mesin-pencari-budaya-tki.streamlit.app/

Aplikasi di-deploy di Streamlit Community Cloud dengan main file `app.py` di folder utama. Kalau lama tidak dibuka, aplikasi akan tidur dan perlu dibangunkan dengan tombol "Yes, get this app back up".

### Alur sistem

```
Koleksi Dokumen → Prapemrosesan → Indexing → Query Processing → Retrieval → Scoring → Ranking → Top-k → Antarmuka
```

1. **Prapemrosesan**: case folding, normalisasi, tokenisasi, stopword removal, dan stemming Sastrawi (nama diri tidak di-stem).
2. **Indexing**: inverted index `term → {doc_id: TF}` (11.639 term dari 516 dokumen).
3. **Query processing**: query diproses dengan pipeline yang sama dengan dokumen.
4. **Retrieval**: dokumen kandidat diambil dari postings list term query.
5. **Scoring & ranking**: skor TF-IDF + cosine similarity atau BM25, diurutkan dari skor terbesar.
6. **Top-k**: ditampilkan dengan peringkat, judul, URL, skor, dan snippet.

### Ringkasan hasil evaluasi

Rata-rata 18 query uji (12 query umum + 6 query pendek & spesifik), dengan ground truth yang disusun manual:

| Metode | P@5 | R@5 | F1@5 | P@10 | R@10 | F1@10 |
|---|---|---|---|---|---|---|
| TF-IDF + Cosine | 0,800 | 0,585 | 0,619 | 0,633 | 0,794 | 0,653 |
| BM25 | 0,778 | 0,574 | 0,603 | 0,617 | 0,805 | 0,643 |

Kedua metode hampir setara pada koleksi ini. BM25 unggul ketika satu term langka diulang-ulang oleh dokumen yang
tidak relevan, sedangkan TF-IDF + cosine unggul ketika dokumen relevan tidak memuat semua term query. Analisis
lengkap ada di notebook dan laporan; nilai per query tersimpan di `evaluation/hasil_evaluasi.csv`.

### Struktur folder

```
Tugas_Temu-Kembali-Informasi/
├── data/
│   ├── dataset_crawling_ir.csv        # dataset hasil Tugas 1 (516 dokumen)
│   └── dataset_preprocessed.csv       # dataset setelah prapemrosesan
├── index/
│   ├── inverted_index.json            # inverted index: term -> {doc_id: tf}
│   └── stem_cache.json                # cache hasil stemming Sastrawi
├── src/
│   ├── preprocessing.py               # case folding, normalisasi, tokenisasi, stopword, stemming
│   ├── indexing.py                    # inverted index, TF, DF
│   ├── boolean_retrieval.py           # AND / OR / NOT
│   ├── tfidf_retrieval.py             # TF-IDF, VSM, cosine similarity
│   ├── bm25.py                        # BM25
│   ├── search_engine.py               # mesin pencari + antarmuka baris perintah
│   ├── evaluation.py                  # Precision@k, Recall@k, F1@k
│   ├── app_utils.py                   # fungsi bersama untuk dashboard Streamlit
│   └── ui.py                          # komponen tampilan (header, banner, kartu, ikon)
├── evaluation/
│   ├── queries.csv                    # 18 query uji + ground truth + kriteria relevansi
│   ├── hasil_evaluasi.csv             # nilai P/R/F1 setiap query dan metode
│   └── hasil_eksperimen1.csv          # Top-10 dan skor setiap query (Eksperimen 1)
├── Tugas2_Mesin_Pencari.ipynb         # notebook: penjelasan, perhitungan, eksperimen, analisis
├── app.py                             # dashboard web (Streamlit) + menu navigasi sidebar
├── app_pages/                         # halaman dashboard (beranda, cari, bandingkan, evaluasi, ...)
├── .streamlit/config.toml             # tema warna dashboard
├── tugas3/                            # Tugas 3 (lihat bagian Tugas 3)
├── requirements.txt
└── README.md
```

### Instalasi

Membutuhkan **Python 3.9 atau lebih baru** (diuji pada Python 3.10 dan 3.11). Untuk cara clone, dibutuhkan juga
[Git](https://git-scm.com/downloads).

**Cara 1, clone dari GitHub**

```bash
git clone https://github.com/Marcelasetiawan/Tugas_Temu-Kembali-Informasi.git
cd Tugas_Temu-Kembali-Informasi
python -m pip install -r requirements.txt
```

**Cara 2, dari file ZIP**

1. Di halaman GitHub repository, klik **Code → Download ZIP** (atau gunakan file ZIP hasil pengumpulan tugas).
2. Ekstrak file ZIP, lalu buka terminal di folder hasil ekstrak.
3. Pasang library:
   ```bash
   python -m pip install -r requirements.txt
   ```

**(Opsional) Memakai virtual environment**

Agar library project tidak bercampur dengan library Python lain di komputer:

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS / Linux
python -m pip install -r requirements.txt
```

Jika di komputer terdapat lebih dari satu versi Python, selalu pakai `python -m pip ...` (bukan `pip ...` saja)
agar library terpasang di Python yang sama dengan yang menjalankan program.

### Cara menjalankan

Semua perintah Tugas 2 dijalankan dari **folder project**, yaitu `Tugas_Temu-Kembali-Informasi` (hasil clone) atau
folder hasil ekstrak ZIP. Folder yang benar adalah folder yang berisi `app.py`, `README.md`, dan folder `src`.

Mesin pencari memiliki **dua antarmuka yang sama-sama bisa dipakai**. Keduanya memakai mesin pencari, data, dan
metode ranking yang sama; bedanya hanya pada tampilan.

| Antarmuka | Perintah | Tampil di | Cocok untuk |
|---|---|---|---|
| Baris perintah (CLI) | `python -m src.search_engine` | Terminal | Mencoba pencarian dengan cepat, hasil berupa tabel teks |
| Dashboard web | `streamlit run app.py` | Browser (`http://localhost:8501`) | Pencarian dengan tampilan grafis, perbandingan metode, inverted index, evaluasi |

Jika perintah `streamlit` tidak dikenali, jalankan dashboard dengan `python -m streamlit run app.py`.
Selain itu, notebook `Tugas2_Mesin_Pencari.ipynb` berisi penjelasan dan perhitungan setiap tahap.

#### 1. Notebook (penjelasan lengkap setiap tahap)

```bash
jupyter notebook Tugas2_Mesin_Pencari.ipynb
```

Atau buka di VS Code, pilih kernel Python yang sudah terpasang paket di atas, lalu **Run All**.
Notebook menampilkan contoh prapemrosesan, inverted index, perhitungan TF-IDF/cosine/BM25, tiga eksperimen wajib, evaluasi, dan analisis.

#### 2. Mesin pencari versi baris perintah (CLI)

```bash
python -m src.search_engine
```

Perintah harus memakai `-m src.search_engine` (bukan `python src/search_engine.py`) karena file ini
mengimpor modul lain di folder `src`.

Saat program siap, tampil daftar contoh query beserta penjelasannya. Di kolom **Masukkan query**:

| Ketik | Hasil |
|---|---|
| Nomor `1` sampai `6` | Langsung mencari query contoh tersebut |
| Kata kunci sendiri, misalnya `rumah adat` | Mencari sesuai yang diketik |
| `contoh` | Menampilkan daftar contoh lagi |
| `keluar` (atau Ctrl+C) | Menutup program |

Setelah itu pilih metode ranking (`1` = BM25, `2` = TF-IDF + Cosine; Enter = BM25) dan jumlah hasil Top-k
(Enter = 10). Hasil ditampilkan sebagai tabel ringkasan (nomor, Doc ID, judul, skor), lalu detail setiap
dokumen (judul, skor, URL, dan snippet). Jika tidak ada dokumen yang cocok, program menampilkan pesan.

```
 Top-3 dokumen (diurutkan dari skor tertinggi)
┌─────┬────────┬──────────────────────────────────────────┬──────────┐
│  No │ Doc ID │ Judul                                    │     Skor │
├─────┼────────┼──────────────────────────────────────────┼──────────┤
│   1 │ D323   │ Tari Topeng Tua, Refleksi Lelaki Bali... │   7.4966 │
│   2 │ D271   │ Tari Topeng, Permainan Watak Penuh Makna │   7.4594 │
│   3 │ D322   │ Topeng Bali, Beragam Karakter dalam...   │   7.3831 │
└─────┴────────┴──────────────────────────────────────────┴──────────┘
```

#### 3. Mesin pencari versi web (dashboard Streamlit)

Versi online bisa langsung dibuka di https://tugas2-mesin-pencari-budaya-tki.streamlit.app/ tanpa instalasi. Untuk menjalankan di komputer sendiri:

```bash
streamlit run app.py
```

Tunggu sampai muncul `Local URL: http://localhost:8501`. Browser biasanya terbuka otomatis; jika tidak, buka
alamat tersebut secara manual. Untuk menghentikan dashboard, tekan **Ctrl+C** di terminal. Menu di sidebar kiri:

| Menu | Isi |
|---|---|
| Dashboard | Banner sambutan, kartu angka berikon, grafik donat kategori, 10 term DF tertinggi, sebaran panjang dokumen, rata-rata evaluasi |
| Panduan pemakaian | Cara kerja sistem dalam 4 langkah, contoh proses query langkah demi langkah, kegunaan setiap menu, arti istilah (TF, DF, IDF, BM25, P@k, R@k, F1) |
| Cari dokumen | Input query, pilihan metode (BM25 / TF-IDF + cosine), Top-k, contoh query yang bisa diklik, hasil berupa kartu (peringkat, judul, URL, skor, snippet) |
| Bandingkan metode | Hasil TF-IDF dan BM25 berdampingan, jumlah dokumen yang sama, tabel perubahan peringkat |
| Boolean retrieval | Query AND / OR / NOT beserta langkah pemrosesannya |
| Inverted index | DF, IDF, dan postings list (dengan TF) sebuah term |
| Evaluasi | Kartu P/R/F1, grafik per query, tabel evaluasi, detail Top-10 dengan tanda dokumen relevan |
| Koleksi dokumen | Tabel seluruh dokumen dengan filter kategori dan judul |
| Tentang sistem | Alur sistem dan rumus |

Query bisa langsung diisi lewat alamat, misalnya `http://localhost:8501/cari?q=tari+topeng`.

Setiap halaman memiliki kotak **"Cara memakai halaman ini"** di bawah judul yang menjelaskan cara memakai dan membaca isinya.

#### 4. Menjalankan di Google Colab

**Cara A, clone dari GitHub** (paling mudah). Jalankan di sel Colab:

```python
!git clone https://github.com/Marcelasetiawan/Tugas_Temu-Kembali-Informasi.git
%cd Tugas_Temu-Kembali-Informasi
!pip install -q -r requirements.txt
```

**Cara B, upload ZIP.** Upload file ZIP project ke panel **Files**, lalu jalankan:

```python
!unzip -q nama_file.zip -d project
%cd project
!pip install -q -r requirements.txt
```

Sesuaikan `nama_file.zip`, dan jika setelah diekstrak `app.py` berada di dalam subfolder, tambahkan `%cd`
ke subfolder tersebut.

Setelah itu, mesin pencari bisa dicoba langsung di sel Colab:

```python
from src.search_engine import SearchEngine, print_result

engine = SearchEngine()
print_result(engine.search("tari topeng", method="bm25", top_k=5))     # BM25
print_result(engine.search("tari topeng", method="tfidf", top_k=5))    # TF-IDF + cosine
```

**Menjalankan notebook lengkap di Colab:**

1. Buka **File → Open notebook → GitHub**, masukkan `Marcelasetiawan/Tugas_Temu-Kembali-Informasi`, lalu pilih
   `Tugas2_Mesin_Pencari.ipynb`.
2. Pilih **Runtime → Run all**. Sel persiapan Colab di awal notebook otomatis meng-clone repository dan memasang
   library, karena notebook membutuhkan modul di folder `src`.

Dashboard Streamlit paling mudah dijalankan di komputer lokal (Cara menjalankan nomor 3), karena Colab tidak
menyediakan alamat `localhost` yang bisa dibuka langsung di browser.

### Contoh query

| Query | Keterangan |
|---|---|
| `ritual pemakaman suku toraja` | Rambu Solo, makam tebing Lemo/Londa, Passiliran, Ma'nene |
| `alat musik bambu dari sunda` | Calung dan angklung |
| `kain tenun tradisional` | Tenun Ternate, Maluku, Baduy, Sambas, Gringsing |
| `tari topeng` | Tari Topeng Tua, Tari Topeng (permainan watak), Topeng Bali |
| `angklung` | Query pendek dan spesifik |
| `smartphone android` | Contoh query yang tidak menemukan dokumen |

Contoh Boolean retrieval (halaman **Boolean retrieval** di dashboard, notebook, atau `engine.boolean.search(...)`):
`toraja AND (ritual OR makam)`, `wayang AND (kulit OR golek)`, `senjata AND dayak AND NOT tari`.

### Jika terjadi error

| Pesan | Penyebab dan solusi |
|---|---|
| `No module named 'src'` | Perintah tidak dijalankan dari folder project (folder yang berisi `app.py` dan `src`), atau file dijalankan langsung (`python src/search_engine.py` / tombol ▶ VS Code). Masuk ke folder project lalu pakai `python -m src.search_engine`. |
| `'streamlit' is not recognized ...` | Folder Scripts Python tidak ada di PATH. Jalankan dashboard dengan `python -m streamlit run app.py`. |
| `'git' is not recognized ...` | Git belum terpasang. Pasang dari https://git-scm.com/downloads, atau gunakan Cara 2 (Download ZIP). |
| `No module named 'pandas'` / `'Sastrawi'` | Perintah `python` memanggil versi Python yang belum dipasangi paket. Jalankan `python -m pip install -r requirements.txt` dengan Python yang sama, atau tulis jalur lengkap Python yang sudah berisi paket. |
| `'src.search_engine' is not recognized ...` | Bagian depan perintah tertinggal. Ketik lengkap `python -m src.search_engine`. |
| `Port 8501 is already in use` | Dashboard masih berjalan di terminal lain. Hentikan dengan Ctrl+C di terminal tersebut. |

### Catatan

- **Prapemrosesan pertama kali** tanpa `index/stem_cache.json` membutuhkan ±10 menit karena stemming Sastrawi lambat (±35 ms per kata). Dengan cache, seluruh sistem siap dalam beberapa detik.
- Nama diri (nama daerah, suku) tidak di-stem karena Sastrawi salah memotongnya (*bali → bal*, *maluku → malu*). Beberapa kesalahan stemming lain dikoreksi di `STEM_OVERRIDES` (*menikah → nikah*).
- Rumus TF-IDF dan BM25 mengikuti materi kuliah: TF = frekuensi mentah, IDF = log10(N/df), IDF BM25 = ln(1 + (N − df + 0,5)/(df + 0,5)).

---

## Tugas 3: Semantic Search dan Hybrid Search

Lanjutan Tugas 2. Selain BM25, pencarian sekarang memakai embedding dari model `intfloat/multilingual-e5-small`, lalu peringkat keduanya digabung dengan Reciprocal Rank Fusion (RRF). Semua file Tugas 3 ada di folder `tugas3/`. Aplikasinya bernama Pustaka Budaya.

Link aplikasi online: https://pustaka-budaya-tki.streamlit.app/

Aplikasi di-deploy di Streamlit Community Cloud. Kalau lama tidak dibuka, aplikasi akan tidur dan perlu dibangunkan dengan tombol "Yes, get this app back up". Pembukaan pertama juga agak lama karena model embedding diunduh dulu.

![Dashboard Tugas 3](tugas3/docs/gambar/dashboard.jpg)

### Cara kerja singkat

```mermaid
flowchart LR
    A[Dataset<br/>516 artikel] --> B[Chunking<br/>100 kata, overlap 20]
    B --> C[Embedding<br/>multilingual-e5-small]
    C --> D[(model_tersimpan/<br/>3.697 vektor)]
    A --> E[Prapemrosesan<br/>Sastrawi]
    E --> F[(Inverted index<br/>BM25)]
    Q[Query] --> G[Embedding query]
    G --> H[Cosine similarity<br/>peringkat Semantic]
    D --> H
    Q --> I[BM25<br/>peringkat kata]
    F --> I
    H --> J[RRF k = 60]
    I --> J
    J --> K[Top-k dokumen]
```

Tahap indexing dijalankan sekali di notebook, lalu hasilnya disimpan ke `tugas3/model_tersimpan/`. Aplikasi hanya memuat folder itu, jadi embedding dokumen tidak dihitung ulang. Saat ada query, peringkat BM25 dan peringkat Semantic digabung dengan RRF.

### Hasil utama

Evaluasi memakai 26 query uji (12 umum, 6 pendek spesifik, 8 parafrase) dengan ground truth yang dinilai manual.

| Metode | P@5 | P@10 | R@10 | MRR | MAP |
|---|---|---|---|---|---|
| TF-IDF | 0.677 | 0.550 | 0.734 | 0.824 | 0.727 |
| BM25 | 0.723 | 0.562 | 0.799 | 0.964 | 0.823 |
| Semantic MiniLM | 0.569 | 0.419 | 0.604 | 0.816 | 0.541 |
| Semantic E5 tanpa chunking | 0.785 | 0.565 | 0.827 | 0.981 | 0.867 |
| Semantic E5 (chunk) | 0.769 | 0.554 | 0.818 | 0.955 | 0.833 |
| Hybrid (RRF) | 0.769 | 0.596 | 0.850 | 0.974 | 0.891 |

MAP per jenis query:

| Jenis | BM25 | Semantic | Hybrid (RRF) |
|---|---|---|---|
| umum | 0.799 | 0.867 | 0.895 |
| pendek spesifik | 0.994 | 0.925 | 1.000 |
| parafrase | 0.729 | 0.711 | 0.804 |

Hybrid mendapat MAP tertinggi (0.891). BM25 kuat untuk query yang kata-katanya sama persis dengan dokumen, Semantic membantu untuk query parafrase, dan gabungan keduanya paling stabil di semua jenis query. Angka lengkap ada di folder `tugas3/evaluation/`.

### Isi aplikasi per menu

Semua angka di aplikasi dibaca dari `model_tersimpan/`, dataset, dan folder `evaluation/`, tidak ditulis langsung di kode. Menu dikelompokkan di sidebar: Data, Model, Pencarian, Analisis, dan Info.

#### 1. Dashboard

Halaman pembuka yang ditulis dari sisi pengguna. Ada kotak cari langsung (query dibawa ke halaman Cari dokumen dengan metode Hybrid), contoh query yang bisa diklik, pintasan ke menu utama, alur pencarian dengan bahasa sederhana, artikel pilihan yang berganti setiap hari, jumlah artikel per kategori, grafik MAP tiap metode, dan tips memilih metode per jenis query. Angka teknis (jumlah chunk, dimensi vektor, model, parameter BM25 dan RRF) ada di bagian "Untuk yang penasaran: detail teknis".

Tampilannya memakai warna batik sogan (coklat soga, merah bata, emas, nila) dengan pola kawung di latar. Logo dikelilingi gambar budaya yang bergerak pelan (topeng, kipas, angklung, gong, gunungan, kamboja), dan di atas footer setiap halaman ada barisan gambar budaya kecil.

![Dashboard](tugas3/docs/gambar/dashboard.jpg)

#### 2. Dataset

Struktur kolom data, hasil pembersihan (dokumen awal dan setelah dibersihkan), sebaran kategori, histogram jumlah kata, dan daftar dokumen. Dokumen bisa dicari lewat judul, disaring per kategori, lalu dibaca isinya.

![Dataset](tugas3/docs/gambar/dataset.jpg)

#### 3. Query dan ground truth

Daftar 26 query uji beserta jenisnya, kriteria relevansi, dan sumber ground truth. Pilih satu query untuk melihat dokumen yang dianggap relevan.

![Query dan ground truth](tugas3/docs/gambar/query_uji.jpg)

#### 4. Model tersimpan

Isi `config.json`, daftar file di `model_tersimpan/` beserta ukurannya, peta embedding dokumen (PCA 2 dimensi), sebaran jumlah chunk per dokumen, dan penampil chunk. Di bagian bawah ada uji coba: ketik teks, lalu lihat vektor 384 dimensinya dan 5 chunk yang paling mirip.

![Model tersimpan](tugas3/docs/gambar/model.jpg)

#### 5. Dokumen mirip

Pilih satu dokumen, lalu sistem menampilkan dokumen lain yang vektornya paling dekat (cosine similarity). Hasil yang kategorinya sama diberi tanda.

![Dokumen mirip](tugas3/docs/gambar/mirip.jpg)

#### 6. Cari dokumen

Halaman utama prototipe. Ketik query bebas atau klik contoh query, pilih metode (Semantic, Hybrid, atau BM25), dan atur jumlah hasil. Setiap hasil menampilkan judul, skor, kategori, dan potongan teks dengan kata query ditebalkan.

Contoh dengan Semantic. Query "pertunjukan dengan topeng kepala harimau berhias bulu merak" tidak menyebut kata "reog", tapi hasil teratasnya tetap artikel tentang Reog Ponorogo.

![Cari dokumen dengan Semantic](tugas3/docs/gambar/cari_semantic.jpg)

Contoh dengan Hybrid (RRF) untuk query "upacara pernikahan adat". Setiap hasil menunjukkan peringkatnya di BM25 dan di Semantic. Misalnya D136 ada di peringkat 14 pada BM25 tetapi peringkat 1 pada Semantic, sehingga tetap masuk 3 besar.

![Cari dokumen dengan Hybrid](tugas3/docs/gambar/cari_hybrid.jpg)

#### 7. Bandingkan metode

Satu query dijalankan dengan BM25, Semantic, dan Hybrid secara berdampingan. Kalau memilih query uji, hasil yang relevan diberi tanda dan nilai P@5 tiap metode langsung terlihat. Pada contoh Q9 "upacara pernikahan adat", BM25 mendapat P@5 0.00, Semantic 0.60, dan Hybrid 0.40.

![Bandingkan metode](tugas3/docs/gambar/bandingkan.jpg)

#### 8. Cara kerja Hybrid

Rumus RRF dan perhitungannya untuk setiap dokumen: peringkat dan nilai dari BM25, peringkat dan nilai dari Semantic, lalu skor gabungannya. Contoh baris pertama, D135: 1/(60+1) + 1/(60+9) = 0.01639 + 0.01449 = 0.03089.

![Cara kerja Hybrid](tugas3/docs/gambar/rrf.jpg)

#### 9. Evaluasi

Tabel metrik semua metode (P@5, R@5, P@10, R@10, MRR, MAP), grafik perbandingan, MAP per jenis query, dan nilai per query.

![Evaluasi](tugas3/docs/gambar/evaluasi.jpg)

#### 10. Analisis per query

Peta nilai AP setiap query untuk tiap metode, grafik selisih AP antara dua metode yang dipilih, contoh query yang paling diuntungkan oleh masing-masing metode, dan daftar query yang masih sulit untuk semua metode.

![Analisis per query](tugas3/docs/gambar/analisis.jpg)

#### 11. Tentang sistem

Ringkasan model, parameter BM25 dan RRF, cara chunking, sumber bobot model, versi library, dan batasan sistem.

![Tentang sistem](tugas3/docs/gambar/tentang.jpg)

### Struktur folder Tugas 3

```
tugas3/
├── app.py                       aplikasi Streamlit (daftar menu)
├── app_pages/                   satu file untuk tiap menu
├── src/                         kode program
│   ├── preprocessing.py         pembersihan data dan Sastrawi (dari Tugas 2)
│   ├── indexing.py, bm25.py, tfidf_retrieval.py   inverted index, BM25, TF-IDF (dari Tugas 2)
│   ├── classical.py             pembungkus TF-IDF dan BM25 untuk Tugas 3
│   ├── semantic.py              chunking, embedding, simpan dan muat model
│   ├── hybrid.py                Reciprocal Rank Fusion
│   ├── metrics.py               P@k, R@k, MRR, AP
│   └── app_utils.py, ui.py      fungsi bantu dan tampilan aplikasi
├── data/dataset_crawling_ir.csv 516 artikel hasil crawling Tugas 1
├── evaluation/                  query uji, ground truth, dan hasil evaluasi
├── model_tersimpan/             model dan embedding yang dipakai aplikasi
├── index/                       cache stemming dan embedding (dibuat otomatis)
├── static/                      gambar latar batik dan logo
├── docs/gambar/                 screenshot untuk README ini
├── Tugas3_Hybrid_Search.ipynb   notebook utama
└── requirements.txt
```

Di GitHub, folder `model_tersimpan/` hanya berisi `config.json`, `embeddings.npy`, dan `chunks.csv`. Folder `model/` besarnya 449 MB sehingga tidak ikut diunggah (batas GitHub 100 MB per file). Kalau folder itu tidak ada, bobot model diunduh dari Hugging Face sesuai nama di `config.json`. Bobotnya sama karena model tidak dilatih ulang, dan embedding dokumen tetap dibaca dari `embeddings.npy`.

### Menjalankan Tugas 3

Semua perintah Tugas 3 dijalankan dari folder `tugas3`, dengan Python 3.11.

```bash
cd tugas3
python -m pip install -r requirements.txt
```

**Notebook.** Buka `Tugas3_Hybrid_Search.ipynb`, pilih kernel, lalu Run All. Pertama kali jalan akan mengunduh model embedding. Di bagian 9.1 notebook menyimpan model dan embedding ke `model_tersimpan/`.

**Aplikasi di komputer sendiri.** Pastikan `model_tersimpan/` sudah ada (dari notebook atau dari repository ini), lalu jalankan:

```bash
streamlit run app.py
```

Browser akan terbuka di http://localhost:8501.

**Deploy ke Streamlit Community Cloud.** Versi online sudah jalan di https://pustaka-budaya-tki.streamlit.app/ dengan langkah berikut:

1. Buka https://share.streamlit.io dan masuk dengan akun GitHub yang punya akses ke repository ini.
2. Pilih Create app, lalu isi repository, branch `main`, dan main file path `tugas3/app.py`.
3. Di Advanced settings pilih Python 3.11.
4. Klik Deploy. Pemasangan library dan unduhan model pertama kali memakan waktu beberapa menit.

### Model dan parameter

- Embedding: `intfloat/multilingual-e5-small` (384 dimensi, awalan "query: " dan "passage: ")
- Pembanding: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (dari notebook contoh praktikum)
- Chunking: 100 kata per chunk, overlap 20 kata, judul ditempel di depan tiap chunk
- BM25: k1 = 1.2, b = 0.75
- Hybrid: RRF dengan k = 60, kedalaman 100 dokumen

---

## Laporan

Laporan tugas tidak disimpan di repository ini. Laporan setiap tugas dapat dibuka di folder Google Drive berikut.

| Tugas | Topik | Folder laporan |
|---|---|---|
| Tugas 1 | Crawling data | [Google Drive Tugas 1](https://drive.google.com/drive/folders/1jBH6Sn9g0GGQ_3Y_67_vnGlX_CaED2Sr?usp=drive_link) |
| Tugas 2 | Mesin pencari klasik | [Google Drive Tugas 2](https://drive.google.com/drive/folders/1KnzWFO6t6YHtm4tQXvh1xnTfb2JxUNp-?usp=drive_link) |
| Tugas 3 | Semantic Search dan Hybrid Search | [Google Drive Tugas 3](https://drive.google.com/drive/folders/1UIUYQn_7clK4qkjQ9jvtyc8LuuYfUSxg?usp=sharing) |

# Tugas 3 Temu Kembali Informasi

Semantic Search dan Hybrid Search untuk koleksi artikel budaya Indonesia (lanjutan Tugas 1 dan 2). Aplikasinya bernama Pustaka Budaya.

![Dashboard](docs/gambar/dashboard.jpg)

## Daftar isi

1. [Cara kerja singkat](#1-cara-kerja-singkat)
2. [Hasil utama](#2-hasil-utama)
3. [Isi aplikasi per menu](#3-isi-aplikasi-per-menu)
4. [Struktur folder](#4-struktur-folder)
5. [Menjalankan notebook](#5-menjalankan-notebook)
6. [Menjalankan aplikasi di komputer sendiri](#6-menjalankan-aplikasi-di-komputer-sendiri)
7. [Deploy ke Streamlit Community Cloud](#7-deploy-ke-streamlit-community-cloud)
8. [Model dan parameter](#8-model-dan-parameter)

## 1. Cara kerja singkat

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

Tahap indexing dijalankan sekali di notebook, lalu hasilnya disimpan ke `model_tersimpan/`. Aplikasi hanya memuat folder itu, jadi embedding dokumen tidak dihitung ulang. Saat ada query, peringkat BM25 dan peringkat Semantic digabung dengan Reciprocal Rank Fusion (RRF).

## 2. Hasil utama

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

Hybrid mendapat MAP tertinggi (0.891). BM25 kuat untuk query yang kata-katanya sama persis dengan dokumen, Semantic membantu untuk query parafrase, dan gabungan keduanya paling stabil di semua jenis query. Angka lengkap ada di folder `evaluation/`.

## 3. Isi aplikasi per menu

Semua angka di aplikasi dibaca dari `model_tersimpan/`, dataset, dan folder `evaluation/`, tidak ditulis langsung di kode. Menu dikelompokkan di sidebar: Data, Model, Pencarian, Analisis, dan Info.

### 3.1 Dashboard

Ringkasan koleksi: jumlah dokumen per kategori, jumlah chunk, dimensi vektor, dan jumlah query uji. Ada juga model yang sedang dipakai (dibaca dari `config.json`), alur pencarian, grafik MAP tiap metode dengan metode terbaik ditandai hijau, dan metode terbaik per jenis query.

![Dashboard](docs/gambar/dashboard.jpg)

### 3.2 Dataset

Struktur kolom data, hasil pembersihan (dokumen awal dan setelah dibersihkan), sebaran kategori, histogram jumlah kata, dan daftar dokumen. Dokumen bisa dicari lewat judul, disaring per kategori, lalu dibaca isinya.

![Dataset](docs/gambar/dataset.jpg)

### 3.3 Query dan ground truth

Daftar 26 query uji beserta jenisnya, kriteria relevansi, dan sumber ground truth. Pilih satu query untuk melihat dokumen yang dianggap relevan.

![Query dan ground truth](docs/gambar/query_uji.jpg)

### 3.4 Model tersimpan

Isi `config.json`, daftar file di `model_tersimpan/` beserta ukurannya, peta embedding dokumen (PCA 2 dimensi), sebaran jumlah chunk per dokumen, dan penampil chunk. Di bagian bawah ada uji coba: ketik teks, lalu lihat vektor 384 dimensinya dan 5 chunk yang paling mirip.

![Model tersimpan](docs/gambar/model.jpg)

### 3.5 Dokumen mirip

Pilih satu dokumen, lalu sistem menampilkan dokumen lain yang vektornya paling dekat (cosine similarity). Hasil yang kategorinya sama diberi tanda.

![Dokumen mirip](docs/gambar/mirip.jpg)

### 3.6 Cari dokumen

Halaman utama prototipe. Ketik query bebas atau klik contoh query, pilih metode (Semantic, Hybrid, atau BM25), dan atur jumlah hasil. Setiap hasil menampilkan judul, skor, kategori, dan potongan teks dengan kata query ditebalkan.

Contoh dengan Semantic. Query "pertunjukan dengan topeng kepala harimau berhias bulu merak" tidak menyebut kata "reog", tapi hasil teratasnya tetap artikel tentang Reog Ponorogo.

![Cari dokumen dengan Semantic](docs/gambar/cari_semantic.jpg)

Contoh dengan Hybrid (RRF) untuk query "upacara pernikahan adat". Setiap hasil menunjukkan peringkatnya di BM25 dan di Semantic. Misalnya D136 ada di peringkat 14 pada BM25 tetapi peringkat 1 pada Semantic, sehingga tetap masuk 3 besar.

![Cari dokumen dengan Hybrid](docs/gambar/cari_hybrid.jpg)

### 3.7 Bandingkan metode

Satu query dijalankan dengan BM25, Semantic, dan Hybrid secara berdampingan. Kalau memilih query uji, hasil yang relevan diberi tanda dan nilai P@5 tiap metode langsung terlihat. Pada contoh Q9 "upacara pernikahan adat", BM25 mendapat P@5 0.00, Semantic 0.60, dan Hybrid 0.40.

![Bandingkan metode](docs/gambar/bandingkan.jpg)

### 3.8 Cara kerja Hybrid

Rumus RRF dan perhitungannya untuk setiap dokumen: peringkat dan nilai dari BM25, peringkat dan nilai dari Semantic, lalu skor gabungannya. Contoh baris pertama, D135: 1/(60+1) + 1/(60+9) = 0.01639 + 0.01449 = 0.03089.

![Cara kerja Hybrid](docs/gambar/rrf.jpg)

### 3.9 Evaluasi

Tabel metrik semua metode (P@5, R@5, P@10, R@10, MRR, MAP), grafik perbandingan, MAP per jenis query, dan nilai per query.

![Evaluasi](docs/gambar/evaluasi.jpg)

### 3.10 Analisis per query

Peta nilai AP setiap query untuk tiap metode, grafik selisih AP antara dua metode yang dipilih, contoh query yang paling diuntungkan oleh masing-masing metode, dan daftar query yang masih sulit untuk semua metode.

![Analisis per query](docs/gambar/analisis.jpg)

### 3.11 Tentang sistem

Ringkasan model, parameter BM25 dan RRF, cara chunking, sumber bobot model, versi library, dan batasan sistem.

![Tentang sistem](docs/gambar/tentang.jpg)

## 4. Struktur folder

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

## 5. Menjalankan notebook

1. Buka folder `Tugas 3` di VS Code.
2. Pasang library dengan `pip install -r requirements.txt` (Python 3.11).
3. Buka `Tugas3_Hybrid_Search.ipynb`, pilih kernel, lalu Run All. Pertama kali jalan akan mengunduh model embedding. Di bagian 9.1 notebook menyimpan model dan embedding ke `model_tersimpan/`.

## 6. Menjalankan aplikasi di komputer sendiri

Pastikan `model_tersimpan/` sudah ada (dari notebook atau dari repository ini), lalu buka terminal di folder `Tugas 3`:

```
.venv\Scripts\activate
streamlit run app.py
```

Browser akan terbuka di http://localhost:8501.

## 7. Deploy ke Streamlit Community Cloud

1. Buka https://share.streamlit.io dan masuk dengan akun GitHub yang punya akses ke repository ini.
2. Pilih Create app, lalu isi repository, branch `main`, dan main file path `tugas3/app.py`.
3. Di Advanced settings pilih Python 3.11.
4. Klik Deploy. Pemasangan library dan unduhan model pertama kali memakan waktu beberapa menit.

## 8. Model dan parameter

- Embedding: `intfloat/multilingual-e5-small` (384 dimensi, awalan "query: " dan "passage: ")
- Pembanding: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (dari notebook contoh praktikum)
- Chunking: 100 kata per chunk, overlap 20 kata, judul ditempel di depan tiap chunk
- BM25: k1 = 1.2, b = 0.75
- Hybrid: RRF dengan k = 60, kedalaman 100 dokumen
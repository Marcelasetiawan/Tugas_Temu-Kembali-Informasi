# Tugas 3 Temu Kembali Informasi

Semantic Search dan Hybrid Search untuk koleksi artikel budaya Indonesia (lanjutan Tugas 1 dan 2).

## Isi folder

- `Tugas3_Hybrid_Search.ipynb`: notebook utama (dataset, TF-IDF, BM25, Semantic Search, Hybrid Search, evaluasi, analisis, dan fungsi `cari()`)
- `Tugas3_RAG_Gemini.ipynb`: percobaan RAG pakai Gemini versi gratis
- `src/`: kode program. `semantic.py`, `hybrid.py`, `metrics.py`, dan `classical.py` dibuat untuk Tugas 3, sisanya dari Tugas 2
- `data/dataset_crawling_ir.csv`: 516 artikel hasil crawling Tugas 1
- `evaluation/queries.csv`: 26 query dan dokumen relevannya (18 dari Tugas 2, 8 query parafrase tambahan)
- `evaluation/`: hasil evaluasi dan grafik
- `index/`: simpanan embedding dan hasil stemming, dibuat otomatis (di GitHub hanya `stem_cache.json`)
- `model_tersimpan/`: model dan embedding yang disimpan notebook untuk dipakai aplikasi Streamlit. Di GitHub hanya ada `config.json`, `embeddings.npy`, dan `chunks.csv`, karena folder `model/` besarnya 449 MB (batas GitHub 100 MB per file)
- `static/`: gambar latar batik dan logo aplikasi (file .svg adalah sumber gambarnya)

## Cara menjalankan

1. Buka folder `Tugas 3` di VS Code.
2. Pilih kernel `.venv` (library sudah terpasang di situ). Kalau pakai Python lain, install dulu dengan `pip install -r requirements.txt`.
3. Buka `Tugas3_Hybrid_Search.ipynb` lalu Run All. Pertama kali jalan akan mengunduh model embedding dulu.
4. Untuk RAG, buat API key gratis di https://aistudio.google.com (Get API key), lalu jalankan `Tugas3_RAG_Gemini.ipynb` dan tempel key-nya waktu diminta. Key jangan ditulis di dalam notebook.

## Prototipe (Streamlit)

Jalankan notebook utama dulu minimal sekali. Di bagian 9.1 notebook menyimpan model dan embedding ke folder `model_tersimpan/` (isi: `model/`, `embeddings.npy`, `chunks.csv`, `config.json`, sekitar 500 MB). Aplikasi memuat dari folder itu, jadi tidak menghitung embedding lagi dan tidak perlu internet untuk modelnya. Setelah itu buka terminal di folder `Tugas 3`:

```
.venv\Scripts\activate
streamlit run app.py
```

Browser akan terbuka di http://localhost:8501. Menu yang ada:

- Dashboard: ringkasan koleksi, model yang dipakai, dan hasil evaluasi (semua angka dibaca dari `model_tersimpan/` dan `evaluation/`)
- Dataset: struktur data, hasil pembersihan, dan daftar dokumen
- Query dan ground truth: query uji, kriteria, dan dokumen relevan
- Model tersimpan: isi `config.json`, file model, chunk, peta embedding, dan uji teks menjadi vektor
- Dokumen mirip: dokumen yang vektornya paling dekat dengan dokumen pilihan
- Cari dokumen: prototipe utama, query bebas dengan metode Semantic, Hybrid, atau BM25
- Bandingkan metode: hasil BM25, Semantic, dan Hybrid berdampingan, bisa pakai query uji
- Cara kerja Hybrid: hitungan RRF untuk setiap dokumen
- Tanya jawab (RAG): jawaban dari Gemini, perlu API key yang diketik di halaman itu
- Evaluasi: tabel dan grafik metrik
- Analisis per query: query yang hasilnya paling berbeda antar metode
- Tentang sistem: model, parameter, versi library

File aplikasinya `app.py`, `app_pages/`, `src/app_utils.py`, `src/ui.py`, dan `src/rag.py`.

Kalau folder `model_tersimpan/model/` tidak ada (misalnya setelah clone dari GitHub), aplikasi mengunduh bobot model dari Hugging Face sesuai nama di `config.json`. Bobotnya sama karena model tidak dilatih ulang, dan embedding dokumen tetap dibaca dari `embeddings.npy`.

## Deploy ke Streamlit Community Cloud

1. Buka https://share.streamlit.io dan masuk dengan akun GitHub yang punya akses ke repository ini.
2. Pilih Create app, lalu isi repository, branch `main`, dan main file path `tugas3/app.py`.
3. Di Advanced settings pilih Python 3.11.
4. Klik Deploy. Pemasangan library dan unduhan model pertama kali memakan waktu beberapa menit.

API key Gemini tidak disimpan di repository. Halaman Tanya jawab meminta key diketik oleh pengguna.

## Model yang dipakai

- Embedding: `intfloat/multilingual-e5-small`
- Pembanding: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (dari notebook contoh praktikum)
- RAG: Gemini `gemini-3.5-flash-lite` lewat library `google-genai`

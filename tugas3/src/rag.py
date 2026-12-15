"""
Bagian RAG (Gemini) yang dipakai di aplikasi Streamlit.
Isinya sama dengan notebook Tugas3_RAG_Gemini.ipynb, cuma dipindah ke file
supaya bisa dipanggil dari halaman Tanya jawab.
"""

import hashlib
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE_PATH = ROOT / "index" / "rag_cache.json"

GEMINI_MODEL = "gemini-3.5-flash-lite"   # model yang bisa dipakai gratis
TOP_K_KONTEKS = 4
MAKS_KATA_PER_DOKUMEN = 700
JAWABAN_TIDAK_DITEMUKAN = "Maaf, informasi tersebut tidak ditemukan dalam koleksi dokumen."

# teksnya dibuat sama persis dengan di notebook supaya cache jawabannya bisa dipakai bersama
SYSTEM_INSTRUCTION = f'''Anda adalah asisten tanya jawab tentang budaya Indonesia.
Jawab pertanyaan HANYA berdasarkan dokumen pada bagian KONTEKS.
Aturan:
- Gunakan bahasa Indonesia yang jelas, 1-3 paragraf singkat.
- Setiap fakta yang Anda tulis harus berasal dari konteks; sebutkan sumbernya dengan label dokumen, misalnya [D25].
- Jangan menambahkan pengetahuan dari luar konteks.
- Jika konteks tidak memuat jawaban, jawab persis: "{JAWABAN_TIDAK_DITEMUKAN}"'''


def susun_konteks(docs, hasil):
    # docs = dataframe dengan index doc_id
    bagian = []
    for r in hasil:
        d = docs.loc[r["doc_id"]]
        isi = " ".join(str(d["content"]).split()[:MAKS_KATA_PER_DOKUMEN])
        bagian.append(f"[{r['doc_id']}] Judul: {d['title']}\n{isi}")
    return "\n\n".join(bagian)


def susun_prompt(pertanyaan, konteks):
    return f"KONTEKS:\n{konteks}\n\nPERTANYAAN: {pertanyaan}\n\nJAWABAN:"


def kunci_cache(prompt, model=GEMINI_MODEL):
    return hashlib.md5(f"{model}|{SYSTEM_INSTRUCTION}|{prompt}".encode("utf-8")).hexdigest()


def baca_cache():
    if CACHE_PATH.exists():
        return json.loads(CACHE_PATH.read_text(encoding="utf-8"))
    return {}


def simpan_cache(kunci, jawaban):
    cache = baca_cache()
    cache[kunci] = jawaban
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")


def panggil_gemini(api_key, prompt, model=GEMINI_MODEL, maks_coba=3, saat_menunggu=None):
    """Kirim prompt ke Gemini. Kalau kena batas pemakaian (429), tunggu lalu coba lagi."""
    from google import genai

    client = genai.Client(api_key=api_key)
    for percobaan in range(1, maks_coba + 1):
        try:
            interaction = client.interactions.create(
                model=model,
                input=prompt,
                system_instruction=SYSTEM_INSTRUCTION,
                generation_config={"max_output_tokens": 800},
            )
            return interaction.output_text
        except Exception as e:
            status = getattr(e, "status_code", None) or getattr(e, "code", None)
            if status in (400, 401, 403) and "API key" in str(e):
                raise RuntimeError("API key Gemini tidak valid. Periksa lagi key-nya.") from e
            kena_batas = status == 429 or "RESOURCE_EXHAUSTED" in str(e)
            if kena_batas and percobaan < maks_coba:
                tunggu = 20 * percobaan
                if saat_menunggu:
                    saat_menunggu(tunggu)
                time.sleep(tunggu)
                continue
            raise

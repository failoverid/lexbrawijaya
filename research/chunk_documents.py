"""
Script Chunking Dokumen Peraturan Rektor UB untuk Pipeline RAG / IR

Menghasilkan 2 varian dataset chunk:
1. corpus_chunks_structure.jsonl (Hierarchical Legal Chunking: berbasis Bab & Pasal)
   -> Sangat optimal untuk Hybrid RAG (B3 - B6) dan Contextual Retrieval.
2. corpus_chunks_naive.jsonl (Fixed-size Sliding Window: 600 karakter + overlap 100)
   -> Sesuai syarat tugas untuk Baseline B2 (Naive RAG).

Persyaratan: pip install PyMuPDF tqdm
Jalankan: python chunk_documents.py
"""
import csv
import json
import os
import re
from tqdm import tqdm
import fitz  # PyMuPDF

PDF_DIR = os.path.join("drive", "Dokumen IR")
MANIFEST_FILE = "manifest.csv"
OUT_STRUCTURE = "corpus_chunks_structure.jsonl"
OUT_NAIVE = "corpus_chunks_naive.jsonl"

# Konfigurasi Naive Chunking (Baseline B2)
NAIVE_CHUNK_SIZE = 600
NAIVE_CHUNK_OVERLAP = 100
MAX_BLOCK_CHARS = 3000  # batas chunk "Lainnya" (dokumen tanpa Pasal)


def clean_text(raw_text):
    """Membersihkan spasi ganda, karakter aneh, dan baris kosong berlebih."""
    lines = [line.strip() for line in raw_text.splitlines()]
    cleaned = []
    for line in lines:
        if not line:
            if cleaned and cleaned[-1] != "":
                cleaned.append("")
            continue
        cleaned.append(line)
    return "\n".join(cleaned)


def extract_text_from_pdf(pdf_path):
    """Mengekstrak teks per halaman dari file PDF."""
    if not os.path.exists(pdf_path):
        return ""
    try:
        doc = fitz.open(pdf_path)
        full_text = ""
        for page in doc:
            full_text += page.get_text() + "\n"
        if not full_text.strip():  # PDF scan: pakai hasil ocr_scans.py bila ada
            ocr = os.path.join("ocr_txt", os.path.basename(pdf_path) + ".txt")
            if os.path.exists(ocr):
                full_text = open(ocr, encoding="utf-8").read()
        return clean_text(full_text)
    except Exception as e:
        print(f"[!] Gagal membaca {pdf_path}: {e}")
        return ""


def chunk_by_structure(full_text, meta):
    """
    Hierarchical Legal Chunking:
    Memisahkan Pembukaan (Konsideran), Bab, dan Pasal.
    Menyematkan Contextual Header di setiap chunk agar retrieval akurat.
    """
    chunks = []
    pid = meta.get("product_id", "0")
    title = meta.get("title", "Peraturan Rektor")
    no_thn = f"No. {meta.get('number', '')} Th. {meta.get('year', '')}"

    # 1. Pisahkan Pembukaan (Preamble) sebelum kata MEMUTUSKAN / Menetapkan
    m_memutuskan = re.search(r"\bMEMUTUSKAN\s*:\s*\n*(?:Menetapkan\s*:\s*)?", full_text, re.I)
    if m_memutuskan:
        preamble = full_text[:m_memutuskan.start()].strip()
        body = full_text[m_memutuskan.end():].strip()
    else:
        preamble = ""
        body = full_text.strip()

    if preamble:
        header = f"[{title} {no_thn} - Pembukaan & Konsideran]"
        chunks.append({
            "chunk_id": f"PR_{pid}_preamble",
            "doc_id": pid,
            "title": title,
            "number": meta.get("number", ""),
            "year": meta.get("year", ""),
            "section": "Pembukaan",
            "bab": "",
            "pasal": "",
            "content": preamble,
            "text": f"{header}\n{preamble}"
        })

    # 2. Tokenisasi berdasarkan kemunculan BAB, Pasal, atau LAMPIRAN
    token_pattern = re.compile(r"(?=(?:^|\n)(?:BAB\s+[IVXLCDM]+|Pasal\s+(?:\d+|(?-i:[IVXLCDM]+))\b|LAMPIRAN))", re.I)
    blocks = [b.strip() for b in token_pattern.split(body) if b.strip()]

    current_bab = "Ketentuan Umum"
    chunk_seq = 1

    for b in blocks:
        # Cek jika blok memuat deklarasi BAB
        m_bab = re.match(r"^BAB\s+([IVXLCDM]+)\s*\n+([^\n]+)", b, re.I)
        if m_bab:
            current_bab = f"BAB {m_bab.group(1)} {m_bab.group(2).strip()}"
            rem = b[m_bab.end():].strip()
            if not rem:
                continue
            b = rem

        m_pasal = re.match(r"^(?i:pasal)\s+(\d+|(?-i:[IVXLCDM]+))\b", b)
        if m_pasal:
            pasal_num = m_pasal.group(1)
            pasal_name = f"Pasal {pasal_num}"
            chunk_id = f"PR_{pid}_pasal_{pasal_num}"
            header = f"[{title} {no_thn} - {current_bab} - {pasal_name}]"
            chunks.append({
                "chunk_id": chunk_id,
                "doc_id": pid,
                "title": title,
                "number": meta.get("number", ""),
                "year": meta.get("year", ""),
                "section": "Pasal",
                "bab": current_bab,
                "pasal": pasal_name,
                "content": b,
                "text": f"{header}\n{b}"
            })
        elif b.startswith("LAMPIRAN") or "LAMPIRAN" in b[:50]:
            chunk_id = f"PR_{pid}_lampiran_{chunk_seq:02d}"
            header = f"[{title} {no_thn} - Lampiran]"
            chunks.append({
                "chunk_id": chunk_id,
                "doc_id": pid,
                "title": title,
                "number": meta.get("number", ""),
                "year": meta.get("year", ""),
                "section": "Lampiran",
                "bab": current_bab,
                "pasal": "",
                "content": b,
                "text": f"{header}\n{b}"
            })
            chunk_seq += 1
        else:
            if len(b) > 40:
                chunk_id = f"PR_{pid}_c{chunk_seq:03d}"
                header = f"[{title} {no_thn} - {current_bab}]"
                chunks.append({
                    "chunk_id": chunk_id,
                    "doc_id": pid,
                    "title": title,
                    "number": meta.get("number", ""),
                    "year": meta.get("year", ""),
                    "section": "Lainnya",
                    "bab": current_bab,
                    "pasal": "",
                    "content": b,
                    "text": f"{header}\n{b}"
                })
                chunk_seq += 1

    seen = {}
    for c in chunks:
        n = seen.get(c["chunk_id"], 0)
        seen[c["chunk_id"]] = n + 1
        if n:
            c["chunk_id"] += f"_dup{n}"
    return chunks


def chunk_by_naive(full_text, meta, chunk_size=NAIVE_CHUNK_SIZE, overlap=NAIVE_CHUNK_OVERLAP):
    """
    Fixed-size Sliding Window Chunking:
    Memotong teks murni berdasarkan panjang karakter dengan overlap tertentu (Baseline B2).
    """
    chunks = []
    pid = meta.get("product_id", "0")
    title = meta.get("title", "Peraturan Rektor")
    text = full_text.strip()
    if not text:
        return []

    step = chunk_size - overlap
    seq = 1
    for start in range(0, len(text), step):
        chunk_str = text[start:start + chunk_size].strip()
        if not chunk_str:
            continue
        chunks.append({
            "chunk_id": f"PR_{pid}_naive_{seq:04d}",
            "doc_id": pid,
            "title": title,
            "number": meta.get("number", ""),
            "year": meta.get("year", ""),
            "char_start": start,
            "char_end": start + len(chunk_str),
            "text": chunk_str
        })
        seq += 1

    return chunks


def main():
    if not os.path.exists(MANIFEST_FILE):
        print(f"[!] File manifest '{MANIFEST_FILE}' tidak ditemukan!")
        return

    # 1. Baca data dari manifest.csv
    records = []
    with open(MANIFEST_FILE, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            records.append(r)

    print(f"[*] Ditemukan {len(records)} dokumen di {MANIFEST_FILE}.")
    print("[*] Memulai ekstraksi teks dan chunking...")

    f_struct = open(OUT_STRUCTURE, "w", encoding="utf-8")
    f_naive = open(OUT_NAIVE, "w", encoding="utf-8")

    total_struct_chunks = 0
    total_naive_chunks = 0
    success_docs = 0
    skipped = []

    for meta in tqdm(records, desc="Processing PDFs"):
        pdf_file = meta.get("file")
        if not pdf_file or meta.get("duplicate_of"):
            continue
        pdf_path = os.path.join(PDF_DIR, pdf_file)
        if not os.path.exists(pdf_path):
            continue

        raw_text = extract_text_from_pdf(pdf_path)
        if not raw_text:
            skipped.append(pdf_file)
            continue

        success_docs += 1

        # Varian 1: Structure-aware (Legal / Pasal)
        struct_chunks = chunk_by_structure(raw_text, meta)
        extra = {k: meta.get(k, "") for k in ("status", "effective_date", "amends", "revoked_by")}
        for c in struct_chunks:
            c.update(extra)
            f_struct.write(json.dumps(c, ensure_ascii=False) + "\n")
        total_struct_chunks += len(struct_chunks)

        # Varian 2: Naive Fixed-size (Baseline B2)
        naive_chunks = chunk_by_naive(raw_text, meta)
        for c in naive_chunks:
            c.update(extra)
            f_naive.write(json.dumps(c, ensure_ascii=False) + "\n")
        total_naive_chunks += len(naive_chunks)

    f_struct.close()
    f_naive.close()

    print("\n" + "=" * 60)
    print(f"[OK] Chunking Selesai untuk {success_docs} dokumen!")
    print(f"[OK] 1. Legal / Pasal Chunks : {OUT_STRUCTURE} ({total_struct_chunks} chunks)")
    print(f"[OK] 2. Naive Baseline Chunks: {OUT_NAIVE} ({total_naive_chunks} chunks)")
    print("=" * 60)


if __name__ == "__main__":
    main()

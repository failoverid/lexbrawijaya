# Pustaka Hukum AI

UI tanya-jawab + knowledge management untuk use case A (Academic Policy
Intelligence) — TBP Frontier LLM Research & Engineering.

## Menjalankan

### Frontend
```
npm install
npm run dev        # http://localhost:5173, pakai data mock lokal (src/data)
```
Untuk memanggil FastAPI sungguhan alih-alih mock:
```
cp .env.example .env.local   # isi VITE_USE_MOCK=false
npm run dev
```
Vite meneruskan semua request `/api/*` ke `http://localhost:8000` (lihat `vite.config.ts`).

### Backend (mock, siap diganti pipeline RAG asli)
```
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Struktur
- `src/types.ts` — kontrak data UI <-> API (AskRequest/AskResponse, DocSummary, DocDetail, ...).
  `backend/app/schemas.py` adalah versi Pydantic dari kontrak yang sama.
- `src/data/` — data contoh (fiktif) untuk pengembangan UI.
- `src/components/` — komponen reusable (AskComposer, AnswerCard, CitationCard, DocumentCard, dll).
- `src/pages/` — 4 halaman: Tanya Jawab (`/tanya`), Jawaban (`/tanya/:runId`), Dokumen (`/dokumen`,
  dengan sub-menu jenis di sidebar), Detail Dokumen (`/dokumen/:id`).
- `backend/app/routes.py` — endpoint `/api/ask`, `/api/documents`, `/api/documents/{id}`,
  `/api/collections`. Isi `mock_data.py` diganti hasil ingest + retrieval + verifier saat
  backend riset (B0-B6) sudah berjalan.

## Yang masih perlu dikerjakan (riset, bukan UI)
- Ingest korpus dari divisihukum.ub.ac.id (cek robots/izin dulu), chunking per pasal,
  metadata (nomor, tahun, status berlaku/dicabut, valid_time).
- Retrieval hybrid (BM25 + dense + fusion + reranker) dan verifier/abstain sesuai
  definisi B0-B6 pada dokumen TBP.
- Mengganti isi `mock_data.py` dan `src/data/*.ts` dengan data asli begitu pipeline siap.

## Desain
Font Google Sans Flex, palet `#6B41C7` / `#B3EF2B` / `#73FAEC` / `#1E1E2A` + broken white,
gaya glass. Token warna/radius/shadow ada di `tailwind.config.js`.

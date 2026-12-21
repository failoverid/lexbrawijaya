# Research pipeline

Skrip, benchmark, dan hasil evaluasi. Skrip ditulis untuk dijalankan dari folder induk `ir-joko/` (tempat `drive/Dokumen IR`, `index/`, `adapter/` berada); data besar (PDF, indeks embedding, bobot LoRA) tidak ikut di repo.

- Label benchmark masih silver (draf LLM). Anotasi manusia: `annotation.py export|agree|apply`.
- B5 (LoRA) belum terukur: adapter yang di-merge menghasilkan keluaran rusak setelah diimpor ke Ollama.
- Hasil: `results/*.md`.

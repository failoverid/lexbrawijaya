import type { ConfigOption, CurrentUser, JenisCount } from "@/types";

// Data mock sementara (fiktif). Diganti respons FastAPI saat backend siap.

/** Label mengikuti definisi konfigurasi pembanding B0-B6 pada TBP. */
export const CONFIGS: ConfigOption[] = [
  { id: "B0", label: "Direct LLM", hint: "Tanpa retrieval dan tanpa tool" },
  { id: "B1", label: "Structured Prompt", hint: "Few-shot, constraint, dan skema keluaran" },
  { id: "B2", label: "Naive RAG", hint: "Dense retrieval, fixed chunk, top-k" },
  { id: "B3", label: "Hybrid RAG", hint: "BM25 + dense, fusion, reranker, filter metadata" },
  { id: "B4", label: "Self-corrective RAG", hint: "Perencana query, skor kecukupan bukti, retry" },
  { id: "B5", label: "B4 + LoRA", hint: "Generator B4 dengan adapter LoRA/QLoRA" },
  { id: "B6", label: "Guarded Agentic", hint: "Agen dengan tool dan pembatas keamanan" },
];

export const DEFAULT_CONFIG = "B6" as const;

export const JENIS: JenisCount[] = [
  { id: "semua", label: "Semua", count: 278 },
  { id: "peraturan", label: "Peraturan", count: 128 },
  { id: "keputusan", label: "Keputusan", count: 86 },
  { id: "pedoman", label: "Pedoman", count: 41 },
  { id: "surat-edaran", label: "Surat Edaran", count: 23 },
];

export const SUGGESTIONS = [
  { tag: "Perkuliahan", question: "Apa syarat cuti akademik?" },
  { tag: "Masa studi", question: "Batas masa studi program sarjana?" },
  { tag: "Kelulusan", question: "Aturan terbaru tentang yudisium?" },
];

export const CURRENT_USER: CurrentUser = {
  name: "Peneliti Hukum",
  role: "Arsip Nasional",
};

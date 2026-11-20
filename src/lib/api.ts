import { mockAnswer } from "@/data/answers";
import { DOCUMENTS, getDocument } from "@/data/documents";
import { JENIS } from "@/data/mock";
import type {
  AskRequest,
  AskResponse,
  DocDetail,
  DocListResponse,
  DocType,
  JenisCount,
} from "@/types";

// Klien API tipis untuk FastAPI. Vite meneruskan /api ke http://localhost:8000.
// Selama backend belum ada, set VITE_USE_MOCK default (true) memakai data fiktif lokal.
const BASE = "/api";
const USE_MOCK = import.meta.env.VITE_USE_MOCK !== "false";

const wait = (ms: number) => new Promise((r) => setTimeout(r, ms));

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    throw new Error(`API ${res.status}: ${await res.text()}`);
  }
  return res.json() as Promise<T>;
}

export interface DocQuery {
  q?: string;
  jenis?: DocType | null;
}

export const api = {
  async ask(body: AskRequest): Promise<AskResponse> {
    if (USE_MOCK) {
      await wait(900);
      return mockAnswer(body);
    }
    return request<AskResponse>("/ask", { method: "POST", body: JSON.stringify(body) });
  },

  async listDocuments({ q, jenis }: DocQuery): Promise<DocListResponse> {
    if (USE_MOCK) {
      await wait(200);
      const needle = q?.trim().toLowerCase();
      const items = DOCUMENTS.filter(
        (d) =>
          (!jenis || d.type === jenis) &&
          (!needle || `${d.title} ${d.number} ${d.summary}`.toLowerCase().includes(needle)),
      );
      return { items, total: items.length };
    }
    const params = new URLSearchParams();
    if (q) params.set("q", q);
    if (jenis) params.set("jenis", jenis);
    return request<DocListResponse>(`/documents?${params}`);
  },

  async getDocument(id: string): Promise<DocDetail | null> {
    if (USE_MOCK) {
      await wait(200);
      return getDocument(id) ?? null;
    }
    return request<DocDetail>(`/documents/${encodeURIComponent(id)}`);
  },

  async listJenis(): Promise<JenisCount[]> {
    if (USE_MOCK) return JENIS;
    return request<JenisCount[]>("/collections");
  },
};

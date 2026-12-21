// Kontrak data UI <-> FastAPI (use case A: Academic Policy Intelligence).
// Bentuk ini juga jadi acuan skema Pydantic di backend.

export type Verdict = "supported" | "unknown";
export type ConfigId = "B0" | "B1" | "B2" | "B3" | "B4" | "B5" | "B6";
export type DocStatus = "berlaku" | "diubah" | "dicabut";
export type DocType = "peraturan" | "keputusan" | "pedoman" | "surat-edaran";

export interface ConfigOption {
  id: ConfigId;
  label: string;
  hint: string;
}

export interface AskRequest {
  question: string;
  /** Tanggal acuan (YYYY-MM-DD). Kosong = hari ini. */
  as_of: string | null;
  config: ConfigId;
  deep_search: boolean;
  conversation_id?: string;
  doc_id?: string;
}

export interface Citation {
  passage_id: string;
  doc_id: string;
  doc_title: string;
  /** mis. "Pasal 28 Ayat (2)" */
  section: string;
  year: number;
  status: DocStatus;
  excerpt: string;
  /** Potongan excerpt yang disorot. */
  highlight: string;
  source_url: string;
}

export interface AtomicClaim {
  text: string;
  supported: boolean;
  /** Indeks 1-based ke daftar citations, sesuai penanda [n] di jawaban. */
  citation_refs: number[];
}

export interface AskResponse {
  run_id: string;
  question: string;
  /** Teks jawaban dengan penanda sitasi [1], [2], ... */
  answer: string;
  verdict: Verdict;
  confidence: number;
  confidence_threshold: number;
  as_of: string;
  claims: AtomicClaim[];
  citations: Citation[];
  /** Terisi jika verdict = "unknown". */
  abstain_reason: string | null;
  related_doc_count: number;
  passages_analyzed: number;
  latency_ms: number;
  conversation_id?: string | null;
}

export interface DocSummary {
  id: string;
  title: string;
  number: string;
  year: number;
  type: DocType;
  status: DocStatus;
  summary: string;
  issued_at: string;
  updated_at: string;
  size_kb: number;
  reference_count: number;
  source_url: string;
  pinned: boolean;
}

export interface Clause {
  number: string;
  text: string;
}

export interface Article {
  id: string;
  number: string;
  title: string;
  clauses: Clause[];
  /** Pasal yang paling sering dirujuk jawaban. */
  featured?: boolean;
}

export interface Chapter {
  id: string;
  label: string;
  title: string;
  articles: Article[];
}

export interface DocVersion {
  version: string;
  date: string;
  note: string;
  current: boolean;
}

export interface RelatedDoc {
  id: string;
  title: string;
  subtitle: string;
}

export interface DocDetail extends DocSummary {
  issuer: string;
  language: string;
  effective_date: string;
  sha256: string;
  menimbang: string[];
  mengingat: string[];
  chapters: Chapter[];
  versions: DocVersion[];
  related: RelatedDoc[];
}

export interface JenisCount {
  id: DocType | "semua";
  label: string;
  count: number;
}

export interface DocListResponse {
  items: DocSummary[];
  total: number;
}

export interface Me {
  name: string | null;
  auth_required: boolean;
}

export interface Conversation {
  id: string;
  title: string;
  /** detik epoch */
  updated: number;
}

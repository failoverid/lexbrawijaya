"""Skema Pydantic untuk use case A (Academic Policy Intelligence).

Bentuk ini mengikuti src/types.ts di frontend. Saat backend RAG sungguhan
dipasang (ingest, retrieval hybrid, verifier), endpoint di routes.py
mengisi objek-objek ini dari hasil pipeline, bukan dari data contoh.
"""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field

Verdict = Literal["supported", "unknown"]
ConfigId = Literal["B0", "B1", "B2", "B3", "B4", "B5", "B6"]
DocStatus = Literal["berlaku", "diubah", "dicabut"]
DocType = Literal["peraturan", "keputusan", "pedoman", "surat-edaran"]


class Turn(BaseModel):
    question: str
    answer: str


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=12000)
    as_of: Optional[str] = Field(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$")  # YYYY-MM-DD; None = hari ini
    config: ConfigId = "B6"
    deep_search: bool = True  # True: planner + verifier LLM terpisah (lebih teliti, lebih lambat)
    conversation_id: Optional[str] = Field(default=None, max_length=40)
    doc_id: Optional[str] = Field(default=None, max_length=40)  # batasi pencarian ke satu dokumen
    history: list[Turn] = Field(default_factory=list)  # diisi server dari percakapan tersimpan


class Citation(BaseModel):
    passage_id: str
    doc_id: str
    doc_title: str
    section: str
    year: int
    status: DocStatus
    excerpt: str
    highlight: str
    source_url: str


class AtomicClaim(BaseModel):
    text: str
    supported: bool
    citation_refs: list[int]


class AskResponse(BaseModel):
    run_id: str
    question: str
    answer: str
    verdict: Verdict
    confidence: float
    confidence_threshold: float
    as_of: str
    claims: list[AtomicClaim]
    citations: list[Citation]
    abstain_reason: Optional[str]
    related_doc_count: int
    passages_analyzed: int
    latency_ms: int
    effective_config: Optional[str] = None  # konfigurasi yang benar-benar dijalankan (B5 -> B4)
    conversation_id: Optional[str] = None
    model: Optional[str] = None
    tokens: dict[str, int] = Field(default_factory=dict)
    trace: list[str] = Field(default_factory=list)


class DocSummary(BaseModel):
    id: str
    title: str
    number: str
    year: int
    type: DocType
    status: DocStatus
    summary: str
    issued_at: str
    updated_at: str
    size_kb: int
    reference_count: int
    source_url: str
    pinned: bool = False


class Clause(BaseModel):
    number: str
    text: str


class Article(BaseModel):
    id: str
    number: str
    title: str
    clauses: list[Clause]
    featured: bool = False


class Chapter(BaseModel):
    id: str
    label: str
    title: str
    articles: list[Article]


class DocVersion(BaseModel):
    version: str
    date: str
    note: str
    current: bool


class RelatedDoc(BaseModel):
    id: str
    title: str
    subtitle: str


class DocDetail(DocSummary):
    issuer: str
    language: str
    effective_date: str
    sha256: str
    menimbang: list[str]
    mengingat: list[str]
    chapters: list[Chapter]
    versions: list[DocVersion]
    related: list[RelatedDoc]


class DocListResponse(BaseModel):
    items: list[DocSummary]
    total: int


class JenisCount(BaseModel):
    id: str
    label: str
    count: int

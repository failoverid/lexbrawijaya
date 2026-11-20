from __future__ import annotations

from uuid import uuid4

from fastapi import APIRouter, HTTPException, Query

from . import mock_data
from .schemas import (
    AskRequest,
    AskResponse,
    DocDetail,
    DocListResponse,
    DocSummary,
    JenisCount,
)

router = APIRouter(prefix="/api")


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.get("/collections", response_model=list[JenisCount])
def list_collections() -> list[JenisCount]:
    # TODO: hitung dari korpus asli setelah ingest divisihukum.ub.ac.id.
    return mock_data.JENIS


@router.get("/documents", response_model=DocListResponse)
def list_documents(q: str | None = Query(default=None), jenis: str | None = Query(default=None)) -> DocListResponse:
    items = [DocSummary(**d) for d in mock_data.DOCUMENTS]
    if jenis:
        items = [d for d in items if d.type == jenis]
    if q:
        needle = q.lower()
        items = [d for d in items if needle in f"{d.title} {d.number} {d.summary}".lower()]
    return DocListResponse(items=items, total=len(items))


@router.get("/documents/{doc_id}", response_model=DocDetail)
def get_document(doc_id: str) -> DocDetail:
    detail = mock_data.DOC_DETAILS.get(doc_id)
    if detail:
        return detail
    summary = next((d for d in mock_data.DOCUMENTS if d["id"] == doc_id), None)
    if not summary:
        raise HTTPException(status_code=404, detail="Dokumen tidak ditemukan")
    # Dokumen tanpa isi pasal lengkap: pakai kerangka pr-14-2022 sampai ingest asli tersedia.
    fallback = mock_data.DOC_DETAILS["pr-14-2022"].model_copy(update=summary)
    return fallback


@router.post("/ask", response_model=AskResponse)
def ask(body: AskRequest) -> AskResponse:
    # TODO: ganti dengan pipeline retrieval hybrid + verifier sesuai konfigurasi B0-B6.
    run_id = f"run-{uuid4().hex[:8]}"
    data = mock_data.mock_ask_response(body.question, body.as_of, run_id)
    return AskResponse(**data)

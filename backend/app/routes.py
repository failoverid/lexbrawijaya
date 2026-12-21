from __future__ import annotations

import json
import logging
import os
import queue
import threading
import time
from collections import defaultdict, deque

from fastapi import APIRouter, Cookie, Depends, HTTPException, Query, Request, Response
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

from . import catalog, llm, pipeline, rag, store
from .schemas import AskRequest, AskResponse, DocDetail, DocListResponse, JenisCount, Turn

log = logging.getLogger("pustaka")
router = APIRouter(prefix="/api")
COOKIE = "sesi"
ASK_PER_MINUTE = int(os.environ.get("ASK_PER_MINUTE", "10"))
_hits: dict[str, deque] = defaultdict(deque)
_hits_lock = threading.Lock()


def auth_required() -> bool:
    return os.environ.get("AUTH_REQUIRED", "1") != "0"  # default aman: wajib masuk


def limit(key: str, per_minute: int) -> None:
    # shortcut: penghitung di memori satu proses; pindah ke Redis bila server lebih dari satu.
    now = time.time()
    with _hits_lock:
        q = _hits[key]
        while q and q[0] < now - 60:
            q.popleft()
        if len(q) >= per_minute:
            raise HTTPException(429, "Terlalu banyak permintaan. Coba lagi sebentar.")
        q.append(now)


def current_user(sesi: str | None = Cookie(default=None)) -> str:
    if not auth_required():
        return "tamu"
    user = store.session_user(sesi)
    if not user:
        raise HTTPException(401, "Silakan masuk terlebih dahulu.")
    return user


class LoginBody(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=1, max_length=200)


@router.post("/auth/login")
def login(body: LoginBody, request: Request, response: Response) -> dict:
    limit(f"login:{request.client.host if request.client else '?'}", 8)
    token = store.login(body.name, body.password)
    if not token:
        raise HTTPException(401, "Nama pengguna atau kata sandi salah.")
    response.set_cookie(COOKIE, token, max_age=store.SESSION_DAYS * 86400, httponly=True, samesite="lax",
                        secure=os.environ.get("COOKIE_SECURE", "0") == "1")
    return {"name": body.name}


@router.post("/auth/logout")
def logout(response: Response, sesi: str | None = Cookie(default=None)) -> dict:
    store.logout(sesi)
    response.delete_cookie(COOKIE)
    return {"ok": True}


@router.get("/auth/me")
def me(sesi: str | None = Cookie(default=None)) -> dict:
    return {"name": store.session_user(sesi), "auth_required": auth_required()}


@router.get("/health")
def health() -> dict:
    c = rag.corpus()
    return {"status": "ok", "docs": len(c.docs), "variants": {k: len(v["chunks"]) for k, v in c.variants.items()},
            "model": llm.MODEL, "prompt_version": pipeline.prompt_version()}


@router.get("/collections", response_model=list[JenisCount])
def list_collections(_: str = Depends(current_user)) -> list[JenisCount]:
    return catalog.collections()


@router.get("/documents", response_model=DocListResponse)
def list_documents(q: str | None = Query(default=None, max_length=200), jenis: str | None = Query(default=None),
                   _: str = Depends(current_user)) -> DocListResponse:
    items = catalog.list_docs(q, jenis)
    return DocListResponse(items=items, total=len(items))


@router.get("/documents/{doc_id}", response_model=DocDetail)
def get_document(doc_id: str, _: str = Depends(current_user)) -> DocDetail:
    if doc_id not in rag.corpus().docs:
        raise HTTPException(status_code=404, detail="Dokumen tidak ditemukan")
    return catalog.detail(doc_id)


@router.get("/files/{doc_id}")
def get_file(doc_id: str, _: str = Depends(current_user)) -> FileResponse:
    d = rag.corpus().docs.get(doc_id)
    path = rag.ROOT / "drive" / "Dokumen IR" / d["file"] if d else None
    if not path or not path.exists():
        raise HTTPException(status_code=404, detail="PDF tidak ditemukan")
    return FileResponse(path, media_type="application/pdf", filename=path.name, content_disposition_type="inline")


def prepare(body: AskRequest, user: str) -> AskRequest:
    """Riwayat selalu diambil dari server; kiriman klien diabaikan."""
    limit(f"ask:{user}", ASK_PER_MINUTE)
    history: list[Turn] = []
    if body.conversation_id:
        if not store.owns(user, body.conversation_id):
            raise HTTPException(404, "Percakapan tidak ditemukan.")
        history = [Turn(question=m["question"], answer=m["answer"])
                   for m in store.messages(user, body.conversation_id)[-4:]]
    return body.model_copy(update={"history": history})


def answer(req: AskRequest, user: str, on_event=None) -> AskResponse:
    res = pipeline.ask(req, on_event=on_event)
    res.conversation_id = store.save_turn(user, req.conversation_id, res.model_dump())
    store.log_run(user, dict(
        run_id=res.run_id, config=req.config, effective_config=res.effective_config, deep=req.deep_search,
        model=res.model, prompt_version=pipeline.prompt_version(), verdict=res.verdict, latency_ms=res.latency_ms,
        tokens=res.tokens, passages=[c.passage_id for c in res.citations], trace=res.trace))
    return res


@router.post("/ask", response_model=AskResponse)
def ask(body: AskRequest, user: str = Depends(current_user)) -> AskResponse:
    return answer(prepare(body, user), user)


@router.post("/ask/stream")
def ask_stream(body: AskRequest, user: str = Depends(current_user)) -> StreamingResponse:
    req = prepare(body, user)
    events: queue.Queue = queue.Queue()

    def work() -> None:  # tetap selesai dan tersimpan walau klien memutus koneksi
        try:
            res = answer(req, user, on_event=lambda kind, data: events.put((kind, data)))
            events.put(("final", res.model_dump()))
        except Exception:
            log.exception("pertanyaan gagal diproses")
            events.put(("failed", "Pertanyaan gagal diproses. Coba lagi."))
        events.put(None)

    threading.Thread(target=work, daemon=True).start()

    def gen():
        while True:
            try:
                item = events.get(timeout=10)
            except queue.Empty:
                yield ": tunggu\n\n"
                continue
            if item is None:
                return
            yield f"event: {item[0]}\ndata: {json.dumps(item[1], ensure_ascii=False)}\n\n"

    return StreamingResponse(gen(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@router.get("/conversations")
def list_conversations(user: str = Depends(current_user)) -> list[dict]:
    return store.conversations(user)


@router.get("/conversations/{conv_id}", response_model=list[AskResponse])
def get_conversation(conv_id: str, user: str = Depends(current_user)):
    if not store.owns(user, conv_id):
        raise HTTPException(404, "Percakapan tidak ditemukan.")
    return store.messages(user, conv_id)


@router.delete("/conversations/{conv_id}")
def delete_conversation(conv_id: str, user: str = Depends(current_user)) -> dict:
    if not store.delete_conversation(user, conv_id):
        raise HTTPException(404, "Percakapan tidak ditemukan.")
    return {"ok": True}


class FeedbackBody(BaseModel):
    run_id: str = Field(max_length=40)
    value: int = Field(ge=-1, le=1)
    note: str = Field(default="", max_length=1000)


@router.post("/feedback")
def post_feedback(body: FeedbackBody, user: str = Depends(current_user)) -> dict:
    if not store.feedback(user, body.run_id, body.value, body.note):
        raise HTTPException(404, "Jawaban tidak ditemukan.")
    return {"ok": True}

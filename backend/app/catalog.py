"""Daftar dan detail dokumen dari korpus nyata (manifest.csv + chunk struktur)."""

from __future__ import annotations

import os
import re
from functools import lru_cache

from . import rag
from .schemas import (
    Article, Chapter, Clause, DocDetail, DocSummary, DocVersion, JenisCount, RelatedDoc,
)

LABEL = {"peraturan": "Peraturan", "keputusan": "Keputusan", "pedoman": "Pedoman", "surat-edaran": "Surat Edaran"}


def _head(pid: str) -> str:
    for c in rag.corpus()._chunks_by_doc.get(pid, []):
        if c["section"] == "Pembukaan":
            return c["content"]
    return ""


@lru_cache(maxsize=None)
def _title(pid: str) -> str:
    m = re.search(r"tentang\s*\n*(.+?)(?:\n\s*\n|\n[A-Z ]{0,6}REKTOR|\n\s*DENGAN RAHMAT)", _head(pid), re.S | re.I)
    t = re.sub(r"\s+", " ", m.group(1)).strip() if m else ""
    return (t.title() if t.isupper() else t)[:200] or rag.corpus().docs[pid]["title"]


@lru_cache(maxsize=None)
def _summary(pid: str) -> str:
    m = re.search(r"bahwa\s+(.+?)(?:;|\.\s)", _head(pid), re.S)
    s = re.sub(r"\s+", " ", m.group(1)).strip() if m else _title(pid)
    return (s[:240] + "…") if len(s) > 240 else s


def _doc_status(d: dict) -> str:
    return d["status"] if d["status"] in ("berlaku", "diubah", "dicabut") else "berlaku"


def _label(d: dict) -> str:
    return f"No. {d['number']} Tahun {d['year']}"


def summary(pid: str) -> DocSummary:
    d = rag.corpus().docs[pid]
    path = rag.ROOT / "drive" / "Dokumen IR" / d["file"]
    refs = len(list(filter(None, d["amended_by"].split(";")))) + len(list(filter(None, d["revoked_by"].split(";"))))
    return DocSummary(
        id=pid, title=_title(pid), number=f"PR {d['number']}/{d['year']}", year=int(d["year"]),
        type=d["doc_type"], status=_doc_status(d), summary=_summary(pid),
        issued_at=d["issued_at"] or d["effective_date"] or f"{d['year']}-01-01",
        updated_at=d["effective_date"] or d["issued_at"] or f"{d['year']}-01-01",
        size_kb=int(os.path.getsize(path) / 1024) if path.exists() else 0,
        reference_count=refs, source_url=f"/api/files/{pid}", pinned=False,
    )


def list_docs(q: str | None, jenis: str | None) -> list[DocSummary]:
    items = [summary(pid) for pid in rag.corpus().docs if rag.corpus().docs[pid]["status"] != "scan" or _head(pid)]
    if jenis and jenis != "semua":
        items = [d for d in items if d.type == jenis]
    if q:
        words = rag.tokenize(q)
        items = [d for d in items if all(w in f"{d.title} {d.number} {d.summary}".lower() for w in words)]
    return sorted(items, key=lambda d: (d.year, d.number), reverse=True)


def collections() -> list[JenisCount]:
    docs = list_docs(None, None)
    out = [JenisCount(id="semua", label="Semua", count=len(docs))]
    for k, lab in LABEL.items():
        out.append(JenisCount(id=k, label=lab, count=sum(d.type == k for d in docs)))
    return out


def _clauses(text: str) -> list[Clause]:
    body = re.sub(r"^Pasal\s+\w+\s*\n?", "", text.strip(), flags=re.I)
    parts = [p.strip() for p in re.split(r"\n(?=\(\d+\)\s)", body) if p.strip()]
    out = []
    for p in parts:
        m = re.match(r"^(\(\d+\))\s*(.*)", p, re.S)
        out.append(Clause(number=m.group(1), text=re.sub(r"\s*\n\s*", " ", m.group(2))) if m
                   else Clause(number="", text=re.sub(r"\s*\n\s*", " ", p)))
    return out or [Clause(number="", text=body)]


def _items(block: str, pattern: str) -> list[str]:
    return [re.sub(r"\s+", " ", x).strip() for x in re.split(pattern, block) if len(x.strip()) > 8]


def detail(pid: str) -> DocDetail:
    c = rag.corpus()
    d = c.docs[pid]
    head = _head(pid)
    mt = re.search(r"Menimbang\s*:?(.*?)(?=Mengingat|\Z)", head, re.S | re.I)
    mg = re.search(r"Mengingat\s*:?(.*)", head, re.S | re.I)
    chapters: dict[str, list[Article]] = {}
    for ch in c._chunks_by_doc.get(pid, []):
        if ch["section"] == "Pasal":
            chapters.setdefault(ch["bab"], []).append(
                Article(id=ch["chunk_id"], number=ch["pasal"], title="", clauses=_clauses(ch["content"])))
    chaps = [Chapter(id=f"bab-{i}", label=(b.split(" ", 2)[:2] and " ".join(b.split(" ", 2)[:2])) if b.startswith("BAB") else "",
                     title=b.split(" ", 2)[2] if b.startswith("BAB") and len(b.split(" ", 2)) > 2 else b, articles=arts)
             for i, (b, arts) in enumerate(chapters.items())]

    def ref_docs(field: str) -> list[str]:
        out = []
        for ref in filter(None, d[field].split(";")):
            n, y = ref.split("/")
            if (rp := c.by_key.get((n, y))):
                out.append(rp)
        return out

    def by_ref(ref: str):  # "N/Y" -> product_id
        n, y = ref.split("/")
        return c.by_key.get((n, y))

    versions = [DocVersion(version="Asli", date=d["issued_at"] or d["year"], note="Ditetapkan", current=d["status"] == "berlaku")]
    for rp in ref_docs("amended_by"):
        versions.append(DocVersion(version=f"PR {c.docs[rp]['number']}/{c.docs[rp]['year']}", date=c.docs[rp]["effective_date"],
                                   note="Perubahan", current=False))
    for rp in ref_docs("revoked_by"):
        versions.append(DocVersion(version=f"PR {c.docs[rp]['number']}/{c.docs[rp]['year']}", date=c.docs[rp]["effective_date"],
                                   note="Mencabut dokumen ini", current=True))
    related, seen = [], set()
    base = by_ref(d["amends"]) if d["amends"] else None
    for rp, rel in [(base, "Peraturan yang diubah")] + [(x, "Mengubah dokumen ini") for x in ref_docs("amended_by")] + \
                   [(x, "Mencabut dokumen ini") for x in ref_docs("revoked_by")]:
        if rp and rp != pid and rp not in seen:
            seen.add(rp)
            related.append(RelatedDoc(id=rp, title=_title(rp), subtitle=f"{rel} · PR {c.docs[rp]['number']}/{c.docs[rp]['year']}"))
    s = summary(pid)
    return DocDetail(
        **s.model_dump(),
        issuer="Dekan" if "DEKAN" in head.upper()[:300] else "Rektor Universitas Brawijaya", language="Indonesia",
        effective_date=d["effective_date"], sha256=d["sha256"],
        menimbang=_items(mt.group(1), r"\n(?=[a-z]\.\s)") if mt else [],
        mengingat=_items(mg.group(1), r"\n(?=\d+\.\s)") if mg else [],
        chapters=chaps, versions=versions, related=related,
    )

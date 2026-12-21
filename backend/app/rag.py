"""Korpus + retrieval untuk Peraturan Rektor UB: BM25 + filter waktu. Dense/hybrid aktif hanya bila EMBED_URL diisi.

Data dibuat oleh pipeline di D:\\Work\\IR (build_manifest.py, chunk_documents.py, build_index.py).
Lokasi data bisa diganti dengan env IR_ROOT.
"""

from __future__ import annotations

import csv
import json
import math
import os
import re
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np
import requests

_REPO = Path(__file__).resolve().parents[2]


def _default_root() -> Path:
    """Folder riset di luar repo (mesin pengembang) atau salinan data di dalam repo (hasil clone)."""
    return _REPO.parent if (_REPO.parent / "manifest.csv").exists() else _REPO / "research"


ROOT = Path(os.environ.get("IR_ROOT") or _default_root())
EMBED_URL = os.environ.get("EMBED_URL", "")  # kosong = BM25 saja, tanpa model embedding
# Hanya varian yang dipakai app yang dimuat (hemat RAM); skrip ablasi menambah lewat IR_VARIANTS.
VARIANTS = os.environ.get("IR_VARIANTS", "structure").split(",")
EMBED_MODEL = "bge-m3"
STOP = set("yang dan di ke dari untuk dengan atau pada dalam adalah itu ini oleh sebagai bagi akan dapat tidak harus apa bagaimana berapa kapan siapa".split())
TOKEN = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    return [t for t in TOKEN.findall(text.lower()) if t not in STOP]


def _jsonl(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


class BM25:
    def __init__(self, texts: list[str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.post: dict[str, list[tuple[int, int]]] = defaultdict(list)
        self.dl = np.zeros(len(texts), dtype=np.float32)
        for i, t in enumerate(texts):
            toks = tokenize(t)
            self.dl[i] = len(toks)
            for term, c in Counter(toks).items():
                self.post[term].append((i, c))
        self.avg = float(self.dl.mean()) or 1.0
        self.n = len(texts)

    def scores(self, query: str) -> np.ndarray:
        s = np.zeros(self.n, dtype=np.float32)
        for term in set(tokenize(query)):
            plist = self.post.get(term)
            if not plist:
                continue
            idf = math.log(1 + (self.n - len(plist) + 0.5) / (len(plist) + 0.5))
            for i, c in plist:
                s[i] += idf * c * (self.k1 + 1) / (c + self.k1 * (1 - self.b + self.b * self.dl[i] / self.avg))
        return s


class Corpus:
    def __init__(self) -> None:
        self.docs: dict[str, dict] = {}  # product_id -> baris manifest
        with open(ROOT / "manifest.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if not r["duplicate_of"]:
                    self.docs[r["product_id"]] = r
        self.by_key = {(d["number"], d["year"]): pid for pid, d in self.docs.items()}
        self.variants: dict[str, dict] = {}
        for name, fn in (("structure", "corpus_chunks_structure.jsonl"), ("naive", "corpus_chunks_naive.jsonl"), ("hier", "corpus_chunks_hier.jsonl")):
            idx, ids = ROOT / "index" / f"{name}.npy", ROOT / "index" / f"{name}_ids.json"
            if name not in VARIANTS or not (ROOT / fn).exists():
                continue
            if EMBED_URL and idx.exists() and ids.exists():
                by_id = {c["chunk_id"]: c for c in _jsonl(ROOT / fn)}
                chunks = [by_id[i] for i in json.load(open(ids, encoding="utf-8")) if i in by_id]
                vecs = np.load(idx).astype(np.float32)[: len(chunks)]
            else:  # index dense belum jadi: BM25 saja (degradasi, bukan error)
                chunks, vecs = _jsonl(ROOT / fn), None
            for ch in chunks:
                ch.setdefault("content", ch["text"])  # chunk naive tidak punya field content
            self.variants[name] = dict(chunks=chunks, vecs=vecs, bm25=BM25([c["text"] for c in chunks]))
        self._chunks_by_doc: dict[str, list[dict]] = defaultdict(list)
        if "structure" in self.variants:
            for c in self.variants["structure"]["chunks"]:
                self._chunks_by_doc[c["doc_id"]].append(c)

    # ---- validitas waktu -------------------------------------------------
    def valid_at(self, pid: str, as_of: str) -> bool:
        d = self.docs[pid]
        if d["effective_date"] and d["effective_date"] > as_of:
            return False
        for ref in filter(None, d["revoked_by"].split(";")):
            n, y = ref.split("/")
            rp = self.by_key.get((n, y))
            eff = self.docs[rp]["effective_date"] if rp else ""
            if eff and eff <= as_of:
                return False
        return True

    def coverage(self, query: str, passages: list[dict], variant: str = "structure") -> float:
        """Skor kecukupan bukti 0..1: porsi bobot IDF istilah pertanyaan yang ada di passage teratas."""
        bm = self.variants[variant]["bm25"]
        terms = {t for t in tokenize(query) if len(t) > 2}
        w = {t: math.log(1 + (bm.n - len(bm.post.get(t, ())) + 0.5) / (len(bm.post.get(t, ())) + 0.5)) for t in terms}
        have = set()
        for p in passages:
            have |= set(tokenize(p["text"]))
        total = sum(w.values())
        return sum(v for t, v in w.items() if t in have) / total if total else 0.0

    # ---- retrieval -------------------------------------------------------
    def embed_query(self, q: str) -> np.ndarray | None:
        if not EMBED_URL:
            return None
        try:
            r = requests.post(EMBED_URL, json={"model": EMBED_MODEL, "input": [q]}, timeout=60)
            r.raise_for_status()
            v = np.array(r.json()["embeddings"][0], dtype=np.float32)
            return v / np.linalg.norm(v)
        except Exception:
            return None  # fallback: BM25 saja

    def search(self, question: str, mode: str, as_of: str, k: int = 5, temporal: bool = True,
               variant: str | None = None, qv: np.ndarray | None = None, doc_id: str | None = None) -> list[dict]:
        """mode: 'dense-naive' (B2), 'hybrid' (B3+), 'bm25', 'dense'. variant: naive|structure|hier.
        Mengembalikan passage berperingkat dengan skor dense (cosine)."""
        name = variant or ("naive" if mode == "dense-naive" else "structure")
        v = self.variants[name]
        chunks, n = v["chunks"], len(v["chunks"])
        if mode == "bm25":
            qv = None
        elif qv is None and v["vecs"] is not None:
            qv = self.embed_query(question)
        dense = v["vecs"] @ qv if qv is not None else np.zeros(n, dtype=np.float32)  # tanpa dense: skor 0
        rank_d = np.argsort(-dense)
        if mode in ("dense-naive", "dense") and qv is not None:
            order = rank_d
        else:
            bm = v["bm25"].scores(question)
            rank_b = np.argsort(-bm)
            fused: dict[int, float] = defaultdict(float)
            for r, i in enumerate(rank_b[:100]):
                if bm[i] > 0:
                    fused[int(i)] += 1 / (60 + r)
            if qv is not None:
                for r, i in enumerate(rank_d[:100]):
                    fused[int(i)] += 1 / (60 + r)
            order = sorted(fused, key=fused.get, reverse=True)
            if doc_id:  # dibatasi satu dokumen: pertanyaan umum ("isi dokumen ini") tetap dapat pasal awal
                order += [i for i, c in enumerate(chunks) if c["doc_id"] == doc_id]
        out, seen = [], set()
        for i in order:
            c = chunks[int(i)]
            if doc_id and c["doc_id"] != doc_id:
                continue
            if temporal and not doc_id and not self.valid_at(c["doc_id"], as_of):
                continue
            if c["chunk_id"] in seen:
                continue
            seen.add(c["chunk_id"])
            out.append({**c, "dense": float(dense[int(i)])})
            if len(out) == k:
                break
        return out


@lru_cache(maxsize=1)
def corpus() -> Corpus:
    return Corpus()

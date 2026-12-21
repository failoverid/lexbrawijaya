"""
Bangun varian chunk hierarchical dan embedding dense (bge-m3 via Ollama) untuk tiap varian.

Varian ablation A1:
  naive      : fixed 600 karakter (corpus_chunks_naive.jsonl)
  structure  : heading-aware, 1 chunk per Pasal (corpus_chunks_structure.jsonl)
  hier       : child per ayat/paragraf (<= ~900 karakter) dengan parent_id = chunk Pasal

Output: index/<varian>.npy (float16, ter-normalisasi), index/<varian>_ids.json,
        corpus_chunks_hier.jsonl

Jalankan: python build_index.py [varian ...]   (default: structure hier naive)
Butuh: ollama serve + `ollama pull bge-m3`.
"""
import hashlib
import json
import os
import re
import sys
import time

import numpy as np
import requests

IDX = "index"
EMBED_URL = "http://localhost:11434/api/embed"
MODEL = "bge-m3"
MAX_EMBED_CHARS = 1800
BATCH = 16
CHILD_MAX = 900


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f]


def make_hier(structure):
    """Pecah chunk Pasal panjang per ayat '(1)', '(2)' ... digabung sampai CHILD_MAX."""
    out = []
    for c in structure:
        body = c["content"]
        if c["section"] != "Pasal" or len(body) <= CHILD_MAX:
            out.append({**c, "parent_id": c["chunk_id"]})
            continue
        parts = [p.strip() for p in re.split(r"\n(?=\(\d+\)\s)", body) if p.strip()]
        group, size, k = [], 0, 1
        for p in parts + [None]:
            if p is None or (group and size + len(p) > CHILD_MAX):
                txt = "\n".join(group)
                head = c["text"][: len(c["text"]) - len(c["content"])].rstrip("\n")
                out.append({**c, "chunk_id": f"{c['chunk_id']}_a{k}", "parent_id": c["chunk_id"],
                            "content": txt, "text": f"{head}\n{txt}"})
                group, size, k = [], 0, k + 1
            if p is not None:
                group.append(p)
                size += len(p)
    return out


def _post(texts):
    r = requests.post(EMBED_URL, json={"model": MODEL, "input": texts, "truncate": True}, timeout=600)
    r.raise_for_status()
    return np.array(r.json()["embeddings"], dtype=np.float32)


def embed(texts):
    try:
        return _post(texts)
    except requests.HTTPError:  # satu teks bermasalah (mis. kosong/aneh): ulang per teks, ganti placeholder bila perlu
        out = []
        for t in texts:
            try:
                out.append(_post([t.replace("\x00", " ").strip() or "kosong"])[0])
            except requests.HTTPError:
                print("teks dilewati:", repr(t[:60]), flush=True)
                out.append(_post(["kosong"])[0])
        return np.array(out, dtype=np.float32)


def build(name, rows):
    os.makedirs(IDX, exist_ok=True)
    texts = [r["text"][:MAX_EMBED_CHARS] for r in rows]
    # cache vektor per hash teks: build ulang (mis. setelah OCR) hanya meng-embed chunk baru
    cpath = os.path.join(IDX, f"{name}_cache.npz")
    cache = {}
    if os.path.exists(cpath):
        z = np.load(cpath, allow_pickle=False)
        cache = dict(zip(z["h"].tolist(), z["v"]))
    hashes = [hashlib.sha1(t.encode("utf-8")).hexdigest() for t in texts]
    todo = [i for i, h in enumerate(hashes) if h not in cache]
    t0 = time.time()
    for n, i in enumerate(range(0, len(todo), BATCH)):
        idx = todo[i:i + BATCH]
        v = embed([texts[j] for j in idx])
        v = v / np.linalg.norm(v, axis=1, keepdims=True)
        for j, vec in zip(idx, v):
            cache[hashes[j]] = vec.astype(np.float16)
        if n % 50 == 0:
            print(f"[{name}] {i}/{len(todo)} baru  {time.time() - t0:.0f}s", flush=True)
        if n % 300 == 299:
            np.savez(cpath, h=np.array(list(cache)), v=np.stack(list(cache.values())))
    np.savez(cpath, h=np.array(list(cache)), v=np.stack(list(cache.values())))
    vecs = [cache[h][None, :] for h in hashes]
    np.save(os.path.join(IDX, f"{name}.npy"), np.vstack(vecs).astype(np.float16))
    with open(os.path.join(IDX, f"{name}_ids.json"), "w", encoding="utf-8") as f:
        json.dump([r["chunk_id"] for r in rows], f)
    print(f"[{name}] selesai: {len(rows)} vektor, {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    names = sys.argv[1:] or ["structure", "hier", "naive"]
    structure = read_jsonl("corpus_chunks_structure.jsonl")
    hier = make_hier(structure)
    with open("corpus_chunks_hier.jsonl", "w", encoding="utf-8") as f:
        for r in hier:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("hier:", len(hier), "chunk dari", len(structure), "parent", flush=True)
    assert len({r["chunk_id"] for r in hier}) == len(hier), "chunk_id hier ganda"
    src = {"structure": structure, "hier": hier, "naive": None}
    for n in names:
        rows = src[n] if src[n] is not None else read_jsonl("corpus_chunks_naive.jsonl")
        build(n, rows)

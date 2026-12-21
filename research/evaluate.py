"""
Evaluasi retrieval A1 (varian chunk) dan A2 (BM25 vs dense vs hybrid vs +filter waktu) pada qrels yang sama.

  python evaluate.py [split] [--qrels human]     (default: test, qrels silver di benchmark/items.jsonl)

Metrik: Recall@5/10, nDCG@10, MRR@10 tingkat passage (naive dinilai relevan bila >=60% token chunk ada di passage emas
dalam dokumen yang sama; hier: child -> passage Pasal induk). Juga: panjang konteks rata-rata, ukuran index, latensi.
Hasil: results/retrieval_<split>.json dan .md. Item unanswerable tidak ikut metrik retrieval.
"""
import json
import math
import os
import re
import statistics
import sys
import time

sys.path.insert(0, os.path.join("ir-joko", "backend"))
os.environ.setdefault("IR_VARIANTS", "structure,naive,hier")
from app import rag  # noqa: E402

SPLIT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "test"
QRELS = "benchmark/qrels_human.jsonl" if "--qrels" in sys.argv and "human" in sys.argv else "benchmark/items.jsonl"
tok = lambda t: set(re.findall(r"[a-z0-9]{3,}", t.lower()))


def metrics(ranked_rel, n_rel):
    out = {}
    for k in (5, 10):
        out[f"recall@{k}"] = sum(ranked_rel[:k]) / n_rel
    dcg = sum(r / math.log2(i + 2) for i, r in enumerate(ranked_rel[:10]))
    idcg = sum(1 / math.log2(i + 2) for i in range(min(n_rel, 10)))
    out["ndcg@10"] = dcg / idcg
    out["mrr@10"] = next((1 / (i + 1) for i, r in enumerate(ranked_rel[:10]) if r), 0.0)
    return out


SUFFIX = "" if rag.EMBED_URL else "_bm25"  # tanpa embedding jangan menimpa hasil dense


def main():
    c = rag.corpus()
    items = [json.loads(l) for l in open(QRELS, encoding="utf-8")]
    items = [i for i in items if i["split"] == SPLIT and i["answerable"] and i["qrels"]]
    chunk_text = {ch["chunk_id"]: ch for ch in c.variants["structure"]["chunks"]}
    systems = {  # nama: (varian, mode, filter_waktu)
        "naive/dense (B2)": ("naive", "dense", False), "naive/bm25": ("naive", "bm25", False),
        "structure/bm25": ("structure", "bm25", False), "structure/dense": ("structure", "dense", False),
        "structure/hybrid": ("structure", "hybrid", False), "structure/hybrid+waktu (B3)": ("structure", "hybrid", True),
        "hier/hybrid+waktu": ("hier", "hybrid", True),
    }
    systems = {k: v for k, v in systems.items() if v[0] in c.variants and (c.variants[v[0]]["vecs"] is not None or v[1] in ("bm25", "hybrid"))}
    res = {}
    for name, (var, mode, temporal) in systems.items():
        rows, lat, ctx = [], [], []
        for it in items:
            gold = {q["passage_id"] for q in it["qrels"]}
            gold_docs = {q["doc_id"] for q in it["qrels"]}
            t0 = time.time()
            hits = c.search(it["question"], mode, it["as_of"] or "2026-11-21", k=10, temporal=temporal, variant=var)
            lat.append(time.time() - t0)
            ctx.append(sum(len(h["content"]) for h in hits[:5]))
            seen, rel = set(), []
            for h in hits:
                if var == "structure":
                    key = h["chunk_id"]
                    ok = key in gold
                elif var == "hier":
                    key = h["parent_id"]
                    ok = key in gold
                else:
                    ok = h["doc_id"] in gold_docs and any(
                        len(tok(h["content"]) & tok(chunk_text[g]["content"])) / (len(tok(h["content"])) or 1) >= 0.6
                        for g in gold if g in chunk_text)
                    key = h["chunk_id"] if not ok else next(g for g in gold if g in chunk_text and h["doc_id"] == chunk_text[g]["doc_id"])
                if key in seen:  # passage emas yang sama tidak dihitung dua kali
                    rel.append(0)
                    continue
                seen.add(key)
                rel.append(1 if ok else 0)
            rows.append(metrics(rel, len(gold)))
        res[name] = {k: round(statistics.mean(r[k] for r in rows), 3) for k in rows[0]}
        res[name].update(n=len(rows), ctx_chars_top5=int(statistics.mean(ctx)), n_chunks=len(c.variants[var]["chunks"]),
                         latency_ms=int(1000 * statistics.mean(lat)))
    os.makedirs("results", exist_ok=True)
    json.dump(res, open(f"results/retrieval_{SPLIT}{SUFFIX}.json", "w"), indent=1)
    cols = ["recall@5", "recall@10", "ndcg@10", "mrr@10", "ctx_chars_top5", "n_chunks", "latency_ms"]
    md = f"| sistem | {' | '.join(cols)} |\n|---|{'---|' * len(cols)}\n" + "\n".join(
        f"| {n} | {' | '.join(str(v[c]) for c in cols)} |" for n, v in res.items())
    open(f"results/retrieval_{SPLIT}{SUFFIX}.md", "w", encoding="utf-8").write(f"n query = {len(items)} (qrels: {QRELS})\n\n{md}\n")
    print(md)


if __name__ == "__main__":
    main()

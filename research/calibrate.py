"""Retrieval app (BM25 + filter waktu, tanpa/dengan rerank) dan kalibrasi ambang kecukupan bukti. Tanpa LLM.
Ambang dipilih di DEV saja; test hanya dilaporkan.  Jalankan: python calibrate.py -> results/app_retrieval.md"""
import json, math, os, statistics, sys
sys.path.insert(0, os.path.join("ir-joko", "backend"))
from app import pipeline, rag  # noqa: E402

c = rag.corpus()
items = [json.loads(l) for l in open("benchmark/items.jsonl", encoding="utf-8")]


def run(split, use_rerank):
    rows, scores = [], []
    for it in (i for i in items if i["split"] == split):
        hits = c.search(it["question"], "hybrid", it["as_of"] or "2026-11-28", k=pipeline.POOL)
        if use_rerank:
            hits = pipeline.rerank(it["question"], hits)
        scores.append((c.coverage(it["question"], hits[:5]), it["answerable"]))
        gold = {q["passage_id"] for q in it["qrels"]}
        if it["answerable"] and gold:
            rel = [1 if h["chunk_id"] in gold else 0 for h in hits[:10]]
            dcg = sum(r / math.log2(i + 2) for i, r in enumerate(rel))
            ideal = sum(1 / math.log2(i + 2) for i in range(min(len(gold), 10)))
            rows.append((sum(rel[:5]) / len(gold), sum(rel) / len(gold), dcg / ideal,
                         next((1 / (i + 1) for i, r in enumerate(rel) if r), 0.0)))
    return [round(statistics.mean(r[i] for r in rows), 3) for i in range(4)] + [len(rows)], scores


def gate(scores, t):
    """(akurasi seimbang, porsi tak terjawab yang ditahan, porsi terjawab yang keliru ditahan)"""
    pos = [s < t for s, a in scores if a]
    neg = [s < t for s, a in scores if not a]
    held, wrong = statistics.mean(neg), statistics.mean(pos)
    return (held + 1 - wrong) / 2, round(held, 3), round(wrong, 3)


out = ["| split | rerank | Recall@5 | Recall@10 | nDCG@10 | MRR@10 | n |", "|---|---|---|---|---|---|---|"]
dev_scores = None
for split in ("dev", "test"):
    for rr in (False, True):
        m, scores = run(split, rr)
        out.append(f"| {split} | {'ya' if rr else 'tidak'} | " + " | ".join(map(str, m)) + " |")
        if split == "dev" and rr:
            dev_scores = scores
        if split == "test" and rr:
            test_scores = scores
grid = [round(x / 100, 2) for x in range(15, 91, 5)]
best = max(grid, key=lambda t: (gate(dev_scores, t)[0], -t))
out.append("\n| ambang | split | akurasi seimbang | tak terjawab ditahan | terjawab keliru ditahan |\n|---|---|---|---|---|")
for t in sorted({0.35, 0.5, best}):
    for name, s in (("dev", dev_scores), ("test", test_scores)):
        b, h, w = gate(s, t)
        out.append(f"| {t} | {name} | {b:.3f} | {h} | {w} |")
out.append(f"\nTerbaik di dev: {best}")
os.makedirs("results", exist_ok=True)
open("results/app_retrieval.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out))

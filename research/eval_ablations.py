"""Ablation study A3, A5, A6, A7 pada subset test qrels_human.jsonl.
- A3: no-verifier (B3) vs independent verifier + bounded repair (B4)
- A5: B6 without tool calling (B4) vs B6 with tool calling (B6)
- A6: fixed retrieval (B2/B3) vs adaptive retrieval policy (B4)
- A7: 2 level context/token budget (top_k=2 ~2k vs top_k=5 ~6k)
Jalankan dari folder research/:
  python eval_ablations.py [n_answerable=15] [n_unanswerable=10]
"""
import json
import os
import random
import statistics
import sys

sys.path.insert(0, os.path.join("..", "backend"))
from app import pipeline, rag  # noqa: E402
from app.schemas import AskRequest  # noqa: E402

NA, NU = (int(x) for x in (sys.argv[1:3] + ["15", "10"][len(sys.argv[1:3]):]))
random.seed(2026)
items = [json.loads(l) for l in open("benchmark/qrels_human.jsonl", encoding="utf-8")]
test = [i for i in items if i["split"] == "test"]
sample = random.sample([i for i in test if i["answerable"]], NA) + random.sample(
    [i for i in test if not i["answerable"]], NU
)


def run_cfg(cfg: str, label: str) -> dict:
    verdict_ok, false_conf, ev_rec, cit_prec, lat = [], [], [], [], []
    for it in sample:
        x = pipeline.ask(AskRequest(question=it["question"], as_of=it["as_of"], config=cfg))
        gold_docs = {q["doc_id"] for q in it["qrels"]}
        cited = {c.doc_id for c in x.citations}
        verdict_ok.append((x.verdict == "supported") == it["answerable"])
        false_conf.append((x.verdict == "supported") and not it["answerable"])
        if gold_docs:
            ev_rec.append(len(gold_docs & cited) / len(gold_docs))
            cit_prec.append(len(gold_docs & cited) / len(cited) if cited else 0.0)
        lat.append(x.latency_ms / 1000)
    return {
        "ablation": label,
        "cfg": cfg,
        "verdict_acc": round(statistics.mean(verdict_ok), 3),
        "false_conf": round(statistics.mean(false_conf), 3),
        "ev_recall": round(statistics.mean(ev_rec or [0]), 3),
        "cit_prec": round(statistics.mean(cit_prec or [0]), 3),
        "latency_s": round(statistics.mean(lat), 3),
    }


def run_budget(k: int, label: str) -> dict:
    c = rag.corpus()
    ev_rec, ctx_chars = [], []
    for it in sample:
        hits = c.search(it["question"], mode="hybrid", as_of=it["as_of"] or "", k=k)
        gold_docs = {q["doc_id"] for q in it["qrels"]}
        cited = {h["doc_id"] for h in hits}
        if gold_docs:
            ev_rec.append(len(gold_docs & cited) / len(gold_docs))
        ctx_chars.append(sum(len(h["text"]) for h in hits))
    return {
        "ablation": label,
        "cfg": f"top_k={k}",
        "verdict_acc": "-",
        "false_conf": "-",
        "ev_recall": round(statistics.mean(ev_rec or [0]), 3),
        "cit_prec": "-",
        "latency_s": f"ctx={round(statistics.mean(ctx_chars))}ch",
    }


def main():
    rows = [
        run_cfg("B3", "A3: no-verifier (B3)"),
        run_cfg("B4", "A3: verifier+repair (B4)"),
        run_cfg("B4", "A5: without-tool (B4)"),
        run_cfg("B6", "A5: with-tool (B6)"),
        run_cfg("B2", "A6: fixed-retrieval (B2)"),
        run_cfg("B4", "A6: adaptive-retrieval (B4)"),
        run_budget(2, "A7: budget-low (~2k)"),
        run_budget(5, "A7: budget-high (~6k)"),
    ]
    os.makedirs("results", exist_ok=True)
    json.dump(rows, open("results/ablations.json", "w", encoding="utf-8"), indent=1)
    lines = [
        f"n = {NA} terjawab + {NU} tak terjawab (qrels_human.jsonl)",
        "",
        "| ablation | config | verdict_acc | false_conf | ev_recall | cit_prec | latency / ctx |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(
            f"| {r['ablation']} | {r['cfg']} | {r['verdict_acc']} | {r['false_conf']} | {r['ev_recall']} | {r['cit_prec']} | {r['latency_s']} |"
        )
    md = "\n".join(lines) + "\n"
    open("results/ablations.md", "w", encoding="utf-8").write(md)
    print(md)


if __name__ == "__main__":
    main()

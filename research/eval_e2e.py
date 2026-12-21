"""Evaluasi end-to-end B0-B4 pada subset test, 3 run independen per konfigurasi.
Metrik: verdict_acc (supported <=> answerable), false_confident (supported padahal tak terjawab), evidence_recall dan
citation_precision (tingkat dokumen vs qrels), token-F1 jawaban vs jawaban draf (kasar; label silver), latensi.
Jawaban mentah, token, dan trace dicatat per item. Hasil: results/e2e_agy.json, e2e_agy.md, run_manifest_agy.json.
Jalankan: python eval_e2e.py [n_answerable=30] [n_unanswerable=15] [runs=3]"""
import concurrent.futures as cf, hashlib, json, os, random, re, statistics, sys
sys.path.insert(0, os.path.join("..", "backend"))
from app import pipeline  # noqa: E402
from app.schemas import AskRequest  # noqa: E402

NA, NU, RUNS = (int(x) for x in (sys.argv[1:4] + ["30", "15", "3"][len(sys.argv[1:4]):]))
CFGS = ["B0", "B1", "B2", "B3", "B4", "B6"]  # B5 butuh model berbobot terbuka, tidak tersedia lewat agy
random.seed(2026)
items = [json.loads(l) for l in open("benchmark/qrels_human.jsonl", encoding="utf-8")]
test = [i for i in items if i["split"] == "test"]
sample = random.sample([i for i in test if i["answerable"]], NA) + random.sample([i for i in test if not i["answerable"]], NU)
tk = lambda t: re.findall(r"\w+", t.lower())


def f1(p, g):
    p, g = tk(p), tk(g)
    common = sum((min(p.count(w), g.count(w)) for w in set(p)))
    return 0.0 if not common else 2 * common / (len(p) + len(g))


def run(job):
    it, cfg, r = job
    try:
        x = pipeline.ask(AskRequest(question=it["question"], as_of=it["as_of"], config=cfg))
    except Exception as e:  # noqa: BLE001
        return dict(qid=it["qid"], cfg=cfg, run=r, error=repr(e)[:150])
    if x.effective_config != cfg:  # mis. B5 tanpa adapter jatuh ke B4: jangan dilaporkan sebagai B5
        return dict(qid=it["qid"], cfg=cfg, run=r, error=f"fallback ke {x.effective_config}")
    failed = [t for t in x.trace if t.startswith("llm gagal")]
    if failed:  # LLM tidak jalan: jangan dinilai sebagai jawaban
        return dict(qid=it["qid"], cfg=cfg, run=r, error=failed[0][:150], trace=x.trace)
    gold_docs = {q["doc_id"] for q in it["qrels"]}
    cited = {c.doc_id for c in x.citations}
    return dict(qid=it["qid"], cfg=cfg, run=r, answer=x.answer, tokens=x.tokens, trace=x.trace, verdict_ok=(x.verdict == "supported") == it["answerable"],
                false_conf=(x.verdict == "supported") and not it["answerable"],
                ev_recall=(len(gold_docs & cited) / len(gold_docs)) if gold_docs else None,
                cit_prec=(len(gold_docs & cited) / len(cited)) if gold_docs and cited else (0.0 if gold_docs else None),
                f1=f1(x.answer, it["answer"]) if it["answerable"] else None, latency=x.latency_ms / 1000)


jobs = [(it, c, r) for r in range(1, RUNS + 1) for c in CFGS for it in sample]
os.makedirs("results", exist_ok=True)
# checkpoint per item (khusus model + versi prompt ini); jalankan ulang = lanjutkan, item error diulang
CKPT = f"results/e2e_ckpt_{pipeline.llm.MODEL}_{pipeline.prompt_version()}.jsonl"
done = {}
if os.path.exists(CKPT):
    for line in open(CKPT, encoding="utf-8"):
        x = json.loads(line)
        done[x["qid"], x["cfg"], x["run"]] = x
todo = [j for j in jobs if (j[0]["qid"], j[1], j[2]) not in done]
print(f"{len(jobs)} item, {len(jobs) - len(todo)} sudah ada", flush=True)
streak = 0
with cf.ThreadPoolExecutor(int(os.environ.get("AGY_CONCURRENCY", "3"))) as ex, open(CKPT, "a", encoding="utf-8") as ck:
    for n, f in enumerate(cf.as_completed([ex.submit(run, j) for j in todo]), 1):
        x = f.result()
        done[x["qid"], x["cfg"], x["run"]] = x
        if "error" in x:
            streak += 1
            print("error:", x["cfg"], x["qid"], x["error"], flush=True)
            if streak >= 20:  # kuota habis / agy rusak: berhenti, lanjutkan nanti
                ex.shutdown(cancel_futures=True)
                sys.exit("berhenti: 20 error berturut-turut")
        else:
            streak = 0
            ck.write(json.dumps(x, ensure_ascii=False) + "\n")
            ck.flush()
        if n % 20 == 0:
            print(f"{n}/{len(todo)}", flush=True)
rows = [done[j[0]["qid"], j[1], j[2]] for j in jobs]
json.dump(rows, open("results/e2e_agy.json", "w"), indent=1)
m = lambda xs: [x for x in xs if x is not None]
summ, lines = {}, ["| config | verdict_acc | false_confident | evidence_recall | citation_precision | F1 (silver) | latensi s | error |", "|---|---|---|---|---|---|---|---|"]
for c in CFGS:
    per_run = []
    for r in range(1, RUNS + 1):
        sub = [x for x in rows if x["cfg"] == c and x["run"] == r and "error" not in x]
        per_run.append({k: statistics.mean(m([x[k] for x in sub]) or [0]) for k in ("verdict_ok", "false_conf", "ev_recall", "cit_prec", "f1", "latency")})
    summ[c] = {k: (round(statistics.mean(p[k] for p in per_run), 3), round(statistics.pstdev(p[k] for p in per_run), 3)) for k in per_run[0]}
    summ[c]["errors"] = sum(1 for x in rows if x["cfg"] == c and "error" in x)
    lines.append(f"| {c} | " + " | ".join(f"{summ[c][k][0]} ± {summ[c][k][1]}" for k in ("verdict_ok", "false_conf", "ev_recall", "cit_prec", "f1", "latency")) + f" | {summ[c]['errors']} |")
open("results/e2e_agy.md", "w", encoding="utf-8").write(f"n = {NA} terjawab + {NU} tak terjawab, {RUNS} run; mean ± std antar-run\n\n" + "\n".join(lines) + "\n")
json.dump(dict(seed=2026, qids=[i["qid"] for i in sample], runs=RUNS, model=pipeline.llm.MODEL, prompt_version=pipeline.prompt_version(),
               prompt_sha=hashlib.sha256((pipeline.SYSTEM + pipeline.FEWSHOT + pipeline.GUARD_NOTE).encode()).hexdigest(),
               manifest_sha=hashlib.sha256(open("manifest.csv", "rb").read()).hexdigest()), open("results/run_manifest_agy.json", "w"), indent=1)
print("\n".join(lines))

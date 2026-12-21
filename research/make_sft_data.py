"""Data latih LoRA (B5) dari split TRAIN benchmark: prompt = passage (emas + pengecoh retrieval) + pertanyaan,
target = JSON jawaban bersitasi, atau verdict unknown untuk item tak terjawab. Label masih silver (draf LLM).
Tidak memakai dev/test (cegah kebocoran). Jalankan: python make_sft_data.py -> sft/train.jsonl, sft/dev.jsonl"""
import json, os, random, sys
sys.path.insert(0, os.path.join("ir-joko", "backend"))
from app import pipeline, rag  # noqa: E402

random.seed(7)
c = rag.corpus()
by_id = {ch["chunk_id"]: ch for ch in c.variants["structure"]["chunks"]}
os.makedirs("sft", exist_ok=True)
out = {"train": [], "dev": []}
for line in open("benchmark/items.jsonl", encoding="utf-8"):
    it = json.loads(line)
    if it["split"] not in out:
        continue
    gold = [by_id[q["passage_id"]] for q in it["qrels"] if q["passage_id"] in by_id]
    hits = [h for h in c.search(it["question"], "hybrid", it["as_of"] or "2026-11-21", k=6, temporal=False)
            if h["chunk_id"] not in {g["chunk_id"] for g in gold}]
    ps = (gold + hits)[:5] if it["answerable"] else hits[:5]
    random.shuffle(ps)
    if it["answerable"]:
        refs = sorted(i for i, p in enumerate(ps, 1) if p["chunk_id"] in {g["chunk_id"] for g in gold})
        tag = "".join(f"[{r}]" for r in refs)
        tgt = dict(answer=f"{it['answer'].rstrip('.')} {tag}.", claims=[dict(text=it["answer"], citation_refs=refs)],
                   verdict="supported", abstain_reason="")
    else:
        tgt = dict(answer="Informasi ini tidak ditemukan dalam dokumen yang tersedia.", claims=[], verdict="unknown",
                   abstain_reason="Passage tidak memuat jawaban untuk pertanyaan/tanggal ini.")
    prompt = pipeline.build_prompt(it["question"], ps, structured=True)
    out[it["split"]].append({"messages": [{"role": "user", "content": prompt},
                                          {"role": "assistant", "content": json.dumps(tgt, ensure_ascii=False)}]})
for s, rows in out.items():
    with open(f"sft/{s}.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    print(s, len(rows))

"""Evaluasi B4 (base Qwen2.5-1.5B-Instruct) vs B5 (base + LoRA adapter) via transformers + peft.
Menghindari masalah merge/GGUF di Ollama dan sekaligus memenuhi Ablation A4 (no-adapter vs LoRA pada parent B4).
Jalankan dari folder research/:
  python eval_b5_peft.py [n_answerable=30] [n_unanswerable=15]
"""
import json
import os
import random
import re
import statistics
import sys
import time

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

sys.path.insert(0, os.path.join("..", "backend"))
from app import rag  # noqa: E402

NA, NU = (int(x) for x in (sys.argv[1:3] + ["30", "15"][len(sys.argv[1:3]):]))
BASE_MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
ADAPTER_DIR = "adapter"

random.seed(2026)
items = [json.loads(l) for l in open("benchmark/qrels_human.jsonl", encoding="utf-8")]
test = [i for i in items if i["split"] == "test"]
sample = random.sample([i for i in test if i["answerable"]], NA) + random.sample(
    [i for i in test if not i["answerable"]], NU
)

tk = lambda t: re.findall(r"\w+", t.lower())


def f1(p: str, g: str) -> float:
    p_t, g_t = tk(p), tk(g)
    common = sum(min(p_t.count(w), g_t.count(w)) for w in set(p_t))
    return 0.0 if not common else 2 * common / (len(p_t) + len(g_t))


SYSTEM_PROMPT = (
    "Anda adalah asisten kebijakan akademik UB. Jawab hanya berdasarkan kutipan dokumen yang diberikan. "
    "Jawab dalam format JSON: "
    '{"verdict": "supported"|"unknown", "answer": "...", "cited_doc_ids": ["..."]}. '
    'Jika bukti tidak cukup, gunakan verdict "unknown".'
)


def build_prompt(question: str, hits: list) -> str:
    ctx = "\n\n".join(f"[{h['doc_id']}] {h['text'][:600]}" for h in hits[:5])
    return f"Konteks:\n{ctx}\n\nPertanyaan: {question}"


def parse_json_response(text: str) -> dict:
    m = re.search(r"\{.*\}", text, re.S)
    if m:
        try:
            return json.loads(m.group(0))
        except Exception:
            pass
    return {"verdict": "unknown", "answer": text.strip(), "cited_doc_ids": []}


def generate_one(model, tokenizer, prompt: str) -> tuple[dict, float]:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt},
    ]
    text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = tokenizer([text], return_tensors="pt").to(model.device)
    t0 = time.time()
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=384, do_sample=False)
    dt = time.time() - t0
    gen_ids = out[0][inputs.input_ids.shape[1]:]
    raw = tokenizer.decode(gen_ids, skip_special_tokens=True)
    return parse_json_response(raw), dt


def eval_model(model, tokenizer, label: str, contexts: dict) -> list[dict]:
    rows = []
    for it in sample:
        hits = contexts[it["qid"]]
        prompt = build_prompt(it["question"], hits)
        res, dt = generate_one(model, tokenizer, prompt)
        verdict = res.get("verdict", "unknown")
        ans = str(res.get("answer", ""))
        cited = set(str(c) for c in res.get("cited_doc_ids", []))
        gold_docs = {q["doc_id"] for q in it["qrels"]}
        rows.append(
            dict(
                qid=it["qid"],
                cfg=label,
                verdict=verdict,
                answer=ans,
                verdict_ok=(verdict == "supported") == it["answerable"],
                false_conf=(verdict == "supported") and not it["answerable"],
                ev_recall=(len(gold_docs & cited) / len(gold_docs)) if gold_docs else None,
                cit_prec=(len(gold_docs & cited) / len(cited))
                if gold_docs and cited
                else (0.0 if gold_docs else None),
                f1=f1(ans, it["answer"]) if it["answerable"] else None,
                latency=dt,
            )
        )
    return rows


def main():
    print("Mengambil konteks retrieval (sama untuk B4 & B5)...")
    c = rag.corpus()
    contexts = {it["qid"]: c.search(it["question"], mode="hybrid", as_of=it["as_of"] or "") for it in sample}

    print(f"Memuat base model {BASE_MODEL}...")
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    base_model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL,
        torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
        low_cpu_mem_usage=False,
    ).to(device)
    base_model.eval()

    rows_b4 = eval_model(base_model, tokenizer, "B4_base", contexts)

    print(f"Memuat LoRA adapter dari {ADAPTER_DIR}...")
    lora_model = PeftModel.from_pretrained(base_model, ADAPTER_DIR)
    lora_model.eval()

    rows_b5 = eval_model(lora_model, tokenizer, "B5_lora", contexts)

    all_rows = rows_b4 + rows_b5
    os.makedirs("results", exist_ok=True)
    json.dump(all_rows, open("results/b5_peft.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)

    m = lambda xs: [x for x in xs if x is not None]
    lines = [
        f"n = {NA} terjawab + {NU} tak terjawab (qrels_human.jsonl)",
        "",
        "| config | verdict_acc | false_confident | evidence_recall | citation_precision | F1 | latensi s |",
        "|---|---|---|---|---|---|---|",
    ]
    for cfg, sub in [("B4_base", rows_b4), ("B5_lora", rows_b5)]:
        vals = [
            round(statistics.mean(m([x[k] for x in sub]) or [0]), 3)
            for k in ("verdict_ok", "false_conf", "ev_recall", "cit_prec", "f1", "latency")
        ]
        lines.append(f"| {cfg} | " + " | ".join(str(v) for v in vals) + " |")

    md = "\n".join(lines) + "\n"
    open("results/b5_peft.md", "w", encoding="utf-8").write(md)
    print(md)


if __name__ == "__main__":
    main()

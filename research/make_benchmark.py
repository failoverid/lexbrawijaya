"""
Bangun benchmark use case A (Academic Policy Intelligence): query + qrels + split.

Jenis item:
  single      : satu Pasal menjawab pertanyaan
  multi       : perlu peraturan perubahan + peraturan dasar (2 passage)
  temporal    : pertanyaan sama dengan as_of sebelum/sesudah peraturan lama dicabut (jawaban beda)
  unanswerable: topik di luar korpus, atau as_of sebelum dokumen berlaku (qrels kosong)

PENTING: label di sini "silver" (draf LLM + konstruksi dari korpus), bukan gold. Setiap item
ditandai needs_human_review=True dan harus dianotasi buta oleh 2 orang (lihat make_annotation.py).
Split per DOKUMEN (hash doc_id) supaya passage test tidak ada di train/dev.

Jalankan: python make_benchmark.py            (butuh `agy`, ~20-40 menit)
"""
import concurrent.futures as cf
import csv
import hashlib
import json
import os
import random
import re
import subprocess
import tempfile
from datetime import date, timedelta

random.seed(13)
OUT = "benchmark"
AGY = os.environ.get("AGY_BIN", "agy")
ACADEMIC = re.compile(r"mahasiswa|akademik|pendidikan|studi|cuti|skripsi|tugas akhir|beasiswa|etik|penerimaan|kuliah|"
                      r"wisuda|ujian|dosen|doktor|magister|sarjana|norma|kurikulum|kelulusan|yudisium|plagiasi", re.I)
TARGET = {  # jumlah draf per split: single, multi, temporal(pasangan), unanswerable-topik, unanswerable-waktu
    "train": (100, 20, 10, 15, 5), "dev": (35, 8, 5, 6, 3), "test": (60, 15, 12, 15, 8)}


def split_of(doc_id):
    h = int(hashlib.sha256(doc_id.encode()).hexdigest(), 16) % 100
    return "train" if h < 50 else "dev" if h < 70 else "test"


def read_jsonl(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(x) for x in f]


def agy_json(prompt):
    for _ in range(2):
        try:
            with tempfile.TemporaryDirectory() as tmp:
                r = subprocess.run([AGY, "-p", prompt, "--output-format", "text", "--effort", "low", "--sandbox"],
                                   capture_output=True, text=True, encoding="utf-8", timeout=420, cwd=tmp)
            m = re.search(r"[\[{].*[\]}]", r.stdout, re.S)
            if m:
                return json.loads(m.group(0))
        except Exception:
            pass
    return None


def sec(c):
    return f"{c['title']} No. {c['number']}/{c['year']}, {c.get('bab', '')} {c.get('pasal', '')}".strip()


RULES = ("Aturan: pertanyaan berbahasa Indonesia natural seperti mahasiswa/dosen bertanya, TANPA menyebut nomor pasal, "
         "nomor/tahun peraturan, atau menyalin kalimat passage mentah. Jawaban singkat (1-2 kalimat) dan hanya dari passage.")


def gen_single(chunks):
    ps = "\n\n".join(f"[{i}] {sec(c)}\n{c['content'][:1200]}" for i, c in enumerate(chunks))
    out = agy_json(f"{RULES}\nUntuk SETIAP passage buat 1 pertanyaan yang hanya terjawab oleh passage itu.\n{ps}\n"
                   'Balas HANYA JSON array: [{"i": 0, "question": "...", "answer": "..."}]') or []
    res = []
    for o in out:
        if isinstance(o, dict) and isinstance(o.get("i"), int) and 0 <= o["i"] < len(chunks) and len(o.get("question", "")) > 15:
            c = chunks[o["i"]]
            res.append(dict(type="single", question=o["question"], answer=o.get("answer", ""), as_of=None, answerable=True,
                            qrels=[dict(doc_id=c["doc_id"], passage_id=c["chunk_id"], rel=2)]))
    return res


def gen_multi(pairs):
    ps = "\n\n".join(f"KASUS {i}\nPERATURAN DASAR: {sec(b)}\n{b['content'][:900]}\nPERUBAHAN: {sec(a)}\n{a['content'][:900]}"
                     for i, (b, a) in enumerate(pairs))
    out = agy_json(f"{RULES}\nUntuk SETIAP kasus buat 1 pertanyaan yang butuh KEDUA passage (ketentuan setelah perubahan).\n{ps}\n"
                   'Balas HANYA JSON array: [{"i": 0, "question": "...", "answer": "..."}]') or []
    res = []
    for o in out:
        if isinstance(o, dict) and isinstance(o.get("i"), int) and 0 <= o["i"] < len(pairs) and len(o.get("question", "")) > 15:
            b, a = pairs[o["i"]]
            res.append(dict(type="multi", question=o["question"], answer=o.get("answer", ""), as_of=None, answerable=True,
                            qrels=[dict(doc_id=b["doc_id"], passage_id=b["chunk_id"], rel=2),
                                   dict(doc_id=a["doc_id"], passage_id=a["chunk_id"], rel=2)]))
    return res


def gen_temporal(triples):
    """triples: (chunk_lama, chunk_baru, tanggal_berlaku_baru). Dua item per kasus: sebelum dan sesudah tanggal itu."""
    ps = "\n\n".join(f"KASUS {i}\nATURAN LAMA: {sec(o)}\n{o['content'][:900]}\nATURAN BARU: {sec(n)}\n{n['content'][:900]}"
                     for i, (o, n, _) in enumerate(triples))
    out = agy_json(f"{RULES}\nUntuk SETIAP kasus buat 1 pertanyaan tentang topik yang sama yang jawabannya BERBEDA menurut "
                   "aturan lama dan baru. Beri jawaban menurut masing-masing.\n" + ps +
                   '\nBalas HANYA JSON array: [{"i": 0, "question": "...", "answer_old": "...", "answer_new": "..."}]') or []
    res = []
    for o in out:
        if isinstance(o, dict) and isinstance(o.get("i"), int) and 0 <= o["i"] < len(triples) and len(o.get("question", "")) > 15:
            old, new, eff = triples[o["i"]]
            d = date.fromisoformat(eff)
            res.append(dict(type="temporal", question=o["question"], answer=o.get("answer_old", ""),
                            as_of=(d - timedelta(days=1)).isoformat(), answerable=True,
                            qrels=[dict(doc_id=old["doc_id"], passage_id=old["chunk_id"], rel=2)]))
            res.append(dict(type="temporal", question=o["question"], answer=o.get("answer_new", ""),
                            as_of=eff, answerable=True, qrels=[dict(doc_id=new["doc_id"], passage_id=new["chunk_id"], rel=2)]))
    return res


def gen_unanswerable_topic(n):
    out = agy_json(f"Buat {n} pertanyaan realistis yang mungkin ditanyakan sivitas akademika Universitas Brawijaya tetapi TIDAK diatur "
                   "dalam Peraturan Rektor (mis. kebijakan universitas lain, gaji pribadi, urusan parkir kota, harga kantin, "
                   "detail teknis software). Bahasa Indonesia natural. Balas HANYA JSON array string.") or []
    return [dict(type="unanswerable", question=q, answer="", as_of=None, answerable=False, qrels=[])
            for q in out if isinstance(q, str) and len(q) > 15]


def main():
    os.makedirs(OUT, exist_ok=True)
    docs = {r["product_id"]: r for r in csv.DictReader(open("manifest.csv", encoding="utf-8")) if not r["duplicate_of"]}
    chunks = read_jsonl("corpus_chunks_structure.jsonl")
    by_doc = {}
    for c in chunks:
        by_doc.setdefault(c["doc_id"], []).append(c)
    key = {(d["number"], d["year"]): p for p, d in docs.items()}

    def usable(c):
        d = docs.get(c["doc_id"])
        return (c["section"] == "Pasal" and 250 <= len(c["content"]) <= 1300 and d and d["doc_type"] == "peraturan"
                and ACADEMIC.search(d["title"] + " " + c["title"]) and d["effective_date"])

    pool = {s: [] for s in TARGET}
    for c in chunks:
        if usable(c):
            pool[split_of(c["doc_id"])].append(c)
    # pasangan multi-hop: Pasal I peraturan perubahan + Pasal dasar yang disebut "Pasal N ... diubah"
    multi = {s: [] for s in TARGET}
    for pid, d in docs.items():
        if not d["amends"] or not d["effective_date"]:
            continue
        n, y = d["amends"].split("/")
        base = key.get((n, y))
        for a in by_doc.get(pid, []):
            m = re.search(r"Pasal\s+(\d+)\s+(?:diubah|dihapus|disisipkan)", a["content"])
            if a["section"] == "Pasal" and m and base:
                b = next((x for x in by_doc.get(base, []) if x["pasal"] == f"Pasal {m.group(1)}"), None)
                if b and len(a["content"]) < 1500 and split_of(base) == split_of(pid):  # satu split saja, cegah kebocoran
                    multi[split_of(pid)].append((b, a))
    # kasus temporal: Pasal dokumen lama dengan kemiripan token tertinggi di dokumen pencabut
    tok = lambda t: set(re.findall(r"[a-z]{4,}", t.lower()))
    temporal = {s: [] for s in TARGET}
    for pid, d in docs.items():
        for ref in filter(None, d["revoked_by"].split(";")):
            n, y = ref.split("/")
            rp = key.get((n, y))
            if not rp or split_of(rp) != split_of(pid) or not d["effective_date"] or not docs[rp]["effective_date"] or docs[rp]["effective_date"] <= d["effective_date"]:
                continue
            olds = [c for c in by_doc.get(pid, []) if usable(c)]
            news = [c for c in by_doc.get(rp, []) if c["section"] == "Pasal" and len(c["content"]) < 1300]
            best = max(((len(tok(o["content"]) & tok(nw["content"])) / (len(tok(o["content"]) | tok(nw["content"])) or 1), o, nw)
                        for o in olds for nw in news), default=None, key=lambda x: x[0])
            if best and best[0] > 0.25 and best[1]["content"] != best[2]["content"]:
                temporal[split_of(pid)].append((best[1], best[2], docs[rp]["effective_date"]))

    jobs = []  # (split, fn, args)
    for s, (ns, nm, nt, nu, nw) in TARGET.items():
        random.shuffle(pool[s])
        sample = pool[s][: int(ns * 1.3)]
        jobs += [(s, gen_single, (sample[i:i + 5],)) for i in range(0, len(sample), 5)]
        mp = random.sample(multi[s], min(len(multi[s]), int(nm * 1.2)))
        jobs += [(s, gen_multi, (mp[i:i + 4],)) for i in range(0, len(mp), 4)]
        tp = random.sample(temporal[s], min(len(temporal[s]), int(nt * 1.2)))
        jobs += [(s, gen_temporal, (tp[i:i + 3],)) for i in range(0, len(tp), 3)]
        jobs.append((s, gen_unanswerable_topic, (int(nu * 1.3),)))
    print(len(jobs), "panggilan agy;", {s: (len(pool[s]), len(multi[s]), len(temporal[s])) for s in TARGET}, flush=True)

    items = []
    with cf.ThreadPoolExecutor(3) as ex:
        futs = {ex.submit(fn, *a): (s, fn.__name__) for s, fn, a in jobs}
        for n, f in enumerate(cf.as_completed(futs), 1):
            s, name = futs[f]
            for it in f.result() or []:
                items.append({**it, "split": s})
            print(f"{n}/{len(jobs)} {name} -> total {len(items)}", flush=True)

    # unanswerable-waktu: as_of sebelum dokumen berlaku, dari item single yang sudah ada
    for s, (_, _, _, _, nw) in TARGET.items():
        for it in random.sample([i for i in items if i["split"] == s and i["type"] == "single"], nw):
            d = docs[it["qrels"][0]["doc_id"]]
            items.append({**it, "type": "unanswerable", "answerable": False, "qrels": [], "answer": "",
                          "as_of": (date.fromisoformat(d["effective_date"]) - timedelta(days=400)).isoformat(),
                          "note": "as_of sebelum dokumen sumber berlaku"})

    # dedup: pertanyaan identik atau Jaccard token > 0.8
    kept, sigs = [], []
    for it in items:
        t = set(re.findall(r"\w+", it["question"].lower()))
        if any(it["as_of"] == o["as_of"] and len(t & u) / (len(t | u) or 1) > 0.8 for o, u in zip(kept, sigs)):
            continue
        kept.append(it)
        sigs.append(t)
    for n, it in enumerate(kept, 1):
        it.update(qid=f"Q{n:04d}", label_source="llm-draft", needs_human_review=True)
    with open(f"{OUT}/items.jsonl", "w", encoding="utf-8") as f:
        for it in kept:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    man = {"dibuang_duplikat": len(items) - len(kept), "agy_calls": len(jobs)}
    for s in TARGET:
        sub = [i for i in kept if i["split"] == s]
        h = hashlib.sha256("\n".join(json.dumps(i, ensure_ascii=False, sort_keys=True) for i in sub).encode()).hexdigest()
        man[s] = dict(n=len(sub), sha256=h, by_type={t: sum(i["type"] == t for i in sub) for t in {i["type"] for i in sub}})
    man["split_docs"] = {s: sorted({q["doc_id"] for i in kept if i["split"] == s for q in i["qrels"]}) for s in TARGET}
    leak = set(man["split_docs"]["train"]) & set(man["split_docs"]["test"]) | set(man["split_docs"]["dev"]) & set(man["split_docs"]["test"])
    assert not leak, f"dokumen bocor antar split: {leak}"
    json.dump(man, open(f"{OUT}/split_manifest.json", "w", encoding="utf-8"), indent=1)
    print({k: v for k, v in man.items() if k != "split_docs"})


if __name__ == "__main__":
    main()

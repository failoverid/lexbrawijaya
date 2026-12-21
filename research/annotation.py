"""
Blind Annotation 2 orang + agreement + adjudication untuk benchmark/items.jsonl.

  python annotation.py export            -> annotation/annotator_A.csv, annotator_B.csv (kolom label kosong, urutan beda)
  python annotation.py agree             -> annotation/agreement.json, disagreement_log.csv, adjudication.csv
  python annotation.py apply             -> benchmark/qrels_human.jsonl (hanya item yang sudah beradjudikasi)

Anotator mengisi: answerable (ya/tidak), relevant (nomor kandidat, mis. "1,3"; kosong jika tidak ada), notes.
Anotator TIDAK melihat jawaban draf maupun label silver.
"""
import csv
import json
import os
import random
import sys

A = "annotation"
FIELDS = ["qid", "question", "as_of", "candidates", "answerable", "relevant", "notes"]


def items():
    return [json.loads(l) for l in open("benchmark/items.jsonl", encoding="utf-8")]


def kappa(a, b):
    """Cohen's kappa untuk dua daftar label."""
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    cats = set(a) | set(b)
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def export(splits=("dev", "test")):
    sys.path.insert(0, os.path.join("ir-joko", "backend"))
    from app import rag  # noqa: E402
    c = rag.corpus()
    os.makedirs(A, exist_ok=True)
    rows, cands = [], {}
    for it in items():
        if it["split"] not in splits:
            continue
        as_of = it["as_of"] or "2026-11-21"
        pool = {q["passage_id"]: next(ch for ch in c.variants["structure"]["chunks"] if ch["chunk_id"] == q["passage_id"])
                for q in it["qrels"]}
        for p in c.search(it["question"], "hybrid", as_of, k=5, temporal=False):
            if len(pool) >= 6:
                break
            pool.setdefault(p["chunk_id"], p)
        ordered = sorted(pool.values(), key=lambda x: x["chunk_id"])  # urutan tidak membocorkan gold
        cands[it["qid"]] = [p["chunk_id"] for p in ordered]
        text = "\n".join(f"[{i}] ({p['title']} No. {p['number']}/{p['year']}, {p['bab']} {p['pasal']}) {p['content'][:500]}"
                         for i, p in enumerate(ordered, 1)).replace("\n\n", "\n")
        rows.append(dict(qid=it["qid"], question=it["question"], as_of=it["as_of"] or "", candidates=text,
                         answerable="", relevant="", notes=""))
    json.dump(cands, open(f"{A}/candidates.json", "w"), indent=0)
    for name, seed in (("A", 1), ("B", 2)):
        random.Random(seed).shuffle(rows)
        with open(f"{A}/annotator_{name}.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(rows)
    print(len(rows), "item ->", A)


def load(name):
    return {r["qid"]: r for r in csv.DictReader(open(f"{A}/annotator_{name}.csv", encoding="utf-8-sig")) if r["answerable"].strip()}


def sel(s):
    return frozenset(x.strip() for x in s.replace(";", ",").split(",") if x.strip())


def agree():
    a, b = load("A"), load("B")
    common = sorted(set(a) & set(b))
    assert common, "belum ada item yang dilabeli kedua anotator"
    la = [a[q]["answerable"].strip().lower() for q in common]
    lb = [b[q]["answerable"].strip().lower() for q in common]
    jac = []
    log = []
    for q in common:
        sa, sb = sel(a[q]["relevant"]), sel(b[q]["relevant"])
        jac.append(len(sa & sb) / (len(sa | sb) or 1))
        if a[q]["answerable"].strip().lower() != b[q]["answerable"].strip().lower() or sa != sb:
            log.append(dict(qid=q, question=a[q]["question"], A_answerable=a[q]["answerable"], A_relevant=a[q]["relevant"],
                            B_answerable=b[q]["answerable"], B_relevant=b[q]["relevant"], final_answerable="", final_relevant="",
                            resolution_notes=""))
    res = dict(n=len(common), kappa_answerable=round(kappa(la, lb), 3), mean_jaccard_relevant=round(sum(jac) / len(jac), 3),
               disagreements=len(log))
    json.dump(res, open(f"{A}/agreement.json", "w"), indent=1)
    for fn in ("disagreement_log.csv", "adjudication.csv"):
        with open(f"{A}/{fn}", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(log[0]) if log else ["qid"])
            w.writeheader()
            w.writerows(log)
    print(res)


def apply():
    cands = json.load(open(f"{A}/candidates.json"))
    a, b = load("A"), load("B")
    adj = {r["qid"]: r for r in csv.DictReader(open(f"{A}/adjudication.csv", encoding="utf-8-sig")) if r.get("final_answerable", "").strip()}
    out = []
    for it in items():
        q = it["qid"]
        if q not in a or q not in b:
            continue
        if q in adj:
            ans, rel, src = adj[q]["final_answerable"], adj[q]["final_relevant"], "adjudicated"
        elif a[q]["answerable"].strip().lower() == b[q]["answerable"].strip().lower() and sel(a[q]["relevant"]) == sel(b[q]["relevant"]):
            ans, rel, src = a[q]["answerable"], a[q]["relevant"], "agreed"
        else:
            continue  # belum diadjudikasi
        qr = [dict(doc_id=cands[q][int(i) - 1].split("_")[1], passage_id=cands[q][int(i) - 1], rel=2) for i in sel(rel)]
        out.append({**it, "answerable": ans.strip().lower() == "ya", "qrels": qr, "label_source": f"human-{src}", "needs_human_review": False})
    with open("benchmark/qrels_human.jsonl", "w", encoding="utf-8") as f:
        for o in out:
            f.write(json.dumps(o, ensure_ascii=False) + "\n")
    print(len(out), "item berlabel manusia")


if __name__ == "__main__":
    assert abs(kappa(list("yyyn"), list("yyyn")) - 1) < 1e-9 and kappa(list("yn"), list("ny")) < 0  # self-check
    {"export": export, "agree": agree, "apply": apply}[sys.argv[1]]()

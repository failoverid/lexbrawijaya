"""Perbaiki as_of item answerable yang dokumen emasnya sudah dicabut per hari ini.
Tanpa as_of, filter waktu B3 menyingkirkan dokumen emas (kesalahan desain benchmark, bukan retrieval).
Aturan: as_of = tanggal berlaku terbaru di antara dokumen emas (tanggal itu dokumen-dokumen tsb masih berlaku).
Menulis ulang benchmark/items.jsonl dan hash split_manifest.json. Jalankan sekali."""
import csv, hashlib, json
from datetime import date

docs = {r["product_id"]: r for r in csv.DictReader(open("manifest.csv", encoding="utf-8"))}
key = {(d["number"], d["year"]): p for p, d in docs.items() if not d["duplicate_of"]}


def valid(pid, on):
    d = docs[pid]
    if d["effective_date"] and d["effective_date"] > on:
        return False
    for ref in filter(None, d["revoked_by"].split(";")):
        rp = key.get(tuple(ref.split("/")))
        if rp and docs[rp]["effective_date"] and docs[rp]["effective_date"] <= on:
            return False
    return True


items = [json.loads(l) for l in open("benchmark/items.jsonl", encoding="utf-8")]
today, fixed, bad = date.today().isoformat(), 0, 0
for it in items:
    if not (it["answerable"] and it["as_of"] is None and it["qrels"]):
        continue
    ids = [q["doc_id"] for q in it["qrels"]]
    if all(valid(p, today) for p in ids):
        continue
    on = max(docs[p]["effective_date"] for p in ids)
    if all(valid(p, on) for p in ids):
        it["as_of"], it["note"], fixed = on, "as_of disesuaikan: dokumen emas sudah dicabut per hari ini", fixed + 1
    else:
        bad += 1
        it["note"] = "dokumen emas tidak valid pada tanggal manapun yang konsisten; tinjau manual"
with open("benchmark/items.jsonl", "w", encoding="utf-8") as f:
    f.writelines(json.dumps(i, ensure_ascii=False) + "\n" for i in items)
man = json.load(open("benchmark/split_manifest.json"))
for s in ("train", "dev", "test"):
    sub = [i for i in items if i["split"] == s]
    man[s]["sha256"] = hashlib.sha256("\n".join(json.dumps(i, ensure_ascii=False, sort_keys=True) for i in sub).encode()).hexdigest()
man["catatan"] = f"as_of disesuaikan untuk {fixed} item (fix_benchmark_asof.py); {bad} item perlu tinjauan manual"
json.dump(man, open("benchmark/split_manifest.json", "w", encoding="utf-8"), indent=1)
print("disesuaikan:", fixed, "| perlu tinjauan:", bad)

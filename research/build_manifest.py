"""
Bangun manifest.csv (source register) dari PDF di drive/Dokumen IR.

Kolom: file, product_id, number, year, title, pages, chars, sha256, duplicate_of,
       effective_date, amends, revoked_by, status, status_source

Aturan:
- duplicate_of: file lain dengan SHA-256 identik (yang pertama urut nama dipertahankan).
- amends: peraturan dasar "Perubahan atas ... Nomor N Tahun Y" (dari judul/teks awal).
- revoked_by: dokumen lain yang kalimat pencabutannya menyebut nomor+tahun dokumen ini.
- status: dicabut | diubah | berlaku | scan (tanpa teks). Berbasis regex, bukan hukum final.
Jalankan: python build_manifest.py
"""
import csv
import hashlib
import os
import re
from collections import defaultdict

import fitz

D = os.path.join("drive", "Dokumen IR")
OUT = "manifest.csv"
FN = re.compile(r"^PR_(\d{4})_(\d+[A-Za-z]*)_(\d+)_(.*)\.pdf$")
BULAN = {b: i for i, b in enumerate(
    "januari februari maret april mei juni juli agustus september oktober november desember".split(), 1)}
DATE = r"(\d{1,2})\s+(" + "|".join(BULAN) + r")\s+(\d{4})"
REF = re.compile(r"Nomor\s+(\d+[A-Za-z]*)\s+Tahun\s+(\d{4})", re.I)


def iso(m):
    return f"{m.group(3)}-{BULAN[m.group(2).lower()]:02d}-{int(m.group(1)):02d}"


def effective_date(text):
    # "mulai berlaku pada tanggal diundangkan" tidak punya tanggal sendiri -> pakai tanggal ditetapkan
    m = re.search(r"mulai\s+berlaku\s+(?:pada\s+)?tanggal\s+" + DATE, text, re.I)
    if m:
        return iso(m)
    m = re.search(r"Ditetapkan\s+di\s+\w+\s+pada\s+tanggal\s+" + DATE, text, re.I)
    return iso(m) if m else ""


def revoked_refs(text, self_key):
    """Pasangan (nomor, tahun) yang disebut di kalimat pencabutan."""
    out = set()
    for m in re.finditer(r"dicabut|mencabut|tidak\s+berlaku", text, re.I):
        win = text[max(0, m.start() - 350):m.end() + 350]
        if re.search(r"\bdiubah\b|\bmengubah\b", win, re.I) and not re.search(r"mencabut|dicabut", win, re.I):
            continue
        for r in REF.finditer(win):
            if (r.group(1), r.group(2)) != self_key:
                out.add((r.group(1), r.group(2)))
    return out


def main():
    rows, by_hash = [], defaultdict(list)
    for f in sorted(os.listdir(D)):
        m = FN.match(f)
        if not m:
            continue
        year, num, pid, title = m.groups()
        path = os.path.join(D, f)
        with open(path, "rb") as fh:
            h = hashlib.sha256(fh.read()).hexdigest()
        doc = fitz.open(path)
        text = "\n".join(p.get_text() for p in doc)
        ocr_path = os.path.join("ocr_txt", f + ".txt")  # hasil ocr_scans.py untuk PDF scan
        if not text.strip() and os.path.exists(ocr_path):
            text = open(ocr_path, encoding="utf-8").read()
        by_hash[h].append(f)
        rows.append(dict(file=f, product_id=pid, number=num, year=year, title=title.replace("_", " "),
                         pages=len(doc), chars=len(text.strip()), sha256=h, _text=text))

    key_to_file = {(r["number"], r["year"]): r["file"] for r in rows}
    revoked_by = defaultdict(list)
    for r in rows:
        r["duplicate_of"] = by_hash[r["sha256"]][0] if by_hash[r["sha256"]][0] != r["file"] else ""
        head = r["_text"][:4000]
        r["effective_date"] = effective_date(r["_text"])
        m = re.search(r"Ditetapkan\s+di\s+\w+\s+pada\s+tanggal\s+" + DATE, r["_text"], re.I)
        r["issued_at"] = iso(m) if m else ""
        up = head.upper()
        r["doc_type"] = ("keputusan" if re.search(r"KEPUTUSAN\s+(REKTOR|DEKAN)", up) else
                         "surat-edaran" if "SURAT EDARAN" in up else
                         "pedoman" if re.search(r"PEDOMAN", r["title"].upper()) else "peraturan")
        base = ""
        if r["title"].lower().startswith("perubahan"):
            b = REF.search(r["title"].replace(" ", " ")) or REF.search(head)
            if b:
                base = f"{b.group(1)}/{b.group(2)}"
        r["amends"] = base
        if r["chars"] and not r["duplicate_of"]:
            for k in revoked_refs(r["_text"], (r["number"], r["year"])):
                if k in key_to_file:
                    revoked_by[key_to_file[k]].append(f"{r['number']}/{r['year']}")
    amended_by = defaultdict(list)
    for r in rows:
        if r["amends"] and not r["duplicate_of"]:
            n, y = r["amends"].split("/")
            if (n, y) in key_to_file:
                amended_by[key_to_file[(n, y)]].append(f"{r['number']}/{r['year']}")
    for r in rows:
        r["amended_by"] = ";".join(amended_by.get(r["file"], []))
        r["revoked_by"] = ";".join(revoked_by.get(r["file"], []))
        r["status"] = "scan" if not r["chars"] else "dicabut" if r["revoked_by"] else "diubah" if r["amended_by"] else "berlaku"
        r["status_source"] = "regex"

    cols = ["file", "product_id", "number", "year", "title", "pages", "chars", "sha256",
            "duplicate_of", "effective_date", "issued_at", "doc_type", "amends", "amended_by", "revoked_by", "status", "status_source"]
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    n = len(rows)
    print(f"{n} dokumen -> {OUT}")
    print("duplikat:", sum(bool(r["duplicate_of"]) for r in rows),
          "| scan:", sum(r["status"] == "scan" for r in rows),
          "| dicabut:", sum(r["status"] == "dicabut" for r in rows),
          "| punya tgl efektif:", sum(bool(r["effective_date"]) for r in rows),
          "| punya amends:", sum(bool(r["amends"]) for r in rows))
    assert n == len({r["file"] for r in rows}) and all(len(r["sha256"]) == 64 for r in rows)


if __name__ == "__main__":
    main()

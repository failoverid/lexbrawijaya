"""OCR untuk PDF scan (status=scan di manifest.csv). Hasil: ocr_txt/<nama>.txt, dipakai chunk_documents.py.
Jalankan: python ocr_scans.py"""
import csv, os
import fitz
import numpy as np
from rapidocr_onnxruntime import RapidOCR

D, OUT = os.path.join("drive", "Dokumen IR"), "ocr_txt"
os.makedirs(OUT, exist_ok=True)
ocr = RapidOCR()
files = [r["file"] for r in csv.DictReader(open("manifest.csv", encoding="utf-8")) if r["status"] == "scan"]
for f in files:
    dst = os.path.join(OUT, f + ".txt")
    if os.path.exists(dst):
        continue
    pages = []
    for i, page in enumerate(fitz.open(os.path.join(D, f))):
        pix = page.get_pixmap(dpi=200)
        img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]
        res, _ = ocr(img)
        pages.append("\n".join(t for _, t, _ in (res or [])))
    open(dst, "w", encoding="utf-8").write("\n\n".join(pages))
    print(f, len(pages), "hal", sum(map(len, pages)), "char", flush=True)

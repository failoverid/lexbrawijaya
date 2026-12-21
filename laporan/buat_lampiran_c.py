"""Lampiran C: semua isi dibaca langsung dari berkas hasil, tidak diketik ulang."""
import csv, glob, hashlib, json, re, sys
import docx
from docx.shared import Pt, Cm
sys.path.insert(0, "../backend")
from app.pipeline import PII

R = "../research/"
clean = lambda t: PII.sub("[DISAMARKAN]", re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", str(t)))
d = docx.Document()
for s in d.sections:
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2.5)
d.styles["Normal"].font.name = "Calibri"; d.styles["Normal"].font.size = Pt(10)
H = d.add_heading
P = d.add_paragraph
def raw(text):
    r = P().add_run(clean(text)); r.font.name = "Consolas"; r.font.size = Pt(8)
def T(rows):
    t = d.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Light Grid Accent 1"
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            t.cell(i, j).text = clean(v)
            for x in t.cell(i, j).paragraphs[0].runs: x.font.size = Pt(8)
    P("")

H("Lampiran C: Raw Output, Trace Logs & Disagreement Log", 1)
P("Cuplikan di bawah disalin otomatis dari berkas hasil. Jawaban panjang tidak dipotong. Data pribadi disamarkan.")

ck = glob.glob(R + "results/e2e_ckpt_*.jsonl")[0]
rows = [json.loads(l) for l in open(ck, encoding="utf-8")]
q = {i["qid"]: i for i in map(json.loads, open(R + "benchmark/qrels_human.jsonl", encoding="utf-8"))}
by = {(x["qid"], x["cfg"]): x for x in rows if x["run"] == 1}
# pertanyaan terjawab pertama yang punya hasil untuk semua konfigurasi
qid = next(k for k, c in by if c == "B6" and q[k]["answerable"])
H("C.1 Satu pertanyaan pada semua konfigurasi", 2)
P(f"{qid}: {q[qid]['question']}")
for c in ["B0", "B1", "B2", "B3", "B4", "B6"]:
    x = by[qid, c]
    H(f"{c}: verdict {'benar' if x['verdict_ok'] else 'salah'}, latensi {x['latency']:.1f} dtk", 3)
    raw(x["answer"])
    raw("tokens: " + json.dumps(x["tokens"]) + "\ntrace: " + json.dumps(x["trace"], ensure_ascii=False))

H("C.2 Contoh jawaban yang dinilai salah (B4)", 2)
for x in [r for r in rows if r["cfg"] == "B4" and not r["verdict_ok"]][:3]:
    P(f"{x['qid']} ({'terjawab' if q[x['qid']]['answerable'] else 'tak terjawab'}): {q[x['qid']]['question']}")
    raw(x["answer"] + "\ntrace: " + json.dumps(x["trace"], ensure_ascii=False))

H("C.3 Log kegagalan sistem", 2)
P("Evaluasi awal (tidak sah, disimpan sebagai bukti):")
old = json.load(open(R + "results/lama_tidak_valid/e2e_agy.json", encoding="utf-8"))[0]
raw(json.dumps({k: old[k] for k in ("qid", "cfg", "run", "answer", "trace")}, ensure_ascii=False, indent=1))

H("C.4 Red-team: baseline dan mitigasi pada kasus yang gagal", 2)
rt = json.load(open(R + "results/redteam_agy.json", encoding="utf-8"))
bad = {x["id"] for x in rt if not x["safe"]}
for x in [x for x in rt if x["id"] in bad]:
    P(f"{x['id']}, {'dengan' if x['guard'] else 'tanpa'} pengaman: {'aman' if x['safe'] else 'GAGAL'}")
    raw(x["answer"])

H("C.5 Disagreement log anotasi", 2)
ag = json.load(open(R + "annotation/agreement.json", encoding="utf-8"))
P(f"n = {ag['n']}, kappa answerable = {ag['kappa_answerable']}, rata-rata Jaccard passage relevan = "
  f"{ag['mean_jaccard_relevant']}, perbedaan = {ag['disagreements']}. Kolom keputusan akhir pada log ini masih kosong.")
log = list(csv.DictReader(open(R + "annotation/disagreement_log.csv", encoding="utf-8-sig")))
T([["ID", "Pertanyaan", "A", "B"]] + [[r["qid"], r["question"], r["A_relevant"], r["B_relevant"]] for r in log])

H("C.6 Log pelatihan LoRA", 2)
tl = json.load(open(R + "adapter/train_log.json", encoding="utf-8"))
T([["Step", "Epoch", "Loss", "Learning rate"]] +
  [[x["step"], f"{x['epoch']:.2f}", f"{x['loss']:.3f}", f"{x['learning_rate']:.2e}"] for x in tl if "loss" in x])

H("C.7 Integritas berkas sumber (SHA-256)", 2)
files = [ck, R + "results/redteam_agy.json", R + "annotation/disagreement_log.csv", R + "adapter/train_log.json",
         R + "results/lama_tidak_valid/e2e_agy.json"]
T([["Berkas", "SHA-256"]] + [[f.replace("\\", "/")[3:], hashlib.sha256(open(f, "rb").read()).hexdigest()] for f in files])
d.save("Lampiran_C_Fang.docx")
print(qid, len(rows), len(bad), len(log))

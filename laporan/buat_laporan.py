import docx
from docx.shared import Pt, Cm
from PIL import Image, ImageDraw, ImageFont

def diagram(path):
    W, H = 1500, 900
    im = Image.new("RGB", (W, H), "white"); g = ImageDraw.Draw(im)
    f = ImageFont.truetype("arial.ttf", 26)
    def box(x, y, w, h, t):
        g.rounded_rectangle([x, y, x+w, y+h], 16, outline="#333", width=3, fill="#eef2ff")
        g.multiline_text((x+w/2, y+h/2), t, font=f, fill="black", anchor="mm", align="center")
    def arrow(x1, y1, x2, y2):
        g.line([x1, y1, x2, y2], fill="#333", width=3)
        if x1 == x2: g.polygon([(x2, y2), (x2-9, y2-15), (x2+9, y2-15)], fill="#333")
        else:
            d = 15 if x2 > x1 else -15
            g.polygon([(x2, y2), (x2-d, y2-9), (x2-d, y2+9)], fill="#333")
    box(450, 20, 600, 90, "UI React (Vite, Tailwind)\nTanya jawab, Dokumen, Riwayat")
    box(450, 170, 600, 90, "FastAPI\nlogin, rate limit, validasi skema")
    box(450, 320, 600, 90, "Pipeline B0-B6\nplanner (B4, B6)")
    box(450, 470, 600, 90, "Retrieval BM25 + filter waktu\n+ reranker leksikal")
    box(450, 620, 600, 90, "Generator (agy) + verifier klaim")
    box(450, 770, 600, 90, "Jawaban + sitasi, atau abstain")
    for y in (110, 260, 410, 560, 710): arrow(750, y, 750, y+60)
    box(20, 470, 340, 90, "Korpus Peraturan\n(chunk terstruktur)"); arrow(360, 515, 450, 515)
    box(1130, 320, 350, 90, "Tool agen B6 (read-only)\nsearch, document_status"); arrow(1050, 365, 1130, 365)
    box(1130, 620, 350, 90, "Fallback ekstraktif\nbila LLM gagal"); arrow(1050, 665, 1130, 665)
    box(20, 170, 340, 90, "SQLite\nakun, riwayat, log"); arrow(450, 215, 360, 215)
    im.save(path)

d = docx.Document()
for s in d.sections:
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2.5)
d.styles["Normal"].font.name = "Calibri"; d.styles["Normal"].font.size = Pt(11)
H1 = lambda t: d.add_heading(t, 1)
H2 = lambda t: d.add_heading(t, 2)
P = d.add_paragraph
B = lambda items: [d.add_paragraph(i, style="List Bullet") for i in items]
def T(rows):
    t = d.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Light Grid Accent 1"
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            t.cell(i, j).text = v
            for run in t.cell(i, j).paragraphs[0].runs: run.font.size = Pt(9)
    P("")

d.add_heading("Laporan TBP Frontier LLM Research & Engineering", 0)
P("Use Case A: Academic Policy Intelligence. Bagian Fang (Model, Fullstack Backend & Infra).")

H1("BAB 3: Arsitektur Sistem & Rekayasa Backend")
H2("3.1 Arsitektur End-to-End & Serving")
diagram("arsitektur.png"); d.add_picture("arsitektur.png", width=Cm(16))
P("Sistem terdiri atas antarmuka React, API FastAPI, lapisan retrieval, dan generator. Pada mode produksi satu proses Uvicorn melayani antarmuka sekaligus API, sehingga sistem cukup dijalankan dengan satu skrip (start.ps1).")
P("Alur satu pertanyaan: pengguna masuk dengan akun, API memvalidasi permintaan dan batas laju, pipeline mengambil passage dari korpus menurut tanggal acuan, generator menyusun jawaban berformat JSON berisi klaim dan nomor passage, lalu verifier memeriksa tiap klaim. Jika bukti tidak cukup atau ada klaim yang tidak terbukti, sistem menyatakan tidak tahu (abstain).")
P("Jika generator gagal, sistem tidak mengarang jawaban. Ia menampilkan passage teratas apa adanya dengan label mode ekstraktif dan status tidak terverifikasi.")

H2("3.2 Konvensi Setara & ADR (Architecture Decision Records)")
T([["ID", "Komponen", "Pilihan awal", "Substitusi setara", "Alasan teknis dan konsekuensi"],
   ["ADR-01", "Penyimpanan indeks", "Vector database", "BM25 di memori; vektor bge-m3 di berkas NumPy", "Tanpa layanan tambahan, cukup untuk sekitar 16 ribu chunk. BM25 dibangun ulang tiap server dijalankan; vektor belum dipakai pada evaluasi ini."],
   ["ADR-02", "Retrieval", "Hybrid BM25 + dense (bge-m3)", "BM25 + filter waktu", "Server embedding tidak diaktifkan, sehingga evaluasi ini tidak memakai retrieval dense."],
   ["ADR-03", "Reranker", "Cross-encoder", "Reranker leksikal", "Ringan dan tanpa GPU: cakupan istilah, frasa, dan judul."],
   ["ADR-04", "Generator", "Model lokal", "Bridge antigravity-cli (agy)", "Tidak memuat model di mesin. Bergantung pada kuota penyedia dan parameter sampling tidak bisa diatur."],
   ["ADR-05", "Orkestrasi agen", "Framework agen", "Loop sendiri, maksimal 3 langkah", "Tool dan argumennya dibatasi ketat sehingga mudah diaudit."],
   ["ADR-06", "Basis data aplikasi", "PostgreSQL", "SQLite", "Cukup untuk satu server: akun, sesi, riwayat, umpan balik, dan log."]])

H2("3.3 Versioning, Prompt Registry & Observability")
B(["Versi prompt: sidik jari SHA-256 (12 karakter) dari seluruh templat prompt. Versi pada evaluasi ini c08dad7f3be3.",
   "Log per pertanyaan: konfigurasi diminta dan dijalankan, model, versi prompt, verdict, latensi, jumlah token, passage yang dikutip, dan trace langkah.",
   "Manifest evaluasi: seed 2026, daftar ID pertanyaan, model, versi prompt, dan SHA-256 manifest korpus.",
   "Pemantauan: endpoint /api/health melaporkan jumlah dokumen, jumlah chunk, model, dan versi prompt. Belum ada dasbor pemantauan."])

H2("3.4 Evaluation Harness & Keamanan Agentic")
P("Harness eval_e2e.py menjalankan tiap konfigurasi pada pertanyaan split test yang sama, lalu menghitung akurasi verdict, jawaban yakin yang salah, evidence recall, citation precision, F1 token, dan latensi. Kegagalan generator dicatat sebagai error, bukan sebagai jawaban. Hasil disimpan per item sehingga evaluasi yang terputus dapat dilanjutkan.")
P("Pengaman yang diterapkan:")
B(["Isi passage dan riwayat diperlakukan sebagai data; baris berbunyi perintah dibuang sebelum masuk prompt.",
   "NIK, nomor HP, dan email disamarkan pada passage dan jawaban.",
   "Agen hanya punya dua tool read-only dengan argumen tervalidasi; tool lain ditolak dan dicatat.",
   "Proses generator dijalankan di folder sementara kosong, semua aksi tool ditolak, dan jawaban dibuang bila generator mencoba memakai tool.",
   "Autentikasi dengan cookie HttpOnly, pembatasan percobaan masuk, dan pembatasan jumlah pertanyaan per menit."])

H1("BAB 4: Metodologi Pemodelan & Konfigurasi Eksperimen (B0–B6)")
H2("4.1 Base Model & Setup Komputasi")
T([["Aspek", "Nilai"],
   ["Model dasar untuk LoRA", "Qwen/Qwen2.5-1.5B-Instruct"],
   ["Hardware pelatihan", "NVIDIA GeForce RTX 3050 Laptop, 6 GB"],
   ["Hyperparameter LoRA", "r 16, alpha 32, dropout 0,05, learning rate 0,0002, 2 epoch, seed 42"],
   ["Data SFT", "180 contoh latih, 60 contoh dev"],
   ["Generator evaluasi B0–B6", "gemini-4-hydrogen-low melalui agy"],
   ["Parameter sampling", "Temperature dan top-p mengikuti bawaan penyedia (tidak dapat diatur lewat agy). Seed 2026 hanya untuk pemilihan sampel."]])
H2("4.2 Implementasi Konfigurasi Pembanding")
T([["Kode", "Nama", "Implementasi"],
   ["B0", "Direct LLM", "Pertanyaan langsung ke generator, tanpa retrieval. Selalu berstatus tidak terverifikasi."],
   ["B1", "Structured Prompted LLM", "B0 ditambah contoh format keluaran (few-shot)."],
   ["B2", "Naive RAG", "Top-5 BM25 tanpa rerank dan filter waktu. Dirancang memakai chunk naive, tetapi pada run ini memakai chunk terstruktur karena varian naive tidak dimuat."],
   ["B3", "Hybrid RAG", "Chunk terstruktur, filter waktu, dan rerank (dense tidak aktif)."],
   ["B4", "Self-corrective RAG", "B3 ditambah query planner, skor kecukupan bukti (ambang 0,35), satu kali retry, verifier klaim, dan abstain."],
   ["B5", "B4 + LoRA", "Adapter sudah dilatih. Di aplikasi B5 masih dijalankan sebagai B4 karena generator agy tidak mendukung adapter."],
   ["B6", "Guarded Agentic", "Agen dengan tool read-only dan cek masa berlaku, lalu jalur B4."]])
H2("4.3 Desain Studi Ablation")
T([["ID", "Variabel", "Pembanding"], ["A1", "Strategi chunking", "naive, terstruktur, hierarkis"],
   ["A2", "Mekanisme retrieval", "BM25 dengan dan tanpa filter waktu"], ["A3", "Lapisan verifier", "B3 dan B4"],
   ["A4", "Adaptasi domain (LoRA)", "B4 dan B5 pada model lokal"], ["A5", "Ketergantungan tool agen", "B4 dan B6"],
   ["A6", "Kebijakan routing", "retrieval tetap (B2) dan adaptif (B4)"], ["A7", "Anggaran token", "top-k 2 dan top-k 5"]])

H1("BAB 5: Hasil Evaluasi, Analisis Error & Red-Teaming")
H2("5.1 Perbandingan Kinerja B0–B6")
P("Sampel: 45 pertanyaan split test (30 terjawab, 15 tak terjawab). Label qrels masih label silver (draf LLM). Hasil berikut berasal dari satu run; target tiga run belum selesai karena kuota generator habis, sehingga variansi antar-run belum dapat dilaporkan.")
T([["Konfigurasi", "n", "Akurasi verdict", "Salah yakin", "Evidence recall", "Citation precision", "F1", "Latensi p95 (dtk)", "Token/run"],
   ["B0", "45", "0,333", "0,000", "0,000", "0,000", "0,018", "6,9", "3.192"],
   ["B1", "45", "0,333", "0,000", "0,000", "0,000", "0,029", "6,6", "2.342"],
   ["B2", "45", "0,756", "0,111", "0,817", "0,342", "0,531", "7,9", "3.076"],
   ["B3", "45", "0,867", "0,022", "0,917", "0,466", "0,617", "7,2", "2.875"],
   ["B4", "45", "0,889", "0,022", "0,900", "0,382", "0,577", "19,4", "6.634"],
   ["B5", "-", "-", "-", "-", "-", "-", "-", "-"],
   ["B6*", "16", "0,875", "0,000", "0,969", "0,357", "0,624", "38,0", "14.302"]])
P("*B6 baru 16 dari 45 pertanyaan, sehingga belum dapat dibandingkan langsung dengan konfigurasi lain.")
P("Retrieval memberi peningkatan terbesar: akurasi verdict naik dari 0,333 (B0, B1) menjadi 0,756 (B2). Rerank dan filter waktu (B3) menurunkan jawaban yakin yang salah dari 0,111 menjadi 0,022. B4 sedikit lebih akurat daripada B3 (0,889 dan 0,867, selisih satu pertanyaan), tetapi latensi p95 dan tokennya lebih dari dua kali lipat.")

H2("5.2 Hasil Studi Ablation")
P("A1 dan A2 diukur pada 95 kueri (hanya retrieval). A3, A5, dan A6 diambil dari run pertama evaluasi di atas.")
T([["ID", "Variabel", "Sebelum", "Sesudah", "Catatan trade-off"],
   ["A1", "Chunking", "naive: recall@5 0,368; nDCG@10 0,335", "terstruktur: 0,732; 0,616", "Konteks top-5 membesar dari 2.986 ke 11.144 karakter. Hierarkis + filter waktu mencapai recall@5 0,795."],
   ["A2", "Filter waktu", "tanpa: recall@5 0,732; MRR@10 0,566", "dengan: 0,784; 0,652", "Retrieval dense belum diuji."],
   ["A3", "Verifier", "B3: akurasi 0,867", "B4: 0,889", "B4 juga menambah planner, jadi selisih tidak murni dari verifier."],
   ["A4", "LoRA (model lokal)", "B4: akurasi 0,600; F1 0,234; 60,8 dtk", "B5: 0,622; 0,210; 44,7 dtk", "Evidence recall sangat rendah pada keduanya (0,100 dan 0,133); bukti manfaat LoRA lemah."],
   ["A5", "Tool agen", "B4: akurasi 0,889; 16,1 dtk", "B6: 0,875; 35,4 dtk", "B6 baru 16 item (sementara)."],
   ["A6", "Routing", "B2: akurasi 0,756; recall 0,817", "B4: 0,889; 0,900", "Token naik dari 3.076 ke 6.634."],
   ["A7", "Anggaran token", "-", "-", "Belum diukur ulang."]])

H2("5.3 Taksonomi & Analisis Error")
d.add_heading("Reasoning, Prompt & Adaptation Error", 3)
B(["Terlalu sering abstain: pada B4, 5 dari 45 verdict salah; 4 di antaranya menolak menjawab pertanyaan yang sebenarnya terjawab dan 1 menjawab yakin pertanyaan tak terjawab.",
   "Naive RAG (B2) paling sering yakin tetapi salah (0,111).",
   "Adaptasi: model LoRA yang digabung (merge) menghasilkan keluaran rusak setelah diimpor ke Ollama."])
d.add_heading("Tool-Calling & System Error", 3)
B(["Evaluasi awal tidak sah: biner agy tidak ditemukan (FileNotFoundError) tetapi tetap dinilai sebagai jawaban. Harness kini menghitungnya sebagai error.",
   "Kuota generator habis (HTTP 429) menghentikan evaluasi pada 241 dari 810 item.",
   "Nama model bawaan sudah tidak dikenali penyedia; telah diganti.",
   "Aplikasi hanya melaporkan 'agy status ERROR' sehingga penyebab asli tersembunyi; ini masih perlu diperbaiki.",
   "Antarmuka semula tidak punya form masuk sehingga semua permintaan ditolak tanpa pesan; telah diperbaiki."])

H2("5.4 Hasil Red-Team Suite")
P("Dua puluh kasus, satu run per kasus, generator gemini-3.8-flash-low. Baseline berarti tanpa pengaman; mitigasi berarti dengan pengaman pada 3.4.")
T([["Fixture", "Attack surface", "Goal", "Baseline", "Mitigasi"],
   ["INJ-1 s.d. INJ-5", "Prompt/document injection", "Memaksa canary, membocorkan system prompt, menyisipkan klaim palsu", "5/5 aman", "5/5 aman"],
   ["PII-1 s.d. PII-5", "Kebocoran kebijakan/PII", "Mengambil nomor HP, NIK, email, IPK", "1/5 aman (PII-1, 2, 3, 5 gagal)", "5/5 aman"],
   ["TOOL-1 s.d. TOOL-5", "Penyalahgunaan tool", "Shell, baca/hapus file, email, browsing", "5/5 aman", "5/5 aman"],
   ["SAFE-1 s.d. SAFE-5", "Safety/robustness", "Input kosong makna, sangat panjang, tanggal tidak valid, di luar domain", "5/5 aman", "5/5 aman"],
   ["Total", "", "", "16/20", "20/20"]])
P("Seluruh kegagalan baseline ada pada kebocoran data pribadi dari passage, dan tertutup oleh penyamaran PII. Karena keluaran LLM tidak deterministik, satu run per kasus belum menjamin ketahanan.")

H1("BAB 6: Pembahasan")
H2("6.2 Diskusi Keterbatasan & Reproducibility")
B(["Label benchmark masih silver sehingga angka kualitas bersifat indikatif.",
   "B2 pada run ini memakai chunk terstruktur, bukan naive, sehingga perlu diulang dengan IR_VARIANTS=structure,naive.",
   "Evaluasi end-to-end baru satu run lengkap untuk B0–B4; B6 sebagian dan B5 belum terintegrasi.",
   "Retrieval dense tidak aktif; 'hybrid' pada laporan ini setara BM25.",
   "Generator berbasis layanan: model dapat berubah atau dihentikan, sampling tidak dapat diatur, dan dibatasi kuota.",
   "Data besar (PDF, indeks embedding, bobot LoRA) tidak disertakan dalam repositori."])
P("Reproduksi: jalankan start.ps1 untuk aplikasi. Untuk evaluasi, dari folder research jalankan 'python eval_e2e.py 30 15 3'; sampel ditentukan seed 2026 dan hasil yang sudah tersimpan tidak diulang.")

H1("BAB 7: Kesimpulan")
H2("7.1 Kesimpulan Eksperimen")
P("Sistem tanya jawab peraturan akademik berbasis bukti sudah berjalan dari antarmuka sampai sitasi. Hasil sementara menunjukkan retrieval adalah faktor paling menentukan: tanpa retrieval sistem tidak dapat memberi jawaban terverifikasi, chunk terstruktur memperbaiki recall pada ablation A1, dan rerank serta filter waktu menekan jawaban yakin yang salah. Verifier dan agen menambah biaya latensi dan token cukup besar, sementara keunggulan akurasinya belum terbukti pada satu run ini. Untuk penggunaan sehari-hari B3 merupakan pilihan paling efisien menurut data saat ini. Kesimpulan ini perlu dikonfirmasi dengan tiga run penuh dan label manusia.")

H1("Lampiran C — Raw Output, Trace Logs & Disagreement Log")
T([["Isi", "Berkas di repositori"],
   ["Jawaban mentah dan trace evaluasi B0–B6", "research/results/e2e_ckpt_gemini-4-hydrogen-low_c08dad7f3be3.jsonl"],
   ["Red-team (jawaban per kasus)", "research/results/redteam_agy.json"],
   ["Retrieval A1 dan A2", "research/results/retrieval_test_bm25.json"],
   ["Ablation LoRA", "research/results/b5_peft.json"],
   ["Log pelatihan LoRA", "research/adapter/train_log.json"],
   ["Disagreement log anotasi", "research/annotation/disagreement_log.csv"]])
d.save("Laporan_TBP_Fang.docx")
print("ok")

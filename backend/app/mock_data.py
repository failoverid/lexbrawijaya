"""Data contoh (fiktif) untuk endpoint. Diganti pipeline ingest + retrieval asli
setelah korpus divisihukum.ub.ac.id tersedia. JANGAN dipakai sebagai rujukan hukum."""

from __future__ import annotations

from datetime import date

from .schemas import (
    Article,
    Chapter,
    Citation,
    Clause,
    DocDetail,
    DocVersion,
    JenisCount,
    RelatedDoc,
)

JENIS: list[JenisCount] = [
    JenisCount(id="semua", label="Semua", count=278),
    JenisCount(id="peraturan", label="Peraturan", count=128),
    JenisCount(id="keputusan", label="Keputusan", count=86),
    JenisCount(id="pedoman", label="Pedoman", count=41),
    JenisCount(id="surat-edaran", label="Surat Edaran", count=23),
]

DOCUMENTS: list[dict] = [
    dict(
        id="statuta-2023", title="Statuta dan Tata Kelola Universitas No. 1 Tahun 2023",
        number="PP 75/2021", year=2023, type="peraturan", status="berlaku",
        summary="Ketentuan umum mengenai organ tata pamong universitas, kewenangan senat akademik, serta akuntabilitas penyelenggaraan tridharma.",
        issued_at="2024-01-12", updated_at="2024-01-12", size_kb=2458, reference_count=48,
        source_url="#", pinned=True,
    ),
    dict(
        id="pedoman-akademik-2022", title="Pedoman Administrasi Akademik dan Standar Mutu Pembelajaran Sarjana",
        number="SK 14/R/2022", year=2022, type="pedoman", status="berlaku",
        summary="Pengaturan kurikulum berbasis capaian lulusan, konversi SKS rekognisi magang industri, dan instrumen asesmen pembelajaran.",
        issued_at="2023-12-04", updated_at="2023-12-04", size_kb=1843, reference_count=35,
        source_url="#", pinned=True,
    ),
    dict(
        id="pr-14-2022", title="Ketentuan Cuti Akademik, Evaluasi Kemajuan, dan Masa Studi Mahasiswa",
        number="PR 14/2022", year=2022, type="peraturan", status="diubah",
        summary="Perubahan ambang batas evaluasi semester IV dan mekanisme dispensasi penangguhan masa studi mahasiswa tugas akhir.",
        issued_at="2023-08-18", updated_at="2023-08-18", size_kb=950, reference_count=21,
        source_url="#", pinned=True,
    ),
    dict(
        id="lppm-22-2023", title="Standar Penilaian Proposal Hibah Riset dan Pengabdian Masyarakat",
        number="22/LPPM/2023", year=2023, type="pedoman", status="berlaku",
        summary="Kriteria tinjauan kelayakan, rubrik skoring peer-reviewer independen, dan pedoman kepatuhan etika penelitian.",
        issued_at="2023-05-02", updated_at="2024-02-10", size_kb=1126, reference_count=14,
        source_url="#", pinned=False,
    ),
    dict(
        id="sa-09-2020", title="Kode Etik Dosen, Tenaga Kependidikan, dan Integritas Ilmiah",
        number="09/SA/2020", year=2020, type="peraturan", status="diubah",
        summary="Tata cara pembentukan dewan kehormatan etik, pencegahan plagiarisme, serta tata tertib interaksi sivitas akademika.",
        issued_at="2020-09-01", updated_at="2023-12-29", size_kb=3482, reference_count=19,
        source_url="#", pinned=False,
    ),
    dict(
        id="pr-04-2024", title="Peraturan Rektor tentang Uang Kuliah Tunggal dan Keringanan Finansial",
        number="PR-04/UN/2024", year=2024, type="peraturan", status="berlaku",
        summary="Penetapan kelompok UKT, mekanisme keringanan, dan prosedur banding penetapan.",
        issued_at="2024-02-14", updated_at="2024-02-14", size_kb=1330, reference_count=11,
        source_url="#", pinned=False,
    ),
    dict(
        id="se-09-ft-2023", title="Surat Edaran Dekan Mengenai Penyelenggaraan Ujian Akhir Semester Luring",
        number="SE-09/FT/2023", year=2023, type="surat-edaran", status="diubah",
        summary="Jadwal, tata tertib ruang ujian, dan mekanisme ujian susulan semester genap.",
        issued_at="2023-11-20", updated_at="2024-01-02", size_kb=402, reference_count=4,
        source_url="#", pinned=False,
    ),
    dict(
        id="sk-102-2023", title="Keputusan Rektor tentang Penetapan Kuota Penerimaan Mahasiswa Baru Mandiri",
        number="SK-102/R/2023", year=2023, type="keputusan", status="dicabut",
        summary="Kuota per program studi jalur mandiri tahun akademik 2023/2024.",
        issued_at="2023-03-10", updated_at="2023-12-19", size_kb=288, reference_count=6,
        source_url="#", pinned=False,
    ),
]

DOC_DETAILS: dict[str, DocDetail] = {
    "pr-14-2022": DocDetail(
        **{**DOCUMENTS[2], "title": (
            "Peraturan Rektor No. 14 Tahun 2022 tentang Tata Kelola Akademik "
            "dan Penyelenggaraan Pembelajaran Program Sarjana"
        ), "number": "14/PR/2022"},
        issuer="Rektorat dan Senat Akademik",
        language="Bahasa Indonesia",
        effective_date="2022-07-15",
        sha256="8f3b20c91ae48834d8e855798935c1ba9a41bd2ca0ef478c9038d17f",
        menimbang=[
            "bahwa dalam rangka memperkuat mutu pendidikan tinggi serta penjaminan mutu lulusan program sarjana, diperlukan pedoman tata kelola akademik yang komprehensif, akuntabel, dan adaptif;",
            "bahwa ketentuan mengenai penyelenggaraan pembelajaran sebelumnya perlu diselaraskan dengan Kerangka Kualifikasi Nasional Indonesia dan kebijakan Kampus Merdeka;",
            "bahwa berdasarkan pertimbangan sebagaimana dimaksud dalam huruf a dan huruf b, perlu menetapkan Peraturan Rektor tentang Tata Kelola Akademik.",
        ],
        mengingat=[
            "Undang-Undang Nomor 12 Tahun 2012 tentang Pendidikan Tinggi;",
            "Peraturan Pemerintah Nomor 4 Tahun 2014 tentang Penyelenggaraan Pendidikan Tinggi dan Pengelolaan Perguruan Tinggi;",
            "Statuta universitas serta peraturan terkait penyelenggaraan tridharma perguruan tinggi.",
        ],
        chapters=[
            Chapter(
                id="bab-1", label="BAB I", title="Ketentuan Umum",
                articles=[
                    Article(
                        id="pasal-1", number="Pasal 1", title="Definisi dan Istilah",
                        clauses=[
                            Clause(number="(1)", text="Universitas adalah lembaga pendidikan tinggi yang menyelenggarakan pendidikan akademik, vokasi, dan profesi."),
                            Clause(number="(2)", text="Mahasiswa adalah peserta didik yang terdaftar sah secara administratif dan mengikuti kegiatan akademik pada Program Sarjana."),
                            Clause(number="(3)", text="Cuti Akademik adalah penghentian studi sementara dengan persetujuan Dekan Fakultas tanpa kehilangan status kemahasiswaan."),
                            Clause(number="(4)", text="Sistem Informasi Akademik adalah basis data terpusat untuk registrasi, rencana studi, rekapitulasi indeks prestasi, dan arsip yudisium."),
                        ],
                    ),
                    Article(
                        id="pasal-2", number="Pasal 2", title="Asas dan Tujuan",
                        clauses=[Clause(number="", text="Penyelenggaraan tata kelola pembelajaran sarjana berasaskan integritas akademik, kebebasan mimbar akademik, transparansi kurikulum, serta perlindungan hak sivitas akademika tanpa diskriminasi.")],
                    ),
                ],
            ),
            Chapter(
                id="bab-2", label="BAB II", title="Hak, Kewajiban, dan Cuti Akademik",
                articles=[
                    Article(
                        id="pasal-12", number="Pasal 12", title="Evaluasi Kemajuan Belajar",
                        clauses=[Clause(number="", text="Evaluasi berkala dilaksanakan pada akhir semester ke-4 dengan ketentuan perolehan sekurang-kurangnya 40 SKS dengan IPK minimal 2,00.")],
                    ),
                    Article(
                        id="pasal-14", number="Pasal 14", title="Ketentuan Cuti Akademik", featured=True,
                        clauses=[
                            Clause(number="(1)", text="Mahasiswa program sarjana yang telah menyelesaikan sekurang-kurangnya 2 (dua) semester berturut-turut berhak mengajukan permohonan cuti akademik dengan alasan yang sah."),
                            Clause(number="(2)", text="Permohonan diajukan secara daring melalui Sistem Informasi Akademik paling lambat 2 (dua) minggu sebelum batas akhir pembayaran biaya pendidikan semester berjalan kepada Dekan Fakultas."),
                            Clause(number="(3)", text="Cuti akademik diberikan paling banyak untuk 2 (dua) semester berturut-turut atau 4 (empat) semester kumulatif selama masa studi, dan tidak diperhitungkan dalam batas maksimal masa studi."),
                            Clause(number="(4)", text="Dalam keadaan kahar (sakit berat dengan rekomendasi tim medis universitas, penugasan negara, atau bencana nasional), Rektor dapat memberikan dispensasi perpanjangan cuti di luar ketentuan ayat (3)."),
                        ],
                    ),
                ],
            ),
            Chapter(
                id="bab-3", label="BAB III", title="Beban Studi dan Masa Studi",
                articles=[
                    Article(
                        id="pasal-28", number="Pasal 28", title="Batas Maksimal Masa Studi",
                        clauses=[Clause(number="(1)", text="Beban studi Program Sarjana sekurang-kurangnya 144 SKS yang dijadwalkan untuk 8 (delapan) semester dan dapat ditempuh dalam masa studi paling lama 14 (empat belas) semester.")],
                    ),
                ],
            ),
        ],
        versions=[
            DocVersion(version="Versi 1.2", date="2022-07-15", note="Perubahan klausul evaluasi studi dan relaksasi administrasi permohonan cuti daring.", current=True),
            DocVersion(version="Versi 1.1", date="2021-01-10", note="Penyesuaian tata cara perkuliahan jarak jauh pada masa darurat.", current=False),
            DocVersion(version="Versi 1.0", date="2018-03-04", note="Naskah induk berbasis kerangka kualifikasi nasional.", current=False),
        ],
        related=[
            RelatedDoc(id="pedoman-akademik-2022", title="SK Dekan No. 08/KD/2023", subtitle="Petunjuk teknis pelaksanaan cuti dan registrasi susulan"),
            RelatedDoc(id="pedoman-akademik-2022", title="Pedoman Administrasi Akademik 2022", subtitle="Buku panduan mahasiswa program sarjana"),
        ],
    )
}


def mock_ask_response(question: str, as_of: str | None, run_id: str) -> dict:
    """Jawaban contoh. Diganti pipeline retrieval + verifier saat backend asli siap."""
    topical = any(k in question.lower() for k in ["cuti", "masa studi", "yudisium", "skripsi", "sks"])
    resolved_as_of = as_of or date.today().isoformat()

    if not topical:
        return dict(
            run_id=run_id, question=question, answer="", verdict="unknown",
            confidence=0.31, confidence_threshold=0.75, as_of=resolved_as_of,
            claims=[], citations=[],
            abstain_reason="Korpus saat ini tidak memuat klausul yang secara spesifik menjawab pertanyaan ini. Sistem tidak menjawab secara spekulatif.",
            related_doc_count=4, passages_analyzed=6, latency_ms=1420,
        )

    citations = [
        Citation(
            passage_id="pr-14-2022#p14", doc_id="pr-14-2022", doc_title="Peraturan Rektor No. 14 Tahun 2022",
            section="Pasal 14 Ayat (1)-(2)", year=2022, status="berlaku",
            excerpt="Mahasiswa program sarjana yang telah menyelesaikan sekurang-kurangnya 2 (dua) semester berturut-turut berhak mengajukan permohonan cuti akademik dengan alasan yang sah.",
            highlight="2 (dua) semester berturut-turut", source_url="#",
        ),
        Citation(
            passage_id="pr-14-2022#p14-3", doc_id="pr-14-2022", doc_title="Peraturan Rektor No. 14 Tahun 2022",
            section="Pasal 14 Ayat (3)", year=2022, status="berlaku",
            excerpt="Cuti akademik diberikan paling banyak untuk 2 (dua) semester berturut-turut atau 4 (empat) semester kumulatif selama masa studi, dan tidak diperhitungkan dalam batas maksimal masa studi.",
            highlight="tidak diperhitungkan dalam batas maksimal masa studi", source_url="#",
        ),
    ]
    return dict(
        run_id=run_id, question=question,
        answer=(
            "Mahasiswa program sarjana dapat mengajukan cuti akademik setelah menyelesaikan "
            "sekurang-kurangnya 2 (dua) semester berturut-turut [1]. Permohonan diajukan paling "
            "lambat 2 (dua) minggu sebelum batas akhir pembayaran biaya pendidikan semester "
            "berjalan [1]. Cuti diberikan paling banyak 2 semester berturut-turut atau 4 semester "
            "kumulatif, dan tidak diperhitungkan dalam batas maksimal masa studi [2]."
        ),
        verdict="supported", confidence=0.87, confidence_threshold=0.75, as_of=resolved_as_of,
        claims=[
            dict(text="Minimal 2 semester berturut-turut telah diselesaikan", supported=True, citation_refs=[1]),
            dict(text="Pengajuan paling lambat 2 minggu sebelum batas pembayaran", supported=True, citation_refs=[1]),
            dict(text="Maksimal 2 semester berturut-turut atau 4 semester kumulatif, tidak memotong masa studi", supported=True, citation_refs=[2]),
        ],
        citations=[c.model_dump() for c in citations],
        abstain_reason=None, related_doc_count=2, passages_analyzed=2, latency_ms=1800,
    )

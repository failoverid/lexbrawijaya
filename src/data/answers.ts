import type { AskRequest, AskResponse } from "@/types";

// Jawaban mock (fiktif) untuk pengembangan UI. Dipakai saat VITE_USE_MOCK != "false".

const TOPICS = /cuti|masa studi|yudisium|skripsi|sks/i;

export function mockAnswer(req: AskRequest): AskResponse {
  const base = {
    run_id: `run-${Math.random().toString(36).slice(2, 8)}`,
    question: req.question,
    as_of: req.as_of ?? new Date().toISOString().slice(0, 10),
    confidence_threshold: 0.75,
  };

  if (!TOPICS.test(req.question)) {
    return {
      ...base,
      answer: "",
      verdict: "unknown",
      confidence: 0.31,
      claims: [],
      citations: [],
      abstain_reason:
        "Korpus saat ini tidak memuat klausul yang secara spesifik menjawab pertanyaan ini. Sistem tidak menjawab secara spekulatif.",
      related_doc_count: 4,
      passages_analyzed: 6,
      latency_ms: 1420,
    };
  }

  return {
    ...base,
    answer:
      "Mahasiswa program sarjana dapat mengajukan cuti akademik setelah menyelesaikan sekurang-kurangnya 2 (dua) semester berturut-turut [1]. Permohonan diajukan paling lambat 2 (dua) minggu sebelum batas akhir pembayaran biaya pendidikan semester berjalan [1]. Cuti diberikan paling banyak 2 semester berturut-turut atau 4 semester kumulatif, dan tidak diperhitungkan dalam batas maksimal masa studi [2].",
    verdict: "supported",
    confidence: 0.87,
    claims: [
      { text: "Minimal 2 semester berturut-turut telah diselesaikan", supported: true, citation_refs: [1] },
      { text: "Pengajuan paling lambat 2 minggu sebelum batas pembayaran", supported: true, citation_refs: [1] },
      { text: "Maksimal 2 semester berturut-turut atau 4 semester kumulatif, tidak memotong masa studi", supported: true, citation_refs: [2] },
    ],
    citations: [
      {
        passage_id: "pr-14-2022#p14",
        doc_id: "pr-14-2022",
        doc_title: "Peraturan Rektor No. 14 Tahun 2022",
        section: "Pasal 14 Ayat (1)-(2)",
        year: 2022,
        status: "berlaku",
        excerpt:
          "Mahasiswa program sarjana yang telah menyelesaikan sekurang-kurangnya 2 (dua) semester berturut-turut berhak mengajukan permohonan cuti akademik dengan alasan yang sah.",
        highlight: "2 (dua) semester berturut-turut",
        source_url: "#",
      },
      {
        passage_id: "pr-14-2022#p14-3",
        doc_id: "pr-14-2022",
        doc_title: "Peraturan Rektor No. 14 Tahun 2022",
        section: "Pasal 14 Ayat (3)",
        year: 2022,
        status: "berlaku",
        excerpt:
          "Cuti akademik diberikan paling banyak untuk 2 (dua) semester berturut-turut atau 4 (empat) semester kumulatif selama masa studi, dan tidak diperhitungkan dalam batas maksimal masa studi.",
        highlight: "tidak diperhitungkan dalam batas maksimal masa studi",
        source_url: "#",
      },
      {
        passage_id: "pedoman-akademik-2022#p12",
        doc_id: "pedoman-akademik-2022",
        doc_title: "Pedoman Administrasi Akademik",
        section: "Pasal 12 Ayat (4)",
        year: 2023,
        status: "berlaku",
        excerpt:
          "Berkas permohonan diserahkan paling lambat 2 (dua) minggu sebelum penutupan jadwal herregistrasi kalender akademik.",
        highlight: "paling lambat 2 (dua) minggu",
        source_url: "#",
      },
    ],
    abstain_reason: null,
    related_doc_count: 3,
    passages_analyzed: 3,
    latency_ms: 1800,
  };
}

import type { DocDetail, DocSummary } from "@/types";

// Dokumen fiktif untuk pengembangan UI. Jangan dipakai sebagai rujukan hukum.

const base = {
  source_url: "#",
  pinned: false,
};

export const DOCUMENTS: DocSummary[] = [
  {
    ...base,
    id: "statuta-2023",
    title: "Statuta dan Tata Kelola Universitas No. 1 Tahun 2023",
    number: "PP 75/2021",
    year: 2023,
    type: "peraturan",
    status: "berlaku",
    summary:
      "Ketentuan umum mengenai organ tata pamong universitas, kewenangan senat akademik, serta akuntabilitas penyelenggaraan tridharma.",
    issued_at: "2024-01-12",
    updated_at: "2024-01-12",
    size_kb: 2458,
    reference_count: 48,
    pinned: true,
  },
  {
    ...base,
    id: "pedoman-akademik-2022",
    title: "Pedoman Administrasi Akademik dan Standar Mutu Pembelajaran Sarjana",
    number: "SK 14/R/2022",
    year: 2022,
    type: "pedoman",
    status: "berlaku",
    summary:
      "Pengaturan kurikulum berbasis capaian lulusan, konversi SKS rekognisi magang industri, dan instrumen asesmen pembelajaran.",
    issued_at: "2023-12-04",
    updated_at: "2023-12-04",
    size_kb: 1843,
    reference_count: 35,
    pinned: true,
  },
  {
    ...base,
    id: "pr-14-2022",
    title: "Ketentuan Cuti Akademik, Evaluasi Kemajuan, dan Masa Studi Mahasiswa",
    number: "PR 14/2022",
    year: 2022,
    type: "peraturan",
    status: "diubah",
    summary:
      "Perubahan ambang batas evaluasi semester IV dan mekanisme dispensasi penangguhan masa studi mahasiswa tugas akhir.",
    issued_at: "2023-08-18",
    updated_at: "2023-08-18",
    size_kb: 950,
    reference_count: 21,
    pinned: true,
  },
  {
    ...base,
    id: "lppm-22-2023",
    title: "Standar Penilaian Proposal Hibah Riset dan Pengabdian Masyarakat",
    number: "22/LPPM/2023",
    year: 2023,
    type: "pedoman",
    status: "berlaku",
    summary:
      "Kriteria tinjauan kelayakan, rubrik skoring peer-reviewer independen, dan pedoman kepatuhan etika penelitian.",
    issued_at: "2023-05-02",
    updated_at: "2024-02-10",
    size_kb: 1126,
    reference_count: 14,
  },
  {
    ...base,
    id: "sa-09-2020",
    title: "Kode Etik Dosen, Tenaga Kependidikan, dan Integritas Ilmiah",
    number: "09/SA/2020",
    year: 2020,
    type: "peraturan",
    status: "diubah",
    summary:
      "Tata cara pembentukan dewan kehormatan etik, pencegahan plagiarisme, serta tata tertib interaksi sivitas akademika.",
    issued_at: "2020-09-01",
    updated_at: "2023-12-29",
    size_kb: 3482,
    reference_count: 19,
  },
  {
    ...base,
    id: "pr-04-2024",
    title: "Peraturan Rektor tentang Uang Kuliah Tunggal dan Keringanan Finansial",
    number: "PR-04/UN/2024",
    year: 2024,
    type: "peraturan",
    status: "berlaku",
    summary: "Penetapan kelompok UKT, mekanisme keringanan, dan prosedur banding penetapan.",
    issued_at: "2024-02-14",
    updated_at: "2024-02-14",
    size_kb: 1330,
    reference_count: 11,
  },
  {
    ...base,
    id: "se-09-ft-2023",
    title: "Surat Edaran Dekan Mengenai Penyelenggaraan Ujian Akhir Semester Luring",
    number: "SE-09/FT/2023",
    year: 2023,
    type: "surat-edaran",
    status: "diubah",
    summary: "Jadwal, tata tertib ruang ujian, dan mekanisme ujian susulan semester genap.",
    issued_at: "2023-11-20",
    updated_at: "2024-01-02",
    size_kb: 402,
    reference_count: 4,
  },
  {
    ...base,
    id: "sk-102-2023",
    title: "Keputusan Rektor tentang Penetapan Kuota Penerimaan Mahasiswa Baru Mandiri",
    number: "SK-102/R/2023",
    year: 2023,
    type: "keputusan",
    status: "dicabut",
    summary: "Kuota per program studi jalur mandiri tahun akademik 2023/2024.",
    issued_at: "2023-03-10",
    updated_at: "2023-12-19",
    size_kb: 288,
    reference_count: 6,
  },
];

const PR_14_2022: DocDetail = {
  ...DOCUMENTS[2]!,
  title: "Peraturan Rektor No. 14 Tahun 2022 tentang Tata Kelola Akademik dan Penyelenggaraan Pembelajaran Program Sarjana",
  number: "14/PR/2022",
  issuer: "Rektorat dan Senat Akademik",
  language: "Bahasa Indonesia",
  effective_date: "2022-07-15",
  sha256: "8f3b20c91ae48834d8e855798935c1ba9a41bd2ca0ef478c9038d17f",
  menimbang: [
    "bahwa dalam rangka memperkuat mutu pendidikan tinggi serta penjaminan mutu lulusan program sarjana, diperlukan pedoman tata kelola akademik yang komprehensif, akuntabel, dan adaptif;",
    "bahwa ketentuan mengenai penyelenggaraan pembelajaran sebelumnya perlu diselaraskan dengan Kerangka Kualifikasi Nasional Indonesia dan kebijakan Kampus Merdeka;",
    "bahwa berdasarkan pertimbangan sebagaimana dimaksud dalam huruf a dan huruf b, perlu menetapkan Peraturan Rektor tentang Tata Kelola Akademik.",
  ],
  mengingat: [
    "Undang-Undang Nomor 12 Tahun 2012 tentang Pendidikan Tinggi;",
    "Peraturan Pemerintah Nomor 4 Tahun 2014 tentang Penyelenggaraan Pendidikan Tinggi dan Pengelolaan Perguruan Tinggi;",
    "Statuta universitas serta peraturan terkait penyelenggaraan tridharma perguruan tinggi.",
  ],
  chapters: [
    {
      id: "bab-1",
      label: "BAB I",
      title: "Ketentuan Umum",
      articles: [
        {
          id: "pasal-1",
          number: "Pasal 1",
          title: "Definisi dan Istilah",
          clauses: [
            { number: "(1)", text: "Universitas adalah lembaga pendidikan tinggi yang menyelenggarakan pendidikan akademik, vokasi, dan profesi." },
            { number: "(2)", text: "Mahasiswa adalah peserta didik yang terdaftar sah secara administratif dan mengikuti kegiatan akademik pada Program Sarjana." },
            { number: "(3)", text: "Cuti Akademik adalah penghentian studi sementara dengan persetujuan Dekan Fakultas tanpa kehilangan status kemahasiswaan." },
            { number: "(4)", text: "Sistem Informasi Akademik adalah basis data terpusat untuk registrasi, rencana studi, rekapitulasi indeks prestasi, dan arsip yudisium." },
          ],
        },
        {
          id: "pasal-2",
          number: "Pasal 2",
          title: "Asas dan Tujuan",
          clauses: [
            { number: "", text: "Penyelenggaraan tata kelola pembelajaran sarjana berasaskan integritas akademik, kebebasan mimbar akademik, transparansi kurikulum, serta perlindungan hak sivitas akademika tanpa diskriminasi." },
          ],
        },
      ],
    },
    {
      id: "bab-2",
      label: "BAB II",
      title: "Hak, Kewajiban, dan Cuti Akademik",
      articles: [
        {
          id: "pasal-12",
          number: "Pasal 12",
          title: "Evaluasi Kemajuan Belajar",
          clauses: [
            { number: "", text: "Evaluasi berkala dilaksanakan pada akhir semester ke-4 dengan ketentuan perolehan sekurang-kurangnya 40 SKS dengan IPK minimal 2,00." },
          ],
        },
        {
          id: "pasal-14",
          number: "Pasal 14",
          title: "Ketentuan Cuti Akademik",
          featured: true,
          clauses: [
            { number: "(1)", text: "Mahasiswa program sarjana yang telah menyelesaikan sekurang-kurangnya 2 (dua) semester berturut-turut berhak mengajukan permohonan cuti akademik dengan alasan yang sah." },
            { number: "(2)", text: "Permohonan diajukan secara daring melalui Sistem Informasi Akademik paling lambat 2 (dua) minggu sebelum batas akhir pembayaran biaya pendidikan semester berjalan kepada Dekan Fakultas." },
            { number: "(3)", text: "Cuti akademik diberikan paling banyak untuk 2 (dua) semester berturut-turut atau 4 (empat) semester kumulatif selama masa studi, dan tidak diperhitungkan dalam batas maksimal masa studi." },
            { number: "(4)", text: "Dalam keadaan kahar (sakit berat dengan rekomendasi tim medis universitas, penugasan negara, atau bencana nasional), Rektor dapat memberikan dispensasi perpanjangan cuti di luar ketentuan ayat (3)." },
          ],
        },
      ],
    },
    {
      id: "bab-3",
      label: "BAB III",
      title: "Beban Studi dan Masa Studi",
      articles: [
        {
          id: "pasal-28",
          number: "Pasal 28",
          title: "Batas Maksimal Masa Studi",
          clauses: [
            { number: "(1)", text: "Beban studi Program Sarjana sekurang-kurangnya 144 SKS yang dijadwalkan untuk 8 (delapan) semester dan dapat ditempuh dalam masa studi paling lama 14 (empat belas) semester." },
          ],
        },
      ],
    },
  ],
  versions: [
    { version: "Versi 1.2", date: "2022-07-15", note: "Perubahan klausul evaluasi studi dan relaksasi administrasi permohonan cuti daring.", current: true },
    { version: "Versi 1.1", date: "2021-01-10", note: "Penyesuaian tata cara perkuliahan jarak jauh pada masa darurat.", current: false },
    { version: "Versi 1.0", date: "2018-03-04", note: "Naskah induk berbasis kerangka kualifikasi nasional.", current: false },
  ],
  related: [
    { id: "pedoman-akademik-2022", title: "SK Dekan No. 08/KD/2023", subtitle: "Petunjuk teknis pelaksanaan cuti dan registrasi susulan" },
    { id: "pedoman-akademik-2022", title: "Pedoman Administrasi Akademik 2022", subtitle: "Buku panduan mahasiswa program sarjana" },
  ],
};

export function getDocument(id: string): DocDetail | undefined {
  if (id === PR_14_2022.id) return PR_14_2022;
  const summary = DOCUMENTS.find((d) => d.id === id);
  if (!summary) return undefined;
  // Dokumen lain memakai kerangka detail yang sama sampai backend tersedia.
  return { ...PR_14_2022, ...summary };
}

import { Clipboard, Printer, Share2, Sparkles } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { StatusBadge } from "@/components/StatusBadge";
import { api } from "@/lib/api";
import { formatDateLong } from "@/lib/format";
import type { DocDetail } from "@/types";

export function DocumentDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [doc, setDoc] = useState<DocDetail | null | undefined>(undefined);

  useEffect(() => {
    if (!id) return;
    let cancelled = false;
    api.getDocument(id).then((d) => !cancelled && setDoc(d)).catch(() => !cancelled && setDoc(null));
    return () => {
      cancelled = true;
    };
  }, [id]);

  if (doc === undefined) return <p className="py-10 text-sm text-ink-muted">Memuat dokumen...</p>;
  if (doc === null) {
    return (
      <div className="flex flex-1 flex-col items-center justify-center gap-3 py-24 text-center">
        <h1 className="text-xl font-bold text-ink">Dokumen tidak ditemukan</h1>
        <Link to="/dokumen" className="text-sm text-aqua hover:underline">
          Kembali ke daftar dokumen
        </Link>
      </div>
    );
  }

  return (
    <div className="flex w-full flex-col gap-6 py-8">
      <nav className="flex flex-wrap items-center gap-1.5 text-[13px] text-ink-muted">
        <Link to="/dokumen" className="hover:text-aqua">
          Dokumen
        </Link>
        <span>/</span>
        <span className="max-w-[320px] truncate text-aqua">{doc.title}</span>
      </nav>

      <div className="flex flex-wrap items-center gap-2">
        <a href={`/api/files/${doc.id}`} target="_blank" rel="noreferrer" className="focus-ring flex items-center gap-1.5 rounded-full bg-white/[0.06] px-3.5 py-2 text-[13px] text-ink hover:bg-white/10">
          <Clipboard size={16} className="text-danger" />
          Unduh PDF Asli <span className="text-ink-muted">{(doc.size_kb / 1024).toFixed(1)} MB</span>
        </a>
        <button
          type="button"
          onClick={() => navigator.clipboard?.writeText(window.location.href).catch(() => {})}
          className="focus-ring flex items-center gap-1.5 rounded-full bg-white/[0.06] px-3.5 py-2 text-[13px] text-ink hover:bg-white/10"
        >
          <Share2 size={16} className="text-brand-tint" />
          Bagikan
        </button>
        <button type="button" onClick={() => window.print()} className="focus-ring flex h-9 w-9 items-center justify-center rounded-full bg-white/[0.06] text-ink hover:bg-white/10">
          <Printer size={16} />
        </button>
      </div>

      <div className="grid grid-cols-1 items-start gap-6 lg:grid-cols-12">
        {/* Panel baca */}
        <article className="relative overflow-hidden rounded-[28px] bg-white/[0.045] p-6 shadow-glass lg:col-span-8 sm:p-8">
          <header className="mb-6 border-b border-glass-border pb-6">
            <div className="mb-2.5 flex flex-wrap items-center gap-1.5">
              <StatusBadge status={doc.status} />
              <span className="rounded-full bg-white/[0.05] px-2.5 py-0.5 text-[11px] text-ink-soft">{doc.number}</span>
              <span className="rounded-full bg-aqua/15 px-2.5 py-0.5 text-[11px] text-aqua">Naskah Terverifikasi</span>
            </div>
            <h1 className="mb-2 text-2xl font-bold leading-snug tracking-tight text-ink">{doc.title}</h1>
            <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-[13px] text-ink-soft">
              <span>
                No. Registrasi: <span className="font-mono text-ink">{doc.number}</span>
              </span>
              <span>Ditetapkan {formatDateLong(doc.effective_date)}</span>
            </div>
          </header>

          <div className="grid grid-cols-1 gap-8 md:grid-cols-12">
            <nav className="sticky top-20 flex flex-col gap-1 rounded-2xl bg-white/[0.03] p-4 md:col-span-4" aria-label="Daftar isi">
              <div className="mb-2 flex items-center justify-between text-[11px] font-bold uppercase tracking-wide text-ink-muted">
                <span>Daftar Isi</span>
                <span className="text-aqua/80">{doc.chapters.length} Bab</span>
              </div>
              {doc.chapters.map((ch) => (
                <div key={ch.id} className="mb-1.5">
                  <a href={`#${ch.id}`} className="block rounded px-2 py-1 text-[12px] font-semibold text-ink-soft hover:text-ink">
                    {ch.label}: {ch.title}
                  </a>
                  <div className="ml-2 flex flex-col border-l border-glass-border pl-2">
                    {ch.articles.map((a) => (
                      <a
                        key={a.id}
                        href={`#${a.id}`}
                        className={`truncate rounded px-2 py-1 text-[12px] hover:text-aqua ${
                          a.featured ? "font-semibold text-aqua" : "text-ink-muted"
                        }`}
                      >
                        {a.number} ({a.title})
                      </a>
                    ))}
                  </div>
                </div>
              ))}
            </nav>

            <div className="flex flex-col gap-10 md:col-span-8">
              <section className="rounded-2xl bg-white/[0.02] p-4">
                <p className="mb-2 text-[12px] font-bold uppercase tracking-wide text-aqua">Konsiderans &amp; Dasar Hukum</p>
                <p className="mb-1 text-[12px] font-semibold uppercase text-ink">Menimbang:</p>
                <ol className="mb-3 list-[lower-alpha] space-y-1.5 pl-5 text-[13px] leading-relaxed text-ink-soft">
                  {doc.menimbang.map((t, i) => (
                    <li key={i}>{t}</li>
                  ))}
                </ol>
                <p className="mb-1 text-[12px] font-semibold uppercase text-ink">Mengingat:</p>
                <ol className="list-decimal space-y-1.5 pl-5 text-[13px] leading-relaxed text-ink-soft">
                  {doc.mengingat.map((t, i) => (
                    <li key={i}>{t}</li>
                  ))}
                </ol>
              </section>

              {doc.chapters.map((ch) => (
                <section key={ch.id} id={ch.id} className="scroll-mt-24">
                  <div className="mb-4 flex items-center gap-2.5">
                    <span className="rounded-md bg-aqua/15 px-2.5 py-1 font-mono text-[12px] font-bold text-aqua">{ch.label}</span>
                    <h2 className="text-[18px] font-bold uppercase tracking-tight text-ink">{ch.title}</h2>
                  </div>
                  <div className="flex flex-col gap-6">
                    {ch.articles.map((a) => (
                      <div
                        key={a.id}
                        id={a.id}
                        className={`scroll-mt-24 ${a.featured ? "relative rounded-2xl bg-aqua/[0.04] p-5 shadow-[inset_0_0_0_1px_rgba(115,250,236,0.2)]" : ""}`}
                      >
                        {a.featured && (
                          <span className="absolute -top-3 right-5 flex items-center gap-1 rounded-full bg-aqua px-3 py-0.5 text-[11px] font-bold text-base-deepest">
                            <Sparkles size={13} /> Paling sering dirujuk
                          </span>
                        )}
                        <div className="mb-2 flex items-center justify-between border-b border-glass-border pb-1.5">
                          <h3 className="text-[16px] font-bold text-aqua">{a.number}</h3>
                          <span className="text-[11px] text-ink-muted">{a.title}</span>
                        </div>
                        <div className="flex flex-col gap-2">
                          {a.clauses.map((c, i) => (
                            <div key={i} className="flex gap-2.5">
                              {c.number && <span className="w-6 shrink-0 font-mono text-[13px] font-semibold text-ink-muted">{c.number}</span>}
                              <p className="text-[14px] leading-relaxed text-ink">{c.text}</p>
                            </div>
                          ))}
                        </div>
                      </div>
                    ))}
                  </div>
                </section>
              ))}
            </div>
          </div>
        </article>

        {/* Panel metadata & asisten */}
        <aside className="flex flex-col gap-5 lg:sticky lg:top-20 lg:col-span-4">
          <section className="relative overflow-hidden rounded-[28px] bg-white/[0.06] p-6 shadow-glass">
            <div className="absolute -right-8 -top-8 h-44 w-44 rounded-full bg-lime/20 blur-2xl" aria-hidden="true" />
            <div className="relative flex flex-col gap-3">
              <span className="flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wide text-lime">
                <Sparkles size={15} /> Asisten Yuridis
              </span>
              <h2 className="text-lg font-bold leading-tight text-ink">Tanyakan Naskah Ini</h2>
              <p className="text-[13px] leading-relaxed text-ink-soft">
                Mulai tanya jawab spesifik mengenai pasal, mekanisme, atau sanksi dalam dokumen ini.
              </p>
              <button
                type="button"
                onClick={() => navigate(`/tanya?doc=${doc.id}`)}
                className="focus-ring flex w-full items-center justify-center gap-2 rounded-full bg-lime py-3 text-[14px] font-bold text-base-deepest shadow-lime-glow transition-transform active:scale-[0.98]"
              >
                Tanyakan Dokumen Ini
              </button>
            </div>
          </section>

          <section className="rounded-[28px] bg-white/[0.06] p-6 shadow-glass">
            <h2 className="mb-3 border-b border-glass-border pb-3 text-[15px] font-bold text-ink">Metadata Resmi</h2>
            <dl className="flex flex-col gap-2 text-[13px]">
              {[
                ["Nomor / Tahun", `${doc.number} / ${doc.year}`],
                ["Tanggal Berlaku", formatDateLong(doc.effective_date)],
                ["Penerbit", doc.issuer],
                ["Bahasa", doc.language],
                ["Sumber Legal", doc.source_url],
              ].map(([k, v]) => (
                <div key={k} className="flex items-center justify-between gap-3">
                  <dt className="text-ink-muted">{k}</dt>
                  <dd className="text-right font-medium text-ink">{v}</dd>
                </div>
              ))}
              <div className="flex items-center justify-between gap-3 border-t border-glass-border pt-2.5">
                <dt className="text-ink-muted">Status</dt>
                <dd>
                  <StatusBadge status={doc.status} />
                </dd>
              </div>
            </dl>
            <div className="mt-3 border-t border-glass-border pt-3">
              <p className="mb-1 text-[11px] uppercase tracking-wide text-ink-muted">Integritas hash (SHA-256)</p>
              <div className="flex items-center justify-between gap-2 rounded-lg bg-black/30 px-2.5 py-1.5 font-mono text-[11px] text-ink-soft">
                <span className="truncate">{doc.sha256}</span>
                <button
                  type="button"
                  onClick={() => navigator.clipboard?.writeText(doc.sha256).catch(() => {})}
                  className="focus-ring shrink-0 text-aqua"
                  aria-label="Salin hash"
                >
                  <Clipboard size={14} />
                </button>
              </div>
            </div>
          </section>

          <section className="rounded-[28px] bg-white/[0.06] p-6 shadow-glass">
            <h2 className="mb-3 border-b border-glass-border pb-3 text-[15px] font-bold text-ink">Riwayat &amp; Versi</h2>
            <div className="relative flex flex-col gap-4 pl-5 before:absolute before:bottom-1 before:left-1.5 before:top-1 before:w-px before:bg-glass-border">
              {doc.versions.map((v) => (
                <div key={v.version} className="relative">
                  <span
                    className={`absolute -left-5 top-1 h-3 w-3 rounded-full ring-4 ring-base ${
                      v.current ? "bg-aqua shadow-[0_0_10px_#73FAEC]" : "bg-ink-muted/40"
                    }`}
                  />
                  <div className="flex items-center justify-between">
                    <span className="text-[13px] font-bold text-ink">{v.version}</span>
                    {v.current && <span className="rounded bg-aqua/15 px-1.5 py-0.5 text-[10px] font-semibold text-aqua">Aktif</span>}
                  </div>
                  <span className="text-[11px] text-ink-muted">{formatDateLong(v.date)}</span>
                  <p className="mt-0.5 text-[12px] leading-snug text-ink-soft">{v.note}</p>
                </div>
              ))}
            </div>
          </section>

          {doc.related.length > 0 && (
            <section className="rounded-[28px] bg-white/[0.06] p-6 shadow-glass">
              <h2 className="mb-3 border-b border-glass-border pb-3 text-[15px] font-bold text-ink">Dokumen Terkait</h2>
              <div className="flex flex-col gap-1.5">
                {doc.related.map((r, i) => (
                  <Link
                    key={i}
                    to={`/dokumen/${r.id}`}
                    className="focus-ring rounded-xl bg-white/[0.03] p-3 transition-colors hover:bg-white/[0.08]"
                  >
                    <p className="text-[13px] font-semibold text-ink">{r.title}</p>
                    <p className="text-[12px] text-ink-muted">{r.subtitle}</p>
                  </Link>
                ))}
              </div>
            </section>
          )}
        </aside>
      </div>
    </div>
  );
}

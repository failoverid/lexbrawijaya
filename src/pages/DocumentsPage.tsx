import { Pin, Plus, Search, Table2 } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { DocumentCard } from "@/components/DocumentCard";
import { StatusBadge } from "@/components/StatusBadge";
import { JENIS } from "@/data/mock";
import { api } from "@/lib/api";
import { formatDate, formatSize } from "@/lib/format";
import type { DocSummary, DocType } from "@/types";

export function DocumentsPage() {
  const [params, setParams] = useSearchParams();
  const jenis = (params.get("jenis") as DocType | null) ?? null;
  const [query, setQuery] = useState(params.get("q") ?? "");
  const [items, setItems] = useState<DocSummary[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    api
      .listDocuments({ q: query, jenis })
      .then((res) => !cancelled && setItems(res.items))
      .finally(() => !cancelled && setLoading(false));
    return () => {
      cancelled = true;
    };
  }, [query, jenis]);

  const pinned = useMemo(() => items.filter((d) => d.pinned), [items]);
  const rest = useMemo(() => items.filter((d) => !d.pinned), [items]);
  const jenisLabel = JENIS.find((j) => j.id === (jenis ?? "semua"))?.label ?? "Semua";

  return (
    <div className="flex w-full flex-col gap-8 py-8">
      {/* Header */}
      <section className="flex flex-col items-start justify-between gap-5 lg:flex-row lg:items-center">
        <div className="flex max-w-[520px] flex-col gap-1.5">
          <span className="flex items-center gap-1.5 text-[11px] uppercase tracking-wider text-ink-muted">
            <span className="h-1.5 w-1.5 rounded-full bg-aqua" />
            Katalog Instrumen Sah
          </span>
          <h1 className="text-3xl font-bold tracking-tight text-ink">Dokumen</h1>
          <p className="text-[14px] leading-relaxed text-ink-soft">
            Repositori regulasi, statuta, dan instrumen hukum akademik terverifikasi secara terpadu.
          </p>
        </div>

        <div className="flex shrink-0 flex-nowrap items-center gap-3">
          <div className="glass-pill flex h-12 w-[260px] items-center gap-2 rounded-2xl px-4 sm:w-[320px]">
            <Search size={18} className="shrink-0 text-ink-muted" />
            <input
              value={query}
              onChange={(e) => {
                setQuery(e.target.value);
                const next = new URLSearchParams(params);
                if (e.target.value) next.set("q", e.target.value);
                else next.delete("q");
                setParams(next, { replace: true });
              }}
              placeholder="Cari judul, nomor, atau isi peraturan..."
              className="w-full min-w-0 bg-transparent text-[13px] text-ink placeholder:text-ink-muted focus:outline-none"
            />
          </div>
          <button
            type="button"
            className="focus-ring flex h-12 shrink-0 items-center gap-2 whitespace-nowrap rounded-2xl bg-brand px-5 text-[14px] font-bold text-ink shadow-[0_4px_24px_rgba(107,65,199,0.45)] transition-colors hover:bg-brand/90"
          >
            <Plus size={18} />
            Tambah Dokumen
          </button>
        </div>
      </section>

      {/* Sub-menu jenis (mirror dari sidebar, untuk layar kecil / akses cepat) */}
      <div className="-mt-3 flex flex-wrap gap-1.5 lg:hidden">
        {JENIS.map((j) => {
          const active = (jenis ?? "semua") === j.id;
          return (
            <Link
              key={j.id}
              to={j.id === "semua" ? "/dokumen" : `/dokumen?jenis=${j.id}`}
              className={`glass-pill rounded-full px-3 py-1.5 text-[12px] ${active ? "text-aqua" : "text-ink-soft"}`}
            >
              {j.label} <span className="text-ink-muted">({j.count})</span>
            </Link>
          );
        })}
      </div>

      {loading ? (
        <p className="text-sm text-ink-muted">Memuat dokumen...</p>
      ) : items.length === 0 ? (
        <p className="text-sm text-ink-muted">Tidak ada dokumen yang cocok dengan pencarian ini.</p>
      ) : (
        <>
          {pinned.length > 0 && (
            <section className="flex flex-col gap-4">
              <div className="flex items-center gap-2">
                <Pin size={16} className="text-brand-tint" />
                <h2 className="text-[13px] font-bold uppercase tracking-wide text-ink">
                  Disematkan <span className="font-normal normal-case text-ink-muted">({pinned.length} dokumen utama)</span>
                </h2>
              </div>
              <div className="grid grid-cols-1 gap-5 md:grid-cols-2 lg:grid-cols-3">
                {pinned.map((d, i) => (
                  <DocumentCard key={d.id} doc={d} glowIndex={i} />
                ))}
              </div>
            </section>
          )}

          <section className="flex flex-col gap-4">
            <div className="flex items-baseline gap-2">
              <h2 className="text-[13px] font-bold uppercase tracking-wide text-ink">Semua Dokumen</h2>
              <span className="text-[12px] text-ink-muted">({items.length} di {jenisLabel})</span>
            </div>
            {rest.length > 0 && (
              <div className="grid grid-cols-1 gap-5 md:grid-cols-2 lg:grid-cols-3">
                {rest.map((d, i) => (
                  <DocumentCard key={d.id} doc={d} glowIndex={i} />
                ))}
              </div>
            )}
          </section>

          <section className="overflow-hidden rounded-2xl bg-white/[0.03]">
            <div className="flex items-center gap-2 bg-white/[0.03] p-4">
              <Table2 size={18} className="text-aqua" />
              <h3 className="text-[12px] font-bold uppercase tracking-wide text-ink">Arsip Terstruktur</h3>
              <span className="text-[12px] text-ink-muted">Menampilkan {items.length} baris</span>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-[13px]">
                <thead>
                  <tr className="bg-white/[0.03] text-[11px] uppercase tracking-wide text-ink-muted">
                    <th className="px-5 py-3 font-semibold">Judul Dokumen</th>
                    <th className="px-3 py-3 font-semibold">Nomor</th>
                    <th className="px-3 py-3 font-semibold">Tahun</th>
                    <th className="px-3 py-3 font-semibold">Status</th>
                    <th className="px-3 py-3 font-semibold">Diperbarui</th>
                    <th className="px-5 py-3 text-right font-semibold">Aksi</th>
                  </tr>
                </thead>
                <tbody>
                  {items.map((d) => (
                    <tr key={d.id} className="transition-colors hover:bg-white/[0.04]">
                      <td className="px-5 py-3">
                        <Link to={`/dokumen/${d.id}`} className="font-medium text-ink hover:text-aqua">
                          {d.title}
                        </Link>
                      </td>
                      <td className="px-3 py-3 font-mono text-[12px] text-ink-soft">{d.number}</td>
                      <td className="px-3 py-3 text-ink-soft">{d.year}</td>
                      <td className="px-3 py-3">
                        <StatusBadge status={d.status} />
                      </td>
                      <td className="px-3 py-3 text-ink-soft">{formatDate(d.updated_at)} &middot; {formatSize(d.size_kb)}</td>
                      <td className="px-5 py-3 text-right">
                        <Link to={`/dokumen/${d.id}`} className="font-semibold text-aqua hover:underline">
                          Buka
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </>
      )}
    </div>
  );
}

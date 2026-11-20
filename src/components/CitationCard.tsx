import { ArrowUpRight, BookOpen } from "lucide-react";
import { Link } from "react-router-dom";
import { StatusBadge } from "./StatusBadge";
import type { Citation } from "@/types";

/** Kartu sumber rujukan: dipakai di baris sitasi jawaban. index = nomor [n]. */
export function CitationCard({ citation, index, id }: { citation: Citation; index: number; id?: string }) {
  const parts = citation.excerpt.split(citation.highlight);

  return (
    <div
      id={id}
      className="flex w-[300px] shrink-0 flex-col justify-between rounded-2xl bg-white/[0.04] p-4 shadow-md transition-all hover:bg-white/[0.07] hover:shadow-[0_8px_24px_rgba(107,65,199,0.25)]"
    >
      <div className="flex flex-col gap-2">
        <div className="flex items-start justify-between gap-2">
          <span className="rounded-md bg-aqua/10 px-2 py-0.5 text-[12px] font-bold text-aqua">
            [{index}] {citation.section}
          </span>
          <StatusBadge status={citation.status} />
        </div>
        <div>
          <h4 className="line-clamp-1 text-[13px] font-bold text-ink">{citation.doc_title}</h4>
          <p className="text-[11px] text-ink-muted">Tahun {citation.year}</p>
        </div>
        <p className="line-clamp-3 pt-1 text-[13px] italic leading-relaxed text-ink-soft">
          {parts.length === 2 ? (
            <>
              &ldquo;{parts[0]}
              <mark className="rounded bg-aqua/25 px-1 py-0.5 font-semibold not-italic text-aqua">
                {citation.highlight}
              </mark>
              {parts[1]}&rdquo;
            </>
          ) : (
            `"${citation.excerpt}"`
          )}
        </p>
      </div>
      <Link
        to={`/dokumen/${citation.doc_id}`}
        className="focus-ring mt-3 flex items-center justify-between pt-2 text-[12px] text-ink-muted transition-colors hover:text-aqua"
      >
        <span className="flex items-center gap-1">
          <BookOpen size={14} /> Buka naskah penuh
        </span>
        <ArrowUpRight size={14} />
      </Link>
    </div>
  );
}

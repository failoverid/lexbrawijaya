import { ArrowUpRight, FileText } from "lucide-react";
import { Link } from "react-router-dom";
import { StatusBadge } from "./StatusBadge";
import { formatDate, formatSize } from "@/lib/format";
import type { DocSummary } from "@/types";

const GLOWS = [
  "group-hover:shadow-[0_16px_48px_rgba(107,65,199,0.22)]",
  "group-hover:shadow-[0_16px_48px_rgba(115,250,236,0.18)]",
  "group-hover:shadow-[0_16px_48px_rgba(179,239,43,0.16)]",
];

export function DocumentCard({ doc, glowIndex = 0 }: { doc: DocSummary; glowIndex?: number }) {
  return (
    <Link
      to={`/dokumen/${doc.id}`}
      className={`group focus-ring relative flex flex-col justify-between overflow-hidden rounded-2xl bg-white/[0.045] p-5 shadow-[0_12px_36px_rgba(0,0,0,0.3)] transition-all duration-300 ${GLOWS[glowIndex % GLOWS.length]}`}
    >
      <div>
        <div className="mb-2.5 flex items-start justify-between gap-2">
          <StatusBadge status={doc.status} />
          <span className="text-[11px] text-ink-muted">
            {doc.number} &middot; {doc.year}
          </span>
        </div>
        <h3 className="mb-2 line-clamp-2 text-[17px] font-bold leading-snug text-ink transition-colors group-hover:text-aqua">
          {doc.title}
        </h3>
        <p className="line-clamp-2 text-[13px] text-ink-soft">{doc.summary}</p>
      </div>

      <div className="mt-4 flex items-center justify-between rounded-xl bg-white/[0.03] px-3 py-1.5 text-[11px] text-ink-muted">
        <span>{formatDate(doc.updated_at)}</span>
        <span>{formatSize(doc.size_kb)}</span>
        <span className="font-medium text-aqua">{doc.reference_count} Rujukan</span>
      </div>

      <div className="mt-3 flex items-center justify-between text-[12px]">
        <span className="flex items-center gap-1.5 text-ink-soft">
          <FileText size={16} className="text-danger" />
          PDF Resmi
        </span>
        <span className="flex items-center gap-1 font-semibold text-aqua">
          Buka sumber <ArrowUpRight size={14} />
        </span>
      </div>
    </Link>
  );
}

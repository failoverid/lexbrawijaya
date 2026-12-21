import { ChevronDown, CircleCheck, Circle, Clipboard, FileDown, Gauge, ThumbsDown, ThumbsUp } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router-dom";
import { CitationCard } from "./CitationCard";
import { VerdictBadge } from "./VerdictBadge";
import { formatDate } from "@/lib/format";
import { api } from "@/lib/api";
import type { AskResponse } from "@/types";

/** Pisah teks jawaban di penanda [n] agar bisa dirender sebagai tautan ke sitasi. */
function renderAnswer(text: string) {
  return text.split(/(\[\d+\])/g).map((part, i) => {
    const m = /^\[(\d+)\]$/.exec(part);
    if (!m) return <span key={i}>{part}</span>;
    return (
      <a
        key={i}
        href={`#citation-${m[1]}`}
        className="focus-ring mx-0.5 rounded bg-aqua/10 px-1 py-0.5 text-[13px] font-semibold text-aqua hover:bg-aqua/20"
      >
        {part}
      </a>
    );
  });
}

export function AnswerCard({ data }: { data: AskResponse }) {
  const [claimsOpen, setClaimsOpen] = useState(true);
  const [copied, setCopied] = useState(false);
  const [vote, setVote] = useState<1 | -1>();

  const rate = (value: 1 | -1) =>
    api.feedback(data.run_id, value).then(() => setVote(value)).catch((e: Error) => window.alert(e.message));

  if (data.verdict === "unknown") {
    return (
      <section className="glass flex flex-col gap-3 rounded-3xl p-6">
        <VerdictBadge verdict="unknown" />
        <p className="max-w-[760px] text-[15px] leading-relaxed text-ink-soft">{data.abstain_reason}</p>
        <div className="flex flex-wrap items-center gap-3 text-[12px] text-ink-muted">
          <span>Keyakinan {data.confidence.toFixed(2)}</span>
          <span>&middot;</span>
          <span>Ambang batas {data.confidence_threshold.toFixed(2)}</span>
        </div>
        <Link
          to="/dokumen"
          className="focus-ring mt-1 inline-flex w-fit items-center gap-2 rounded-full bg-white/[0.06] px-4 py-2 text-[13px] font-semibold text-ink transition-colors hover:bg-white/[0.12]"
        >
          Lihat dokumen terkait ({data.related_doc_count} naskah)
        </Link>
      </section>
    );
  }

  return (
    <section className="glass flex flex-col gap-4 rounded-3xl p-6">
      <div className="flex flex-wrap items-center justify-between gap-y-2">
        <div className="flex flex-wrap items-center gap-2">
          <VerdictBadge verdict="supported" />
          <span className="text-[12px] text-ink-muted">
            Berlaku per {formatDate(data.as_of)} &middot;{" "}
            <span className="font-medium text-aqua">Keyakinan {data.confidence.toFixed(2)}</span>
          </span>
        </div>
      </div>

      <p className="max-w-[760px] text-[15px] leading-[1.8] text-ink">{renderAnswer(data.answer)}</p>

      {data.claims.length > 0 && (
        <div className="rounded-2xl bg-base-deepest/40 p-4">
          <button
            type="button"
            onClick={() => setClaimsOpen((v) => !v)}
            aria-expanded={claimsOpen}
            className="focus-ring flex w-full items-center justify-between text-left"
          >
            <span className="flex items-center gap-2 text-[13px] font-bold text-ink">
              Klaim terverifikasi ({data.claims.filter((c) => c.supported).length}/{data.claims.length})
            </span>
            <ChevronDown size={18} className={`text-ink-muted transition-transform ${claimsOpen ? "rotate-180" : ""}`} />
          </button>
          {claimsOpen && (
            <ul className="mt-2.5 flex flex-col gap-1.5">
              {data.claims.map((c, i) => (
                <li key={i} className="flex items-start gap-2.5 rounded-xl bg-white/[0.02] p-2">
                  {c.supported ? (
                    <CircleCheck size={17} className="mt-0.5 shrink-0 text-lime" />
                  ) : (
                    <Circle size={17} className="mt-0.5 shrink-0 text-ink-muted" />
                  )}
                  <span className="flex flex-1 flex-wrap items-center justify-between gap-1 text-[13px]">
                    <span className="text-ink">{c.text}</span>
                    {c.citation_refs.length > 0 && (
                      <span className="shrink-0 rounded-full bg-aqua/10 px-2 py-0.5 text-[11px] text-aqua">
                        Terverifikasi {c.citation_refs.map((r) => `[${r}]`).join(" ")}
                      </span>
                    )}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}

      {data.citations.length > 0 && (
        <div className="flex flex-col gap-2">
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-bold uppercase tracking-wider text-ink-muted">Sumber rujukan</span>
            {data.citations.length > 2 && (
              <span className="text-[11px] text-ink-muted">Geser untuk melihat semua</span>
            )}
          </div>
          <div className="scrollbar-none flex gap-3 overflow-x-auto pb-1">
            {data.citations.map((c, i) => (
              <CitationCard key={c.passage_id} citation={c} index={i + 1} id={`citation-${i + 1}`} />
            ))}
          </div>
        </div>
      )}

      <div className="flex flex-wrap items-center justify-between gap-3 border-t border-glass-border pt-3">
        <span className="flex items-center gap-1.5 text-[12px] text-ink-muted">
          <Gauge size={14} />
          Latensi {(data.latency_ms / 1000).toFixed(1)} dtk &middot; {data.passages_analyzed} passage dianalisis
        </span>
        <div className="flex items-center gap-1.5">
          <button
            type="button"
            onClick={() => {
              navigator.clipboard?.writeText(data.answer).catch(() => {});
              setCopied(true);
              setTimeout(() => setCopied(false), 1500);
            }}
            className="focus-ring inline-flex items-center gap-1.5 rounded-full bg-white/[0.05] px-3 py-1.5 text-[12px] text-ink-soft transition-colors hover:bg-white/10 hover:text-ink"
          >
            <Clipboard size={14} />
            {copied ? "Tersalin!" : "Salin"}
          </button>
          <button
            type="button"
            onClick={() => window.print()}
            className="focus-ring inline-flex items-center gap-1.5 rounded-full bg-white/[0.05] px-3 py-1.5 text-[12px] text-ink-soft transition-colors hover:bg-white/10 hover:text-ink"
          >
            <FileDown size={14} />
            Ekspor PDF
          </button>
          <span className="mx-1 h-4 w-px bg-glass-border" />
          <button type="button" aria-label="Akurat" aria-pressed={vote === 1} onClick={() => rate(1)} className="focus-ring rounded-full p-1.5 text-ink-soft aria-pressed:text-lime hover:bg-white/10 hover:text-lime">
            <ThumbsUp size={16} />
          </button>
          <button type="button" aria-label="Perlu koreksi" aria-pressed={vote === -1} onClick={() => rate(-1)} className="focus-ring rounded-full p-1.5 text-ink-soft aria-pressed:text-danger hover:bg-white/10 hover:text-danger">
            <ThumbsDown size={16} />
          </button>
        </div>
      </div>
    </section>
  );
}

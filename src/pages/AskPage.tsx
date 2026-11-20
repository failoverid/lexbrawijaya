import { ShieldCheck } from "lucide-react";
import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { AnswerCard } from "@/components/AnswerCard";
import { AskComposer, type ComposerState } from "@/components/AskComposer";
import { SUGGESTIONS } from "@/data/mock";
import { api } from "@/lib/api";
import type { AskResponse } from "@/types";

// run_id -> hasil tanya, disimpan di memori tab ini saja (bukan dari server).
const runCache = new Map<string, { question: string; data: AskResponse }>();

export function AskPage() {
  const { runId } = useParams();
  const navigate = useNavigate();
  const [entry, setEntry] = useState(runId ? runCache.get(runId) : undefined);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    setEntry(runId ? runCache.get(runId) : undefined);
  }, [runId]);

  const ask = async (state: ComposerState) => {
    setBusy(true);
    try {
      const data = await api.ask({
        question: state.question,
        as_of: state.asOf,
        config: state.config,
        deep_search: state.deepSearch,
      });
      runCache.set(data.run_id, { question: state.question, data });
      navigate(`/tanya/${data.run_id}`);
    } finally {
      setBusy(false);
    }
  };

  if (!entry) {
    return (
      <div className="relative flex flex-1 flex-col items-center justify-center gap-8 py-16 text-center">
        <div
          className="pointer-events-none absolute left-1/2 top-1/2 h-[480px] w-[720px] -translate-x-1/2 -translate-y-1/2 rounded-full bg-aqua/5 blur-[140px]"
          aria-hidden="true"
        />
        <div className="relative flex flex-col items-center gap-3">
          <span className="inline-flex items-center gap-2 rounded-full bg-white/[0.04] px-3 py-1 text-[11px] uppercase tracking-wide text-aqua">
            <span className="h-1.5 w-1.5 rounded-full bg-aqua" />
            Asisten Yuridis &amp; Statuta
          </span>
          <h1 className="text-3xl font-bold tracking-tight text-ink sm:text-4xl">
            Halo, ada yang bisa dibantu?
          </h1>
          <p className="max-w-md text-[15px] text-ink-soft">
            Tanyakan apa saja tentang peraturan akademik, lengkap dengan sumbernya.
          </p>
        </div>

        <div className="relative flex w-full max-w-[820px] justify-center">
          <AskComposer onSubmit={ask} busy={busy} />
        </div>

        <div className="grid w-full max-w-[820px] grid-cols-1 gap-2.5 sm:grid-cols-3">
          {SUGGESTIONS.map((s) => (
            <button
              key={s.question}
              type="button"
              onClick={() => ask({ question: s.question, asOf: null, config: "B6", deepSearch: true })}
              className="focus-ring group flex flex-col items-start gap-1 rounded-[20px] bg-white/[0.04] p-4 text-left shadow-[0_4px_20px_rgba(0,0,0,0.25)] transition-colors hover:bg-white/[0.08]"
            >
              <span className="text-[11px] text-aqua/80">{s.tag}</span>
              <span className="text-[14px] leading-snug text-ink-soft group-hover:text-ink">{s.question}</span>
            </button>
          ))}
        </div>

        <p className="flex items-center gap-1.5 text-[12px] text-ink-muted/70">
          <ShieldCheck size={14} className="text-aqua/60" />
          Jawaban selalu disertai kutipan dokumen sumber.
        </p>
      </div>
    );
  }

  return (
    <div className="mx-auto flex w-full max-w-[820px] flex-1 flex-col gap-6 pb-32 pt-6">
      <div className="flex flex-col items-end gap-1.5 self-end">
        <div className="max-w-xl rounded-2xl rounded-tr-sm bg-brand/25 p-4 shadow-glass">
          <p className="text-[15px] leading-relaxed text-ink">{entry.question}</p>
        </div>
      </div>

      <AnswerCard data={entry.data} />

      <div className="sticky bottom-4 mt-2">
        <AskComposer onSubmit={ask} busy={busy} compact />
      </div>
    </div>
  );
}

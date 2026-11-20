import { ArrowUp, Calendar, Paperclip, Sparkles } from "lucide-react";
import { useRef, useState } from "react";
import { ConfigPicker } from "./ConfigPicker";
import { CONFIGS, DEFAULT_CONFIG } from "@/data/mock";
import type { ConfigId } from "@/types";

export interface ComposerState {
  question: string;
  asOf: string | null;
  config: ConfigId;
  deepSearch: boolean;
}

interface AskComposerProps {
  onSubmit: (state: ComposerState) => void;
  busy?: boolean;
  initialQuestion?: string;
  /** false = kartu besar untuk layar beranda; true = bar ramping yang menempel di bawah. */
  compact?: boolean;
}

export function AskComposer({ onSubmit, busy, initialQuestion = "", compact }: AskComposerProps) {
  const [question, setQuestion] = useState(initialQuestion);
  const [asOf, setAsOf] = useState<string | null>(null);
  const [config, setConfig] = useState<ConfigId>(DEFAULT_CONFIG);
  const [deepSearch, setDeepSearch] = useState(true);
  const [showDate, setShowDate] = useState(false);
  const taRef = useRef<HTMLTextAreaElement>(null);

  const submit = () => {
    const trimmed = question.trim();
    if (!trimmed || busy) return;
    onSubmit({ question: trimmed, asOf, config, deepSearch });
    if (!compact) return;
    setQuestion("");
  };

  return (
    <div
      className="glass flex w-full flex-col gap-1 rounded-glass p-2 transition-shadow focus-within:shadow-glass-focus"
    >
      <textarea
        ref={taRef}
        value={question}
        onChange={(e) => {
          setQuestion(e.target.value);
          e.target.style.height = "auto";
          e.target.style.height = `${e.target.scrollHeight}px`;
        }}
        onKeyDown={(e) => {
          if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            submit();
          }
        }}
        rows={compact ? 1 : 3}
        placeholder="Tanyakan sesuatu tentang peraturan..."
        className="max-h-40 w-full resize-none bg-transparent px-3 pt-2.5 text-[15px] leading-relaxed text-ink placeholder:text-ink-muted focus:outline-none"
      />

      <div className="flex flex-wrap items-center justify-between gap-2 px-1.5 pb-1">
        <div className="flex flex-wrap items-center gap-1.5">
          <button
            type="button"
            className="focus-ring rounded-full p-2 text-ink-soft transition-colors hover:bg-white/10 hover:text-ink"
            aria-label="Lampirkan dokumen"
            title="Lampirkan dokumen"
          >
            <Paperclip size={18} />
          </button>
          <button
            type="button"
            onClick={() => setDeepSearch((v) => !v)}
            aria-pressed={deepSearch}
            className={`glass-pill flex h-8 items-center gap-1.5 rounded-full px-3 text-[13px] ${
              deepSearch ? "text-ink" : "text-ink-muted"
            }`}
          >
            <Sparkles size={14} className="text-aqua" />
            Pencarian mendalam
          </button>
          <div className="relative">
            <button
              type="button"
              onClick={() => setShowDate((v) => !v)}
              aria-pressed={showDate}
              className={`glass-pill flex h-8 items-center gap-1.5 rounded-full px-3 text-[13px] ${
                asOf ? "text-ink" : "text-ink-muted"
              }`}
            >
              <Calendar size={14} />
              {asOf ? `Berlaku per ${asOf}` : "Berlaku per tanggal"}
            </button>
            {showDate && (
              <div className="glass-overlay absolute bottom-full left-0 z-50 mb-2 rounded-2xl p-3">
                <label className="flex flex-col gap-1.5 text-[12px] text-ink-muted">
                  Tanggal acuan
                  <input
                    type="date"
                    value={asOf ?? ""}
                    onChange={(e) => setAsOf(e.target.value || null)}
                    className="focus-ring rounded-lg border border-glass-border bg-base-deepest px-2 py-1.5 text-[13px] text-ink"
                  />
                </label>
                {asOf && (
                  <button
                    type="button"
                    onClick={() => {
                      setAsOf(null);
                      setShowDate(false);
                    }}
                    className="focus-ring mt-2 text-[12px] text-ink-muted underline-offset-2 hover:text-ink hover:underline"
                  >
                    Hapus tanggal
                  </button>
                )}
              </div>
            )}
          </div>
        </div>

        <div className="flex items-center gap-2">
          <ConfigPicker value={config} onChange={setConfig} />
          <button
            type="button"
            onClick={submit}
            disabled={!question.trim() || busy}
            aria-label="Kirim pertanyaan"
            className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-lime text-base shadow-lime-glow transition-transform active:scale-95 disabled:cursor-not-allowed disabled:opacity-40"
          >
            <ArrowUp size={20} strokeWidth={2.5} />
          </button>
        </div>
      </div>
      <p className="sr-only" aria-live="polite">
        {CONFIGS.find((c) => c.id === config)?.hint}
      </p>
    </div>
  );
}

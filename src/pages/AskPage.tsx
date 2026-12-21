import { ShieldCheck } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router-dom";
import { AnswerCard } from "@/components/AnswerCard";
import { AskComposer, type ComposerState } from "@/components/AskComposer";
import { SUGGESTIONS } from "@/data/mock";
import { api } from "@/lib/api";
import type { AskResponse } from "@/types";

export function AskPage() {
  const { convId } = useParams();
  const [params] = useSearchParams();
  const docId = params.get("doc") ?? undefined;
  const navigate = useNavigate();
  const [turns, setTurns] = useState<AskResponse[]>([]);
  const [pending, setPending] = useState("");
  const [error, setError] = useState("");
  const busy = pending !== "";
  // percakapan yang giliran-gilirannya sedang ada di layar
  const shown = useRef<string>();

  useEffect(() => {
    if (convId && convId === shown.current) return;
    shown.current = convId;
    setTurns([]);
    setError("");
    if (!convId) return;
    api
      .getConversation(convId)
      .then((t) => shown.current === convId && setTurns(t))
      .catch((e: Error) => shown.current === convId && setError(e.message));
  }, [convId]);

  const ask = async (state: ComposerState) => {
    if (busy) return;
    setPending(state.question);
    setError("");
    try {
      const data = await api.ask({
        question: state.question,
        as_of: state.asOf,
        config: state.config,
        deep_search: state.deepSearch,
        conversation_id: convId,
        doc_id: docId,
      });
      setTurns((t) => [...t, data]);
      const next = data.conversation_id;
      if (next && next !== convId) {
        shown.current = next;
        navigate(`/tanya/${next}${docId ? `?doc=${docId}` : ""}`);
      }
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setPending("");
    }
  };

  const notices = (
    <>
      {docId && (
        <p className="text-[12px] text-ink-muted">
          Pencarian dibatasi ke satu dokumen.{" "}
          <Link to="/tanya" className="text-aqua hover:underline">Cari di semua dokumen</Link>
        </p>
      )}
      {busy && <p role="status" className="text-[13px] text-aqua">Mencari dan memverifikasi jawaban...</p>}
      {error && <p role="alert" className="text-[13px] text-danger">{error}</p>}
    </>
  );

  if (turns.length === 0 && !convId) {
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

        <div className="relative flex flex-col gap-1">{notices}</div>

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
      {turns.map((t) => (
        <div key={t.run_id} className="flex flex-col gap-4">
          <div className="max-w-xl self-end rounded-2xl rounded-tr-sm bg-brand/25 p-4 shadow-glass">
            <p className="text-[15px] leading-relaxed text-ink">{t.question}</p>
          </div>
          <AnswerCard data={t} />
        </div>
      ))}
      {pending && (
        <div className="max-w-xl self-end rounded-2xl rounded-tr-sm bg-brand/25 p-4 shadow-glass">
          <p className="text-[15px] leading-relaxed text-ink">{pending}</p>
        </div>
      )}
      {notices}

      <div className="sticky bottom-4 mt-2">
        <AskComposer onSubmit={ask} busy={busy} compact />
      </div>
    </div>
  );
}

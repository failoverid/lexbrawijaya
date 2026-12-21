import { Trash2 } from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "@/lib/api";
import type { Conversation } from "@/types";

export function HistoryPage() {
  const [items, setItems] = useState<Conversation[]>();
  const [error, setError] = useState("");
  const fail = (e: Error) => setError(e.message);

  useEffect(() => {
    api.listConversations().then(setItems).catch(fail);
  }, []);

  const remove = (c: Conversation) => {
    if (!window.confirm(`Hapus percakapan "${c.title}"?`)) return;
    api
      .deleteConversation(c.id)
      .then(() => setItems((list) => list?.filter((x) => x.id !== c.id)))
      .catch(fail);
  };

  return (
    <div className="mx-auto flex w-full max-w-[820px] flex-col gap-4 py-8">
      <h1 className="text-3xl font-bold tracking-tight text-ink">Riwayat</h1>
      {error && <p role="alert" className="text-[13px] text-danger">{error}</p>}
      {!items && !error && <p className="text-sm text-ink-muted">Memuat riwayat...</p>}
      {items?.length === 0 && <p className="text-sm text-ink-muted">Belum ada percakapan.</p>}
      <ul className="flex flex-col gap-2">
        {items?.map((c) => (
          <li key={c.id} className="flex items-center gap-3 rounded-2xl bg-white/[0.045] px-4 py-3">
            <Link to={`/tanya/${c.id}`} className="focus-ring min-w-0 flex-1">
              <p className="truncate text-[14px] text-ink hover:text-aqua">{c.title}</p>
              <p className="text-[11px] text-ink-muted">{new Date(c.updated * 1000).toLocaleString("id-ID")}</p>
            </Link>
            <button type="button" onClick={() => remove(c)} aria-label={`Hapus ${c.title}`} className="focus-ring rounded-full p-2 text-ink-soft hover:text-danger">
              <Trash2 size={16} />
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}

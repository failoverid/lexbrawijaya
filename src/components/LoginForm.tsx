import { useState, type FormEvent } from "react";
import { Logo } from "./Logo";
import { api } from "@/lib/api";

const field = "focus-ring rounded-xl border border-glass-border bg-base-deepest px-3 py-2.5 text-[14px] text-ink";

export function LoginForm({ onDone }: { onDone: () => void }) {
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const data = new FormData(e.currentTarget);
    setBusy(true);
    setError("");
    try {
      await api.login(String(data.get("name")).trim(), String(data.get("password")));
      onDone();
    } catch (err) {
      setError((err as Error).message);
      setBusy(false);
    }
  };

  return (
    <main className="flex min-h-screen items-center justify-center bg-base px-4 text-ink">
      <form onSubmit={submit} className="glass flex w-full max-w-sm flex-col gap-4 rounded-3xl p-8">
        <div className="flex items-center gap-3">
          <Logo size={32} />
          <h1 className="text-lg font-bold">Masuk ke LexBrawijaya</h1>
        </div>
        <label className="flex flex-col gap-1.5 text-[13px] text-ink-soft">
          Nama pengguna
          <input name="name" required autoFocus autoComplete="username" maxLength={80} className={field} />
        </label>
        <label className="flex flex-col gap-1.5 text-[13px] text-ink-soft">
          Kata sandi
          <input name="password" type="password" required autoComplete="current-password" maxLength={200} className={field} />
        </label>
        {error && <p role="alert" className="text-[13px] text-danger">{error}</p>}
        <button type="submit" disabled={busy} className="focus-ring rounded-full bg-lime py-3 text-[14px] font-bold text-base-deepest disabled:opacity-40">
          {busy ? "Memeriksa..." : "Masuk"}
        </button>
      </form>
    </main>
  );
}

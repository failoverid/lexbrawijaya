import { FileText, History, MessageSquare, X } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, NavLink, useLocation, useSearchParams } from "react-router-dom";
import { Logo } from "./Logo";
import { api } from "@/lib/api";
import type { JenisCount } from "@/types";

interface SidebarProps {
  /** Hanya dipakai di layar kecil (drawer). */
  open: boolean;
  onClose: () => void;
}

const item =
  "focus-ring relative flex w-full items-center gap-3 rounded-none px-3.5 py-2.5 text-sm transition-colors";
const on = "bg-aqua/10 text-aqua font-semibold shadow-[inset_3px_0_0_#73FAEC]";
const off = "text-ink-soft hover:bg-white/[0.06] hover:text-ink";

export function Sidebar({ open, onClose }: SidebarProps) {
  const { pathname } = useLocation();
  const [params] = useSearchParams();
  const [jenis, setJenis] = useState<JenisCount[]>([]);

  useEffect(() => {
    let cancelled = false;
    api.listJenis().then((j) => !cancelled && setJenis(j)).catch(() => { });
    return () => {
      cancelled = true;
    };
  }, []);

  const inDokumen = pathname.startsWith("/dokumen");
  const activeJenis = pathname === "/dokumen" ? (params.get("jenis") ?? "semua") : null;

  return (
    <>
      <div
        className={`fixed inset-0 z-40 bg-base-deepest/70 backdrop-blur-sm transition-opacity lg:hidden ${open ? "opacity-100" : "pointer-events-none opacity-0"
          }`}
        onClick={onClose}
        aria-hidden="true"
      />

      <aside
        className={`glass fixed bottom-4 left-4 top-4 z-50 flex w-[260px] flex-col rounded-3xl transition-transform duration-300 lg:translate-x-0 ${open ? "translate-x-0" : "-translate-x-[120%]"
          }`}
        aria-label="Navigasi utama"
      >
        <div className="flex shrink-0 items-center gap-3 p-4">
          <Logo size={32} />
          <div className="min-w-0 leading-tight">
            <p className="truncate text-[15px] font-bold tracking-tight text-ink">LexBrawijaya</p>
            <p className="truncate text-[11px] text-ink-muted" title="Legal Division Document Based">
              Legal Division Document Based
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="focus-ring ml-auto rounded-full p-1.5 text-ink-soft hover:bg-white/10 lg:hidden"
            aria-label="Tutup menu"
          >
            <X size={18} />
          </button>
        </div>

        <nav className="flex flex-1 flex-col gap-1 overflow-y-auto px-3 pb-3" aria-label="Menu">
          <NavLink
            to="/tanya"
            onClick={onClose}
            className={({ isActive }) => `${item} ${isActive ? on : off}`}
          >
            <MessageSquare size={18} />
            Tanya Jawab
          </NavLink>

          <NavLink
            to="/dokumen"
            onClick={onClose}
            className={() => `${item} ${inDokumen ? on : off}`}
          >
            <FileText size={18} />
            Dokumen
          </NavLink>

          {inDokumen && (
            <ul className="ml-[22px] flex flex-col gap-0.5 border-l border-glass-border pl-2" aria-label="Jenis dokumen">
              {jenis.map((j) => {
                const active = activeJenis === j.id;
                return (
                  <li key={j.id}>
                    <Link
                      to={j.id === "semua" ? "/dokumen" : `/dokumen?jenis=${j.id}`}
                      onClick={onClose}
                      aria-current={active ? "page" : undefined}
                      className={`focus-ring flex items-center justify-between px-3 py-2 text-[13px] transition-colors ${active ? "bg-white/10 text-ink font-medium" : "text-ink-soft hover:bg-white/[0.06] hover:text-ink"
                        }`}
                    >
                      <span className={active ? "text-aqua" : ""}>{j.label}</span>
                      <span className="rounded-full bg-white/[0.08] px-2 py-0.5 text-[11px] text-ink-soft">
                        {j.count}
                      </span>
                    </Link>
                  </li>
                );
              })}
            </ul>
          )}

          <NavLink
            to="/riwayat"
            onClick={onClose}
            className={({ isActive }) => `${item} ${isActive ? on : off}`}
          >
            <History size={18} />
            Riwayat
          </NavLink>
        </nav>
      </aside>
    </>
  );
}

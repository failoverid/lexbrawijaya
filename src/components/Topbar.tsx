import { LogOut, Menu } from "lucide-react";

interface TopbarProps {
  onOpenMenu: () => void;
  user: string | null;
  onLogout: () => void;
}

export function Topbar({ onOpenMenu, user, onLogout }: TopbarProps) {
  return (
    <header className="glass sticky top-4 z-30 mx-4 mb-4 flex h-14 items-center justify-between gap-3 rounded-3xl px-4 sm:px-6">
      <div className="flex min-w-0 items-center gap-3">
        <button
          type="button"
          onClick={onOpenMenu}
          className="focus-ring rounded-full p-2 text-ink-soft transition-colors hover:bg-white/10 hover:text-ink lg:hidden"
          aria-label="Buka menu"
        >
          <Menu size={20} />
        </button>
        <span className="truncate text-[13px] font-medium tracking-tight text-ink sm:text-[14px]">
          AI Kebijakan Akademik Berbasis Dokumen Divisi Hukum UB
        </span>
      </div>

      {user && (
        <div className="flex shrink-0 items-center gap-2">
          <span className="hidden text-[13px] text-ink-soft sm:inline">{user}</span>
          <button
            type="button"
            onClick={onLogout}
            className="glass-pill focus-ring flex h-9 items-center gap-2 rounded-2xl px-4 text-[13px] font-medium text-ink transition-all hover:bg-white/15 hover:shadow-glass-sm"
          >
            <LogOut size={15} className="text-aqua" />
            <span>Keluar</span>
          </button>
        </div>
      )}
    </header>
  );
}

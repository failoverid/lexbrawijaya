import { useCallback, useEffect, useState } from "react";
import { Outlet } from "react-router-dom";
import { Sidebar } from "./Sidebar";
import { Topbar } from "./Topbar";
import { LoginForm } from "./LoginForm";
import { api } from "@/lib/api";
import type { Me } from "@/types";

/** Kerangka halaman: cahaya ambient, sidebar kaca, topbar, dan konten. */
export function AppShell() {
  const [menuOpen, setMenuOpen] = useState(false);
  const [me, setMe] = useState<Me>();
  const [error, setError] = useState("");

  const loadMe = useCallback(() => {
    api.me().then(setMe).catch((e: Error) => setError(e.message));
  }, []);
  useEffect(loadMe, [loadMe]);

  if (error) return <p role="alert" className="p-8 text-danger">Server tidak bisa dihubungi: {error}</p>;
  if (!me) return null;
  if (me.auth_required && !me.name) return <LoginForm onDone={loadMe} />;

  const logout = () => api.logout().finally(() => window.location.assign("/"));

  return (
    <div className="relative min-h-screen overflow-x-clip bg-base text-ink">
      <div
        className="pointer-events-none fixed -left-24 -top-32 h-[640px] w-[640px] rounded-full bg-brand/20 blur-[140px]"
        aria-hidden="true"
      />
      <div
        className="pointer-events-none fixed -bottom-40 -right-24 h-[640px] w-[640px] rounded-full bg-aqua/10 blur-[160px]"
        aria-hidden="true"
      />

      <Sidebar open={menuOpen} onClose={() => setMenuOpen(false)} />

      <div className="relative z-10 flex min-h-screen flex-col lg:pl-[292px]">
        <Topbar onOpenMenu={() => setMenuOpen(true)} user={me.name} onLogout={logout} />
        <main className="flex flex-1 flex-col px-4 pb-10 sm:px-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

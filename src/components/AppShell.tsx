import { useState } from "react";
import { Outlet } from "react-router-dom";
import { Sidebar } from "./Sidebar";
import { Topbar } from "./Topbar";

/** Kerangka halaman: cahaya ambient, sidebar kaca, topbar, dan konten. */
export function AppShell() {
  const [menuOpen, setMenuOpen] = useState(false);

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
        <Topbar onOpenMenu={() => setMenuOpen(true)} />
        <main className="flex flex-1 flex-col px-4 pb-10 sm:px-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

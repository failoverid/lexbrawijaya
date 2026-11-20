import type { DocStatus } from "@/types";

const STYLES: Record<DocStatus, { label: string; box: string; dot: string }> = {
  berlaku: { label: "Berlaku", box: "bg-lime/15 text-lime", dot: "bg-lime" },
  diubah: { label: "Diubah", box: "bg-white/10 text-ink-soft", dot: "bg-ink-muted" },
  dicabut: { label: "Dicabut", box: "bg-danger-subtle text-danger", dot: "bg-danger" },
};

/** Status keberlakuan dokumen. Teks selalu ikut tampil, tidak hanya warna. */
export function StatusBadge({ status }: { status: DocStatus }) {
  const s = STYLES[status];
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-[11px] font-medium ${s.box}`}
    >
      <span className={`h-1.5 w-1.5 rounded-full ${s.dot}`} />
      {s.label}
    </span>
  );
}

import { useEffect, useRef, useState, type ReactNode } from "react";

interface PopoverProps {
  trigger: (ctl: { open: boolean; toggle: () => void }) => ReactNode;
  children: (close: () => void) => ReactNode;
  placement?: "bottom" | "top";
  align?: "left" | "right";
  className?: string;
}

/** Panel mengambang sederhana: tutup saat klik di luar atau tekan Esc. */
export function Popover({
  trigger,
  children,
  placement = "bottom",
  align = "left",
  className = "",
}: PopoverProps) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;
    const onDown = (e: MouseEvent) => {
      if (!ref.current?.contains(e.target as Node)) setOpen(false);
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOpen(false);
    };
    document.addEventListener("mousedown", onDown);
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("mousedown", onDown);
      document.removeEventListener("keydown", onKey);
    };
  }, [open]);

  return (
    <div ref={ref} className="relative">
      {trigger({ open, toggle: () => setOpen((o) => !o) })}
      {open && (
        <div
          className={`glass-overlay absolute z-50 min-w-56 rounded-2xl p-1.5 ${
            placement === "top" ? "bottom-full mb-2" : "top-full mt-2"
          } ${align === "right" ? "right-0" : "left-0"} ${className}`}
        >
          {children(() => setOpen(false))}
        </div>
      )}
    </div>
  );
}

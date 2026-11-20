import { Check, ChevronDown } from "lucide-react";
import { Popover } from "./Popover";
import { CONFIGS } from "@/data/mock";
import type { ConfigId } from "@/types";

interface ConfigPickerProps {
  value: ConfigId;
  onChange: (v: ConfigId) => void;
}

/** Pemilih konfigurasi pembanding B0-B6 (lihat definisi di dokumen TBP). */
export function ConfigPicker({ value, onChange }: ConfigPickerProps) {
  const current = CONFIGS.find((c) => c.id === value) ?? CONFIGS[CONFIGS.length - 1]!;

  return (
    <Popover
      align="right"
      trigger={({ toggle, open }) => (
        <button
          type="button"
          onClick={toggle}
          aria-expanded={open}
          className="focus-ring glass-pill flex h-8 items-center gap-1.5 rounded-full px-3 text-[13px] text-ink-soft"
        >
          <span className="h-1.5 w-1.5 rounded-full bg-aqua" />
          <span className="text-ink-muted">Konfigurasi:</span>
          <span className="font-medium text-ink">{current.id}</span>
          <ChevronDown size={14} className="text-ink-muted" />
        </button>
      )}
    >
      {(close) => (
        <ul role="listbox" aria-label="Pilih konfigurasi" className="flex max-h-80 flex-col gap-0.5 overflow-y-auto">
          {CONFIGS.map((c) => (
            <li key={c.id}>
              <button
                type="button"
                role="option"
                aria-selected={c.id === value}
                onClick={() => {
                  onChange(c.id);
                  close();
                }}
                className="focus-ring flex w-full items-start gap-2 rounded-xl px-3 py-2 text-left transition-colors hover:bg-white/[0.08]"
              >
                <span className="mt-0.5 w-4 shrink-0 text-aqua">
                  {c.id === value && <Check size={14} />}
                </span>
                <span className="min-w-0">
                  <span className="block text-[13px] font-medium text-ink">
                    {c.id} &middot; {c.label}
                  </span>
                  <span className="block truncate text-[11px] text-ink-muted">{c.hint}</span>
                </span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </Popover>
  );
}

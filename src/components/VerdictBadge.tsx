import { CircleCheck, TriangleAlert } from "lucide-react";
import type { Verdict } from "@/types";

export function VerdictBadge({ verdict }: { verdict: Verdict }) {
  if (verdict === "supported") {
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full bg-lime/15 px-3 py-1 text-[13px] font-semibold text-lime">
        <CircleCheck size={15} />
        Didukung
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1.5 rounded-full bg-brand/15 px-3 py-1 text-[13px] font-semibold text-brand-tint">
      <TriangleAlert size={15} />
      Bukti tidak cukup
    </span>
  );
}

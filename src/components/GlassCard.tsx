import type { HTMLAttributes } from "react";

/** Permukaan kaca generik untuk kartu/panel. */
export function GlassCard({ className = "", ...rest }: HTMLAttributes<HTMLDivElement>) {
  return <div className={`glass rounded-glass ${className}`} {...rest} />;
}

interface AvatarProps {
  name: string;
  size?: number;
}

function initials(name: string): string {
  return name
    .replace(/^(dr|prof|ir)\.?\s+/i, "")
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((w) => w[0]!.toUpperCase())
    .join("");
}

/** Avatar inisial, pengganti foto profil placeholder dari ekspor Stitch. */
export function Avatar({ name, size = 32 }: AvatarProps) {
  return (
    <div
      className="flex shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-brand to-brand-shade text-ink ring-1 ring-glass-border"
      style={{ width: size, height: size, fontSize: size * 0.38 }}
      aria-hidden="true"
    >
      {initials(name)}
    </div>
  );
}

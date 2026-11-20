export function PlaceholderPage({ title, text }: { title: string; text: string }) {
  return (
    <div className="flex flex-1 flex-col items-center justify-center gap-2 py-24 text-center">
      <h1 className="text-xl font-bold tracking-tight text-ink">{title}</h1>
      <p className="max-w-sm text-sm text-ink-soft">{text}</p>
    </div>
  );
}

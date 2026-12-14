/** JSON (or any value) pretty-printed in mono, scrollable. */
export function CodeBlock({ value, label }: { value: unknown; label?: string }) {
  const text = typeof value === 'string' ? value : JSON.stringify(value, null, 2);
  return (
    <pre
      aria-label={label}
      className="max-h-80 overflow-auto rounded-lg border border-line-2 bg-card p-3 font-mono text-xs leading-relaxed text-ink-2"
    >
      {text}
    </pre>
  );
}

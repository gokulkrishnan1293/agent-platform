// A stable, mirrored dot pattern keeps each agent recognizable across views.
const palettes = [
  'bg-accent-soft text-accent',
  'bg-link-soft text-link',
  'bg-memory-soft text-memory',
] as const;

export function AgentMark({ name, small = false }: { name: string; small?: boolean }) {
  let seed = 2166136261;
  for (const c of name) seed = Math.imul(seed ^ c.charCodeAt(0), 16777619);
  const palette = palettes[(seed >>> 0) % palettes.length];
  return (
    <span
      aria-hidden
      className={`grid shrink-0 place-items-center rounded-xl ${small ? 'size-9' : 'size-12'} ${palette}`}
    >
      <svg viewBox="0 0 28 28" className={small ? 'size-6' : 'size-8'}>
        {Array.from({ length: 49 }, (_, i) => {
          const x = i % 7,
            y = Math.floor(i / 7);
          const on = seed & (1 << (4 * y + Math.min(x, 6 - x)));
          return (
            <circle
              key={i}
              cx={x * 4 + 2}
              cy={y * 4 + 2}
              r={on ? 1.65 : 1.15}
              fill="currentColor"
              opacity={on ? 1 : 0.16}
            />
          );
        })}
      </svg>
    </span>
  );
}

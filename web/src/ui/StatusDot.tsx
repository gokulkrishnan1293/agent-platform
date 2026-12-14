const TONES = { good: 'bg-accent', warn: 'bg-warn', bad: 'bg-danger', neutral: 'bg-event-input' } as const;

/** A small status dot; `live` pulses (stops under prefers-reduced-motion). */
export function StatusDot({ tone, live = false }: { tone: keyof typeof TONES; live?: boolean }) {
  return (
    <span
      aria-hidden
      className={`inline-block size-2 rounded-full ${TONES[tone]} ${live ? 'animate-pulse motion-reduce:animate-none' : ''}`}
    />
  );
}

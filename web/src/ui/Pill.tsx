import type { ReactNode } from 'react';

const TONES = {
  good: 'bg-accent-soft text-accent-ink',
  warn: 'bg-warn-soft text-warn-ink',
  bad: 'bg-danger-soft text-danger',
  neutral: 'bg-chip text-ink-2',
  memory: 'bg-memory-soft text-memory-ink',
} as const;

export type PillTone = keyof typeof TONES;

export function Pill({ tone = 'neutral', children }: { tone?: PillTone; children: ReactNode }) {
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-medium ${TONES[tone]}`}
    >
      {children}
    </span>
  );
}

import type { ReactNode } from 'react';
import { Link } from 'react-router-dom';

const TONES = {
  neutral: 'text-muted',
  running: 'text-link',
  attention: 'text-danger',
  draft: 'text-warn-ink',
  memory: 'text-memory',
} as const;

export type ActivityTone = keyof typeof TONES;

type Props = { to: string; label: string; tone?: ActivityTone; title: ReactNode; detail: ReactNode };

/** One activity tile on a list page: a coloured label, what it is about, and what to do. The tile is a link. */
export function ActivityTile({ to, label, tone = 'neutral', title, detail }: Props) {
  return (
    <Link
      to={to}
      className="flex min-w-0 flex-col gap-1.5 rounded-xl border border-line bg-surface px-4 py-3.5 shadow-sm transition-shadow hover:shadow-md"
    >
      <span className={`text-[11px] font-semibold tracking-[0.08em] uppercase ${TONES[tone]}`}>{label}</span>
      <span className="flex min-w-0 items-center gap-2 truncate font-mono text-[13px]">{title}</span>
      <span className="truncate text-[13px] text-ink-2">{detail}</span>
    </Link>
  );
}

import type { ReactNode } from 'react';

export type BarItem = { id: string; where: string | null; message: string; tone: 'bad' | 'warn' | 'change' };

const TONES = { bad: 'text-danger', warn: 'text-warn-ink', change: 'text-warn-ink' } as const;

type Props = {
  items: BarItem[];
  /** The count and what it is, e.g. "2 problems" or "2 changes vs live 0.1.0". */
  summary: string;
  tone: 'bad' | 'change';
  onSelect: (step: string) => void;
  action?: ReactNode;
};

/** The bar under a builder canvas: each problem (or change) with its step; choosing one selects that step. */
export function ProblemsBar({ items, summary, tone, onSelect, action }: Props) {
  if (!items.length) return null;
  return (
    <section
      aria-label={summary}
      className="m-3 mt-0 flex max-h-40 flex-col gap-1 overflow-y-auto rounded-xl border border-line bg-surface px-3.5 py-2.5 shadow-sm"
    >
      <div className="flex flex-wrap items-center gap-3">
        <span
          className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${tone === 'bad' ? 'bg-danger-soft text-danger' : 'bg-warn-soft text-warn-ink'}`}
        >
          {summary}
        </span>
        {action && <span className="ml-auto text-[13px]">{action}</span>}
      </div>
      <ul className="flex flex-col">
        {items.map((item) => (
          <li key={item.id} className="flex items-baseline gap-2 font-mono text-xs">
            {item.where ? (
              <button
                type="button"
                onClick={() => item.where && onSelect(item.where)}
                className="shrink-0 font-semibold text-link hover:underline"
              >
                {item.where}
              </button>
            ) : (
              <span className="shrink-0 text-muted">whole definition</span>
            )}
            <span className={TONES[item.tone]}>{item.message}</span>
          </li>
        ))}
      </ul>
    </section>
  );
}

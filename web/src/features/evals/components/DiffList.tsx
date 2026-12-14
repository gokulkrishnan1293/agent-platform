import type { DiffEntry } from '../types';

const LABEL = { missed: 'Missed', extra: 'Extra', changed: 'Changed', failed: 'Failed' } as const;
const show = (value: unknown) => (value === undefined ? '' : JSON.stringify(value));

/** What made a case fall short: missed and extra items, changed fields, a failed run. */
export function DiffList({ diff }: { diff: DiffEntry[] }) {
  if (diff.length === 0) return <p className="text-xs text-muted">Matches the expected output.</p>;
  return (
    <ul className="flex flex-col gap-1.5 text-xs">
      {diff.map((entry, i) => (
        <li key={i} className="grid grid-cols-[4.5rem_1fr] gap-2">
          <span className={entry.kind === 'extra' ? 'text-warn-ink' : 'text-danger'}>
            {LABEL[entry.kind]}
          </span>
          <span className="min-w-0 break-words">
            <span className="font-mono text-ink-2">{entry.path || 'run'}</span> {entry.reason}
            {entry.expected !== undefined && (
              <span className="block font-mono text-muted">expected {show(entry.expected)}</span>
            )}
            {entry.actual !== undefined && (
              <span className="block font-mono text-muted">actual {show(entry.actual)}</span>
            )}
          </span>
        </li>
      ))}
    </ul>
  );
}

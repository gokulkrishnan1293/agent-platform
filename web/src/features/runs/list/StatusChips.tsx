import type { Run } from '../api';

const CHIPS = [
  { label: 'All', status: '' },
  { label: 'Succeeded', status: 'succeeded' },
  { label: 'Failed', status: 'failed' },
  { label: 'Running', status: 'running' },
];

type Props = { rows: Run[]; status: string; onStatus: (status: string) => void };

/** Status chips with the count of each among the runs loaded. */
export function StatusChips({ rows, status, onStatus }: Props) {
  return (
    <div role="group" aria-label="Status" className="flex flex-wrap gap-2">
      {CHIPS.map((chip) => {
        const count = chip.status ? rows.filter((r) => r.status === chip.status).length : rows.length;
        const on = chip.status === status;
        return (
          <button
            key={chip.label}
            type="button"
            aria-pressed={on}
            onClick={() => onStatus(chip.status)}
            className={
              'rounded-full border px-3 py-1 text-sm ' +
              (on ? 'border-ink bg-ink text-white' : 'border-line bg-surface text-ink-2 hover:bg-soft')
            }
          >
            {chip.label} <span className={on ? 'text-white/70' : 'text-muted'}>{count}</span>
          </button>
        );
      })}
    </div>
  );
}

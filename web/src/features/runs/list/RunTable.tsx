import { Fragment, useState } from 'react';
import { formatDay } from '../../../lib/format';
import type { Run } from '../api';
import { ChildRows } from './ChildRows';
import { byDay } from './runRowParts';
import { RunRow } from './RunRow';

const HEADINGS = ['What ran', 'Status', 'Mode', 'Duration', 'Tokens', 'Queued'];

/** Runs grouped by day, newest first; a workflow run expands to show its child runs. */
export function RunTable({ rows }: { rows: Run[] }) {
  const [open, setOpen] = useState<Set<string>>(new Set());
  const toggle = (id: string) =>
    setOpen((now) => {
      const next = new Set(now);
      if (!next.delete(id)) next.add(id);
      return next;
    });
  return (
    <div className="overflow-x-auto rounded-2xl border border-line bg-surface shadow-sm">
      <table className="w-full text-left text-sm whitespace-nowrap">
        <thead className="bg-soft text-xs text-muted">
          <tr>
            <th aria-label="Expand" />
            {HEADINGS.map((label) => (
              <th className={'py-3 font-medium ' + (label === 'What ran' ? 'pr-4' : 'px-4')} key={label}>
                {label}
              </th>
            ))}
          </tr>
        </thead>
        {byDay(rows, formatDay).map(([day, runs]) => (
          <tbody key={day}>
            <tr className="border-t border-line">
              <th colSpan={7} scope="rowgroup" className="px-4 pt-4 pb-1 text-xs font-semibold text-ink-2">
                {day}
              </th>
            </tr>
            {runs.map((run) => (
              <Fragment key={run.id}>
                <RunRow run={run} open={open.has(run.id)} onToggle={() => toggle(run.id)} />
                {open.has(run.id) && <ChildRows parent={run.id} />}
              </Fragment>
            ))}
          </tbody>
        ))}
      </table>
    </div>
  );
}

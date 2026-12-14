import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Panel, Pill } from '../../../ui';
import type { AwaitingCase } from '../types';

const DAY = 86_400_000;

/** Runs whose episode still awaits feedback, with their age against the agent's `window_days`. */
export function WaitingCases({ cases, windows }: { cases: AwaitingCase[]; windows: Record<string, number> }) {
  const [now] = useState(() => Date.now());
  return (
    <Panel>
      <h3 className="mb-1 font-semibold">Waiting for feedback</h3>
      <p className="mb-3 text-xs text-muted">
        Past its window a case becomes unreviewed: still a precedent, never a confirmation.
      </p>
      {cases.length === 0 ? (
        <p className="text-sm text-muted">Nothing waiting.</p>
      ) : (
        <ul className="flex flex-col divide-y divide-line-2">
          {cases.map((c) => {
            const age = Math.max(0, (now - new Date(c.ended_at).getTime()) / DAY);
            const window = windows[c.agent] ?? 30;
            return (
              <li key={c.run_id} className="flex flex-wrap items-center gap-3 py-2 text-sm">
                <span className="font-mono">{c.case_key ?? '—'}</span>
                <span className="text-xs text-muted">{c.agent}</span>
                <Pill tone={age > window * 0.8 ? 'warn' : 'neutral'}>
                  {age.toFixed(1)} of {window} days
                </Pill>
                <Link className="ml-auto text-xs text-link-ink hover:underline" to={'/runs/' + c.run_id}>
                  Open run
                </Link>
              </li>
            );
          })}
        </ul>
      )}
    </Panel>
  );
}

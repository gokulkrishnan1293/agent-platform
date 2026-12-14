import { Link } from 'react-router-dom';

import { Pill } from '../../../ui';
import { formatScore } from '../score';
import type { CaseResult } from '../types';
import { DiffList } from './DiffList';

/** One row per case: pass, score, tags, and its diff and run trace on expand. */
export function ResultsTable({ results }: { results: CaseResult[] }) {
  return (
    <ul className="flex flex-col divide-y divide-line-2 rounded-xl border border-line">
      {results.map((r) => (
        <li key={r.case_id}>
          <details className="group">
            <summary className="flex cursor-pointer flex-wrap items-center gap-3 px-4 py-2.5 text-sm hover:bg-soft">
              {r.passed == null ? (
                <Pill>{r.run_status}</Pill>
              ) : (
                <Pill tone={r.passed ? 'good' : 'bad'}>{r.passed ? 'Pass' : 'Fail'}</Pill>
              )}
              <span className="font-mono text-xs text-ink-2">
                {r.case_id.slice(-8)} · r{r.case_revision}
              </span>
              {r.tags.map((t) => (
                <Pill key={t}>{t}</Pill>
              ))}
              <span className="ml-auto font-mono">{formatScore(r.score)}</span>
            </summary>
            <div className="flex flex-col gap-2 px-4 pb-3">
              <DiffList diff={r.diff ?? []} />
              <Link to={`/runs/${r.run_id}`} className="text-xs font-medium text-accent">
                Open run trace ↗
              </Link>
            </div>
          </details>
        </li>
      ))}
    </ul>
  );
}

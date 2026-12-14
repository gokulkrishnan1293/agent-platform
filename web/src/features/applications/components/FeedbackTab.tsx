import { Link } from 'react-router-dom';
import { formatTime } from '../../../lib/format';
import { Panel, Pill } from '../../../ui';
import { useApplicationFeedback } from '../hooks/useApplications';
import type { Application, FeedbackRow } from '../types';
import { WaitingCases } from './WaitingCases';

const TONE = { processed: 'good', queued: 'neutral', superseded: 'neutral', failed: 'bad' } as const;

/** Final answers received, with per-item outcomes, and the cases still waiting for one. */
export function FeedbackTab({ application }: { application: Application }) {
  const feedback = useApplicationFeedback(application.name);
  const windows = Object.fromEntries(
    application.agents.map((a) => [a.agent, a.feedback_policy?.window_days ?? 30]),
  );
  if (feedback.error) return <p role="alert">{feedback.error.message}</p>;
  if (!feedback.data) return <p role="status">Loading feedback…</p>;
  return (
    <div className="flex flex-col gap-4">
      <Panel>
        <h3 className="mb-1 font-semibold">Received</h3>
        <p className="mb-3 text-xs text-muted">
          Sent with <span className="font-mono">POST /applications/{application.name}/feedback</span>, keyed
          by case and revision; a higher revision replaces an earlier one&apos;s effects.
        </p>
        {feedback.data.feedback.length === 0 ? (
          <p className="text-sm text-muted">No feedback yet.</p>
        ) : (
          <ul className="flex flex-col divide-y divide-line-2">
            {feedback.data.feedback.map((row) => (
              <Received key={row.id} row={row} />
            ))}
          </ul>
        )}
      </Panel>
      <WaitingCases cases={feedback.data.awaiting} windows={windows} />
    </div>
  );
}

function Received({ row }: { row: FeedbackRow }) {
  return (
    <li className="flex flex-wrap items-center gap-3 py-2 text-sm">
      <span className="font-mono">{row.case_key}</span>
      <span className="text-xs text-muted">
        {row.agent} · rev {row.revision}
        {row.source ? ` · ${row.source}` : ''}
      </span>
      <Pill tone={TONE[row.status]}>{row.status}</Pill>
      {Object.entries(row.outcomes).map(([outcome, n]) => (
        <Pill key={outcome} tone={outcome === 'confirmed' ? 'good' : 'warn'}>
          {n} {outcome}
        </Pill>
      ))}
      {row.error && <span className="text-xs text-danger">{row.error.message}</span>}
      <span className="ml-auto text-xs text-muted">{formatTime(row.received_at)}</span>
      <Link className="text-xs text-link-ink hover:underline" to={'/runs/' + row.run_id}>
        Open run
      </Link>
    </li>
  );
}

import { useState } from 'react';

import { Button, Pill } from '../../../ui';
import { useEvalActions, useEvalRuns } from '../hooks/useEvals';
import { formatScore } from '../score';
import type { EvalSet } from '../types';
import { CompareView } from './CompareView';
import { EvalRunView } from './EvalRunView';

type Props = { set: EvalSet; versions: string[]; minimums?: Record<string, number | null> };
const SELECT = 'rounded-lg border border-line bg-surface px-3 py-2 font-mono text-xs';

/** Start an eval run on the draft or a version; pick one to inspect, or two to compare. */
export function RunsPanel({ set, versions, minimums }: Props) {
  const runs = useEvalRuns(set.id);
  const { start } = useEvalActions(set.agent);
  const [version, setVersion] = useState('draft');
  const [picked, setPicked] = useState<string[]>([]);
  const toggle = (id: string) =>
    setPicked((now) => (now.includes(id) ? now.filter((p) => p !== id) : [...now.slice(-1), id]));
  const run = () =>
    start.mutate(
      { eval_set: set.id, version, concurrency: 4 },
      { onSuccess: (r) => setPicked([r.eval_run_id]) },
    );
  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center gap-2">
        <select
          aria-label="Version to evaluate"
          className={SELECT}
          value={version}
          onChange={(e) => setVersion(e.target.value)}
        >
          {['draft', ...versions].map((v) => (
            <option key={v}>{v}</option>
          ))}
        </select>
        <Button variant="primary" disabled={start.isPending || set.cases === 0} onClick={run}>
          Run evals
        </Button>
        {set.cases === 0 && <span className="text-xs text-muted">Add cases first.</span>}
        {start.isError && <span className="text-xs text-danger">{start.error.message}</span>}
        <span className="ml-auto text-xs text-muted">Pick two runs to compare them.</span>
      </div>
      <ul className="flex flex-col divide-y divide-line-2 rounded-xl border border-line text-sm">
        {(runs.data ?? []).map((r) => (
          <li key={r.id}>
            <label className="flex cursor-pointer items-center gap-3 px-4 py-2 hover:bg-soft">
              <input type="checkbox" checked={picked.includes(r.id)} onChange={() => toggle(r.id)} />
              <Pill tone={r.status === 'succeeded' ? 'good' : r.status === 'failed' ? 'bad' : 'neutral'}>
                {r.status}
              </Pill>
              <span className="font-mono text-xs">{r.agent_version}</span>
              <span className="text-xs text-muted">{new Date(r.started_at).toLocaleString()}</span>
              <span className="ml-auto font-mono">{formatScore(r.summary?.metrics.score)}</span>
            </label>
          </li>
        ))}
        {runs.data?.length === 0 && <li className="px-4 py-3 text-muted">No eval runs yet.</li>}
      </ul>
      {picked.length === 1 && picked[0] && <EvalRunView id={picked[0]} minimums={minimums} />}
      {picked.length === 2 && picked[0] && picked[1] && <CompareView a={picked[0]} b={picked[1]} />}
    </div>
  );
}

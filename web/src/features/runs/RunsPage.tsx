import { useQuery } from '@tanstack/react-query';
import { Link, useSearchParams } from 'react-router-dom';
import { Button, INPUT_CLASS, Panel } from '../../ui';
import { listRuns } from './api';
import { RunTable } from './RunTable';

export function RunsPage() {
  const [params, set] = useSearchParams();
  const query = params.toString();
  const runs = useQuery({ queryKey: ['runs', query], queryFn: () => listRuns(query), refetchInterval: 5000 });
  const change = (key: string, value: string) => {
    const next = new URLSearchParams(params);
    if (key !== 'offset') next.delete('offset');
    if (value) next.set(key, value);
    else next.delete(key);
    set(next, { replace: true });
  };
  const offset = Number(params.get('offset') ?? 0);
  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-xl font-semibold tracking-tight">Run history</h2>
        <Button onClick={() => set({})}>Clear filters</Button>
      </div>
      <div className="grid grid-cols-2 gap-2 lg:grid-cols-5">
        {['agent', 'version', 'application_id'].map((key) => (
          <input
            key={key}
            aria-label={key}
            className={INPUT_CLASS}
            placeholder={key === 'application_id' ? 'Application ID' : 'Filter by ' + key}
            value={params.get(key) ?? ''}
            onChange={(e) => change(key, e.target.value)}
          />
        ))}
        {Object.entries({
          mode: ['playground', 'tool_test', 'application', 'eval'],
          status: ['queued', 'running', 'succeeded', 'failed', 'cancelled'],
        }).map(([key, values]) => (
          <select
            key={key}
            aria-label={key}
            className={INPUT_CLASS}
            value={params.get(key) ?? ''}
            onChange={(e) => change(key, e.target.value)}
          >
            <option value="">Any {key}</option>
            {values.map((v) => (
              <option key={v}>{v}</option>
            ))}
          </select>
        ))}
      </div>
      {runs.error && <p role="alert">{runs.error.message}</p>}
      {runs.isPending && <p>Loading runs…</p>}
      {runs.data?.length === 0 && (
        <Panel>
          No runs found.{' '}
          <Link to="/agents" className="text-link">
            Open an agent to start a playground run →
          </Link>
        </Panel>
      )}
      {!!runs.data?.length && <RunTable rows={runs.data} />}
      {(offset > 0 || runs.data?.length === 100) && (
        <div className="flex gap-2">
          <Button disabled={!offset} onClick={() => change('offset', String(offset - 100))}>
            Previous
          </Button>
          <Button disabled={runs.data?.length !== 100} onClick={() => change('offset', String(offset + 100))}>
            Next
          </Button>
        </div>
      )}
    </div>
  );
}

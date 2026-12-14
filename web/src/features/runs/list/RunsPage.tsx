import { useQuery } from '@tanstack/react-query';
import { Link, useSearchParams } from 'react-router-dom';
import { Button, INPUT_CLASS, ListPage, Panel } from '../../../ui';
import { listRuns } from '../api';
import { RunFilters } from './RunFilters';
import { RunTable } from './RunTable';
import { StatusChips } from './StatusChips';

const PAGE = 100;

/** Every top-level run (docs/10-ui.md#runs-list): status chips, search, filters, day groups. */
export function RunsPage() {
  const [params, set] = useSearchParams();
  const change = (key: string, value: string) => {
    const next = new URLSearchParams(params);
    if (key !== 'offset') next.delete('offset');
    if (value) next.set(key, value);
    else next.delete(key);
    set(next, { replace: true });
  };
  const server = new URLSearchParams(params);
  ['status', 'q'].forEach((key) => server.delete(key));
  const runs = useQuery({
    queryKey: ['runs', server.toString()],
    queryFn: () => listRuns(server.toString()),
    refetchInterval: 5000,
  });
  const status = params.get('status') ?? '';
  const q = (params.get('q') ?? '').trim().toLowerCase();
  const loaded = runs.data ?? [];
  const shown = loaded
    .filter((r) => !status || r.status === status)
    .filter((r) => !q || r.id.toLowerCase().includes(q) || (r.case_key ?? '').toLowerCase().includes(q));
  const offset = Number(params.get('offset') ?? 0);
  return (
    <ListPage eyebrow="Observe" title="Runs" actions={<Button onClick={() => set({})}>Clear filters</Button>}>
      <div className="flex flex-wrap items-center gap-3">
        <StatusChips rows={loaded} status={status} onStatus={(s) => change('status', s)} />
        <input
          aria-label="Search runs"
          className={INPUT_CLASS + ' ml-auto sm:max-w-xs'}
          placeholder="Search run id or case key"
          value={params.get('q') ?? ''}
          onChange={(e) => change('q', e.target.value)}
        />
      </div>
      <RunFilters params={params} change={change} />
      {runs.error && <p role="alert">{runs.error.message}</p>}
      {runs.isPending && <p role="status">Loading runs…</p>}
      {runs.data && shown.length === 0 && (
        <Panel>
          No runs found.{' '}
          <Link to="/agents" className="text-link">
            Open an agent to start a playground run →
          </Link>
        </Panel>
      )}
      {shown.length > 0 && <RunTable rows={shown} />}
      {(offset > 0 || loaded.length === PAGE) && (
        <div className="flex gap-2">
          <Button disabled={!offset} onClick={() => change('offset', String(offset - PAGE))}>
            Previous
          </Button>
          <Button disabled={loaded.length !== PAGE} onClick={() => change('offset', String(offset + PAGE))}>
            Next
          </Button>
        </div>
      )}
    </ListPage>
  );
}

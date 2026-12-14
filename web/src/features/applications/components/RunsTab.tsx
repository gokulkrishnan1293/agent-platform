import { useQuery } from '@tanstack/react-query';
import { Panel } from '../../../ui';
import { listRuns, RunTable } from '../../runs';
import type { Application } from '../types';

/** This application's runs; each opens in the run inspector. */
export function RunsTab({ application }: { application: Application }) {
  const filters = new URLSearchParams({ application_id: application.id, mode: 'application', limit: '100' });
  const runs = useQuery({
    queryKey: ['runs', 'application', application.id],
    queryFn: () => listRuns(filters.toString()),
    refetchInterval: 5_000,
  });
  if (runs.error) return <p role="alert">{runs.error.message}</p>;
  if (!runs.data) return <p role="status">Loading runs…</p>;
  if (runs.data.length === 0) {
    return (
      <Panel>
        <p className="text-sm text-muted">
          No runs yet. The consuming system calls{' '}
          <span className="font-mono">POST /applications/{application.name}/runs</span>.
        </p>
      </Panel>
    );
  }
  return <RunTable rows={runs.data} />;
}

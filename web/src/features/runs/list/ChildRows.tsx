import { useQuery } from '@tanstack/react-query';
import { listRuns } from '../api';
import { RunRow } from './RunRow';

/** The child runs of a workflow run, indented under it; fetched when it is expanded. */
export function ChildRows({ parent }: { parent: string }) {
  const filters = new URLSearchParams({ parent_run_id: parent, limit: '100' }).toString();
  const children = useQuery({
    queryKey: ['runs', 'children', parent],
    queryFn: () => listRuns(filters),
    refetchInterval: 5_000,
  });
  const note = children.error
    ? children.error.message
    : !children.data
      ? 'Loading child runs…'
      : children.data.length === 0
        ? 'No child runs yet.'
        : null;
  if (note) {
    return (
      <tr className="border-t border-line-2 bg-card">
        <td />
        <td colSpan={6} className="py-2 pl-8 text-xs text-muted" role={children.error ? 'alert' : 'status'}>
          {note}
        </td>
      </tr>
    );
  }
  return (
    <>
      {(children.data ?? []).map((run) => (
        <RunRow key={run.id} run={run} child />
      ))}
    </>
  );
}

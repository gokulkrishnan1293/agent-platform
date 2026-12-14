import { Pill, StatusDot } from '../../../ui';
import { useHealth } from '../hooks/useHealth';

/** Top-bar badge: is the API up, and does it reach a migrated database? */
export function HealthBadge() {
  const { data, isPending, isError } = useHealth();
  if (isPending) {
    return (
      <Pill>
        <StatusDot tone="neutral" live /> Checking
      </Pill>
    );
  }
  if (isError) {
    return (
      <Pill tone="bad">
        <StatusDot tone="bad" /> API unreachable
      </Pill>
    );
  }
  const { database } = data;
  const title = database.ok
    ? `Postgres ${database.server_version} · pgvector ${database.pgvector_version} · migration ${database.migration ?? 'none'}`
    : `Database error: ${database.error}`;
  return (
    <span title={title}>
      <Pill tone={database.ok ? 'good' : 'warn'}>
        <StatusDot tone={database.ok ? 'good' : 'warn'} /> {database.ok ? 'Database ok' : 'Database down'}
      </Pill>
    </span>
  );
}

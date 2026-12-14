import { formatTime } from '../../../lib/format';
import { Button, Pill } from '../../../ui';
import { useVersionActions } from '../hooks/useAgents';
import type { Draft, PinnedBy, VersionSummary } from '../types';

type Props = {
  name: string;
  versions: VersionSummary[];
  onView?: (version: string) => void;
  onRestored?: (draft: Draft) => void;
  applications?: PinnedBy[];
};

/** Published versions, newest first, with note and date. Actions show when the caller handles them. */
export function VersionList({ name, versions, onView, onRestored, applications = [] }: Props) {
  const actions = useVersionActions(name);
  if (versions.length === 0) return <p className="text-sm text-muted">Nothing published yet.</p>;
  return (
    <ul className="flex flex-col gap-2">
      {versions.map((v) => (
        <li key={v.version} className="flex flex-wrap items-center gap-3 rounded-lg border border-line-2 p-3">
          <span className="font-mono text-sm">{v.version}</span>
          <Pill tone={v.status === 'published' ? 'good' : 'warn'}>{v.status}</Pill>
          <span className="text-xs text-muted">{formatTime(v.published_at)}</span>
          <span className="flex-1 text-sm text-ink-2">{v.note ?? ''}</span>
          {applications
            .filter((a) => a.version === v.version)
            .map((a) => (
              <Pill key={a.name} tone="neutral">
                {a.name}
              </Pill>
            ))}
          {onView && <Button onClick={() => onView(v.version)}>View</Button>}
          {onRestored && (
            <Button
              onClick={() => actions.restore.mutate(v.version, { onSuccess: (draft) => onRestored(draft) })}
            >
              New draft from this
            </Button>
          )}
          {onView && v.status === 'published' && (
            <Button onClick={() => actions.deprecate.mutate(v.version)}>Deprecate</Button>
          )}
        </li>
      ))}
    </ul>
  );
}

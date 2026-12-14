import { Button, Pill } from '../../../ui';
import { useWorkflowActions, useWorkflowVersions } from '../hooks/useWorkflow';
import type { WorkflowDraft } from '../types';

type Props = { name: string; onView: (version: string) => void; onRestored: (draft: WorkflowDraft) => void };

/** Published versions, newest first: view one, make another live (a rollback), or start the draft from it. */
export function WorkflowVersions({ name, onView, onRestored }: Props) {
  const versions = useWorkflowVersions(name);
  const { live, restore } = useWorkflowActions(name);
  if (versions.isPending) return <p className="text-sm text-muted">Loading versions…</p>;
  if (versions.isError) return <p className="text-sm text-danger">{versions.error.message}</p>;
  if (!versions.data.length)
    return <p className="text-sm text-muted">Nothing published yet. Build the workflow, then Publish.</p>;
  return (
    <ul className="flex flex-col divide-y divide-line rounded-2xl border border-line bg-surface">
      {versions.data.map((v) => (
        <li key={v.version} className="flex flex-wrap items-center gap-3 px-4 py-3">
          <span className="font-mono text-sm">{v.version}</span>
          {v.live && <Pill tone="good">live</Pill>}
          {v.status === 'deprecated' && <Pill tone="warn">deprecated</Pill>}
          <span className="text-sm text-ink-2">{v.note ?? ''}</span>
          <span className="text-xs text-muted">
            {v.published_by} · {new Date(v.published_at).toLocaleString()}
          </span>
          <span className="ml-auto flex gap-2">
            <Button onClick={() => onView(v.version)}>View</Button>
            <Button onClick={() => restore.mutate(v.version, { onSuccess: onRestored })}>
              Edit as draft
            </Button>
            {!v.live && (
              <Button variant="primary" disabled={live.isPending} onClick={() => live.mutate(v.version)}>
                Make live
              </Button>
            )}
          </span>
        </li>
      ))}
      {(live.isError || restore.isError) && (
        <li className="px-4 py-2 text-sm text-danger">{(live.error ?? restore.error)?.message}</li>
      )}
    </ul>
  );
}

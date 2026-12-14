import type { WorkflowChanges } from '../types';

const ROWS: [keyof WorkflowChanges, string][] = [
  ['breaking', 'Breaking'],
  ['steps_added', 'Steps added'],
  ['steps_removed', 'Steps removed'],
  ['agents', 'Agents'],
  ['tools_added', 'Tools added'],
  ['tools_removed', 'Tools removed'],
];

/** What the draft changes against the live version, and what blocks publishing it. */
export function WorkflowChangeList({ changes }: { changes: WorkflowChanges }) {
  const rows = ROWS.filter(([key]) => (changes[key] as string[]).length > 0);
  return (
    <div className="flex flex-col gap-3 text-sm">
      <p className="text-muted">
        {changes.live_version ? `Against live ${changes.live_version}` : 'Nothing is live yet'}
        {changes.same_as_live && ' · the draft is the same as the live version'}
      </p>
      {rows.length > 0 && (
        <dl className="grid grid-cols-[8rem_1fr] gap-x-3 gap-y-1">
          {rows.map(([key, label]) => (
            <div key={key} className="contents">
              <dt className="text-muted">{label}</dt>
              <dd className="font-mono text-xs">{(changes[key] as string[]).join(', ')}</dd>
            </div>
          ))}
        </dl>
      )}
      {changes.blocking.length > 0 && (
        <ul aria-label="Blocking problems" className="flex flex-col gap-1 text-danger">
          {changes.blocking.map((p, i) => (
            <li key={i} className="text-xs">
              {p.step && <span className="font-mono">{p.step}: </span>}
              {p.message}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

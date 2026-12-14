import type { PublishChanges } from '../../agents';

/** The publish dialog's list of changes against the last published version, and what blocks it. */
export function ChangeSummary({ changes }: { changes: PublishChanges }) {
  const rows: [string, string[]][] = [
    ['Breaking contract changes', changes.breaking],
    ['Steps added', changes.steps_added],
    ['Steps removed', changes.steps_removed],
    ['Skills', changes.skills],
    ['Tools added', changes.tools_added],
    ['Tools removed', changes.tools_removed],
    ['Model', changes.model ? [changes.model] : []],
  ];
  const shown = rows.filter(([, items]) => items.length > 0);
  return (
    <div className="flex flex-col gap-3 text-sm">
      <p className="text-ink-2">
        {changes.base_version ? `Against ${changes.base_version}.` : 'First version of this agent.'} Model
        check: {changes.model_check}.
      </p>
      {shown.length === 0 && changes.base_version && (
        <p className="text-muted">No changes to steps, skills, tools or contract.</p>
      )}
      <dl className="flex flex-col gap-2">
        {shown.map(([label, items]) => (
          <div key={label}>
            <dt
              className={`text-xs font-medium uppercase ${label.startsWith('Breaking') ? 'text-danger' : 'text-muted'}`}
            >
              {label}
            </dt>
            {items.map((item) => (
              <dd key={item} className="font-mono text-xs">
                {item}
              </dd>
            ))}
          </div>
        ))}
      </dl>
      {changes.blocking.length > 0 && (
        <ul aria-label="Blocking problems" className="flex flex-col gap-1 rounded-lg bg-danger-soft p-3">
          {changes.blocking.map((p, index) => (
            <li key={index} className="text-xs text-danger">
              {p.step && <span className="font-mono">{p.step}: </span>}
              {p.message}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

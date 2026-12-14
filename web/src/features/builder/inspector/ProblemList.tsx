import type { Problem } from '../../agents';

/** Problems found when the draft was last saved, for one step or the agent. */
export function ProblemList({ problems }: { problems: Problem[] }) {
  if (problems.length === 0) return null;
  return (
    <ul
      aria-label="Problems"
      className="flex flex-col gap-1 rounded-lg border border-danger-soft bg-danger-soft/40 p-2.5"
    >
      {problems.map((p, index) => (
        <li key={index} className={`text-xs ${p.severity === 'error' ? 'text-danger' : 'text-warn-ink'}`}>
          <span className="font-medium">{p.severity === 'error' ? 'Error' : 'Warning'}</span>
          {p.field && <span className="font-mono"> {p.field}</span>}: {p.message}
        </li>
      ))}
    </ul>
  );
}

import { Pill } from '../../../ui';
import type { Application } from '../types';

type Props = { applications: Application[]; selected?: string; onSelect: (name: string) => void };

/** The left column: each application with its status and what it pins. */
export function ApplicationList({ applications, selected, onSelect }: Props) {
  if (applications.length === 0) {
    return <p className="p-4 text-sm text-muted">No applications yet.</p>;
  }
  return (
    <ul className="flex flex-col gap-1" aria-label="Applications">
      {applications.map((app) => {
        const review = app.agents.reduce((n, a) => n + a.to_review, 0);
        const pins = app.agents.map((a) => `${a.agent}@${a.pinned_version}`).join(', ');
        return (
          <li key={app.name}>
            <button
              type="button"
              aria-current={app.name === selected}
              onClick={() => onSelect(app.name)}
              className="w-full rounded-xl px-3 py-2.5 text-left hover:bg-soft aria-[current=true]:bg-accent-soft"
            >
              <span className="flex items-center gap-2">
                <span className="font-medium">{app.name}</span>
                {app.status === 'paused' && <Pill tone="warn">paused</Pill>}
                {review > 0 && <Pill tone="memory">{review} to review</Pill>}
              </span>
              <span className="block truncate font-mono text-xs text-muted">
                {pins || 'No agents linked'}
              </span>
            </button>
          </li>
        );
      })}
    </ul>
  );
}

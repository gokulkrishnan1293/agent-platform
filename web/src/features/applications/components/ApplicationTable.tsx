import { Link } from 'react-router-dom';

import { Pill } from '../../../ui';
import type { Application } from '../types';

const HEAD = 'px-4 py-2.5 text-left text-xs font-medium text-muted';
const CELL = 'border-t border-line-2 px-4 py-3 align-top';

/** The draft against the live version: same, ahead, broken or empty. */
function draftState(app: Application) {
  const draft = app.draft;
  if (draft?.errors)
    return <Pill tone="bad">{`${draft.errors} problem${draft.errors === 1 ? '' : 's'}`}</Pill>;
  if (!draft?.steps) return <span className="text-muted">empty draft</span>;
  if (draft.unpublished_changes) return <span className="text-warn-ink">changes not published</span>;
  return <span className="text-muted">same as live</span>;
}

/** One row per application; the name opens its page (docs/10-ui.md#applications). */
export function ApplicationTable({ applications }: { applications: Application[] }) {
  return (
    <div className="overflow-x-auto rounded-2xl border border-line bg-surface shadow-sm">
      <table className="w-full text-sm">
        <thead className="bg-card">
          <tr>
            <th className={`${HEAD} w-[30%]`}>Application</th>
            <th className={HEAD}>Live</th>
            <th className={HEAD}>Draft</th>
            <th className={HEAD}>Agents pinned</th>
            <th className={HEAD}>Waiting</th>
          </tr>
        </thead>
        <tbody>
          {applications.map((app) => {
            const review = app.agents.reduce((n, a) => n + a.to_review, 0);
            return (
              <tr key={app.name} className="hover:bg-soft">
                <td className={CELL}>
                  <Link to={'/applications/' + app.name} className="block">
                    <span className="block font-serif text-xl leading-tight">{app.name}</span>
                    <span className="line-clamp-2 text-xs text-muted">
                      {app.description || 'No objective written yet.'}
                    </span>
                  </Link>
                </td>
                <td className={CELL}>
                  {app.live_version ? (
                    <Pill tone="good">{app.live_version}</Pill>
                  ) : (
                    <span className="text-muted">none</span>
                  )}
                </td>
                <td className={`${CELL} text-xs`}>{draftState(app)}</td>
                <td className={`${CELL} font-mono text-xs text-ink-2`}>
                  {app.agents.map((a) => `${a.agent}@${a.pinned_version}`).join(' · ') || '—'}
                </td>
                <td className={`${CELL} flex flex-wrap gap-1.5`}>
                  {app.status === 'paused' && <Pill tone="warn">Paused</Pill>}
                  {review > 0 && <Pill tone="memory">{review} to review</Pill>}
                  {app.status !== 'paused' && !review && <span className="text-muted">—</span>}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

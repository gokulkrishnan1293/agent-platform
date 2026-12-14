import { Link } from 'react-router-dom';

import { Pill } from '../../../ui';
import type { AgentSummary } from '../types';

/** Agents with only a draft, as short rows under the published cards (docs/10-ui.md#agents-list). */
export function DraftRows({ agents }: { agents: AgentSummary[] }) {
  if (!agents.length) return null;
  return (
    <section aria-label="Drafts" className="flex flex-col gap-2.5">
      <h2 className="text-[15px] font-semibold">
        Drafts <span className="font-normal text-muted">· not published yet</span>
      </h2>
      <ul className="divide-y divide-line-2 overflow-hidden rounded-2xl border border-line bg-surface shadow-sm">
        {agents.map((agent) => (
          <li key={agent.name}>
            <Link
              to={'/agents/' + agent.name}
              className="flex flex-wrap items-center gap-x-4 gap-y-1 px-5 py-3 hover:bg-soft"
            >
              <span className="w-44 truncate font-mono text-[13px]">{agent.name}@draft</span>
              <span className="min-w-0 flex-1 truncate text-sm text-muted">
                {agent.description || 'No description'} · {agent.steps} step{agent.steps === 1 ? '' : 's'}
              </span>
              {agent.draft_errors > 0 ? (
                <Pill tone="bad">
                  {agent.draft_errors} problem{agent.draft_errors === 1 ? '' : 's'}
                </Pill>
              ) : agent.steps > 0 ? (
                <Pill tone="good">Ready to publish</Pill>
              ) : (
                <Pill>Empty</Pill>
              )}
              <span className="text-sm text-link">Continue →</span>
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}

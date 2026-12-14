import { Pill } from '../../../ui';
import type { AgentSummary } from '../types';

/** One agent in the grid. Quality, counts and cost arrive with runs and evals (slices 4–5). */
export function AgentCard({ agent, onOpen }: { agent: AgentSummary; onOpen: () => void }) {
  const handle = `${agent.name}@${agent.latest_version ?? 'draft'}`;
  return (
    <article className="flex flex-col gap-3 rounded-xl border border-line bg-surface p-5">
      <div className="flex items-center justify-between text-xs">
        <span className="tracking-wide text-muted uppercase">Agent</span>
        {agent.latest_version ? <Pill>Idle</Pill> : <Pill tone="warn">Draft</Pill>}
      </div>
      <div>
        <h3>
          <button type="button" onClick={onOpen} className="text-left font-serif text-3xl hover:underline">
            {agent.name}
          </button>
        </h3>
        <p className="font-mono text-xs text-muted">{handle}</p>
      </div>
      <p className="line-clamp-2 min-h-10 text-sm text-ink-2">{agent.description || 'No description yet.'}</p>
      <dl className="grid grid-cols-3 gap-2 border-t border-line-2 pt-3 text-xs">
        <Stat label="Quality" value="No eval" />
        <Stat label="Runs · 30d" value="—" />
        <Stat label="Draft steps" value={String(agent.steps)} />
      </dl>
      <div className="flex items-center justify-between text-xs text-muted">
        <span>
          {agent.versions} published version{agent.versions === 1 ? '' : 's'}
        </span>
        {agent.draft_errors > 0 && (
          <Pill tone="bad">
            {agent.draft_errors} problem{agent.draft_errors === 1 ? '' : 's'} in draft
          </Pill>
        )}
      </div>
    </article>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <dt className="text-muted">{label}</dt>
      <dd className="font-mono text-ink">{value}</dd>
    </div>
  );
}

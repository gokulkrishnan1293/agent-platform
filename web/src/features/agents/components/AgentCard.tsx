import { ArrowUpRight, Play, Workflow } from 'lucide-react';
import { Link } from 'react-router-dom';
import { AgentMark, Pill, StatusDot } from '../../../ui';
import type { AgentSummary } from '../types';

type Props = { agent: AgentSummary; onOpen: () => void; running?: number };

export function AgentCard({ agent, onOpen, running = 0 }: Props) {
  const handle = agent.name + '@' + (agent.latest_version ?? 'draft');
  const base = '/agents/' + agent.name;
  const runs = agent.activity?.runs ?? 0;
  return (
    <article
      className={`relative flex min-w-0 flex-col gap-4 rounded-2xl border bg-surface p-5 shadow-sm transition-shadow hover:shadow-md ${running ? 'border-accent ring-2 ring-accent/10' : 'border-line'}`}
    >
      <div className="flex flex-wrap items-center gap-3">
        <AgentMark name={agent.name} />
        <div className="min-w-0 flex-1">
          <h3>
            <button
              type="button"
              onClick={onOpen}
              className="block max-w-full truncate text-left font-serif text-[1.65rem] leading-tight tracking-tight after:absolute after:inset-0 after:rounded-2xl hover:text-accent"
            >
              {agent.name}
            </button>
          </h3>
          <p className="truncate font-mono text-xs text-muted">{handle}</p>
        </div>
        {running ? (
          <Pill tone="good">
            <StatusDot tone="good" live />
            {running} running
          </Pill>
        ) : agent.latest_version ? (
          <Pill>Published</Pill>
        ) : (
          <Pill tone="warn">Draft</Pill>
        )}
      </div>
      <p className="line-clamp-2 min-h-10 text-sm leading-5 text-ink-2">
        {agent.description || 'No description yet.'}
      </p>
      <div className="mt-auto flex flex-wrap items-center gap-3 text-xs text-muted">
        <Link className="relative hover:text-accent hover:underline" to={'/runs?agent=' + agent.name}>
          {runs.toLocaleString()} run{runs === 1 ? '' : 's'} · 30d
        </Link>
        <span>
          {agent.versions} version{agent.versions === 1 ? '' : 's'}
        </span>
        {!!agent.to_review && <Pill tone="memory">{agent.to_review} to review</Pill>}
        {agent.draft_errors > 0 && (
          <Pill tone="bad">
            {agent.draft_errors} problem{agent.draft_errors === 1 ? '' : 's'} in draft
          </Pill>
        )}
      </div>
      <div className="relative flex flex-wrap items-center justify-between gap-2 border-t border-line-2 pt-4 text-sm font-medium">
        <Link className="inline-flex items-center gap-2 text-ink-2 hover:text-accent" to={base}>
          <Workflow size={16} aria-hidden /> Open <ArrowUpRight aria-hidden size={14} />
        </Link>
        <Link
          className="inline-flex items-center gap-2 rounded-lg bg-accent-soft px-3 py-2 text-accent-ink hover:bg-accent hover:text-white"
          to={base + '?tab=playground' + (agent.latest_version ? '&version=' + agent.latest_version : '')}
        >
          <Play aria-hidden size={14} /> Playground
        </Link>
      </div>
    </article>
  );
}

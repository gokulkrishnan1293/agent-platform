import type { AgentDefinition } from '../../../lib/contracts';
import { useLatestScore } from '../../evals';
import { useAgent } from '../hooks/useAgents';
import { stepTools } from '../definitionFacts';
import type { PinnedBy } from '../types';

/** Recent run metrics and the tools the agent may call. */
type Props = { definition: AgentDefinition; applications?: PinnedBy[] };

export function OverviewTab({ definition, applications = [] }: Props) {
  const stats = useAgent(definition.name).data?.activity;
  const score = useLatestScore(definition.name);
  const tiles = [
    ['Eval score', score != null ? score.toFixed(2) : 'No eval yet'],
    ['Items · 30d', String(stats?.items ?? 0)],
    ['Runs · 30d', String(stats?.runs ?? 0)],
    ['Tokens · 30d', String(stats?.tokens ?? 0)],
    ['Cost · 30d', stats?.cost != null ? '$' + stats.cost.toFixed(4) : '—'],
    ['p50 duration', stats?.p50_ms != null ? Math.round(stats.p50_ms) + ' ms' : '—'],
  ];
  const tools = stepTools(definition);
  return (
    <div className="flex flex-col gap-6">
      <dl className="grid grid-cols-3 gap-3">
        {tiles.map(([label, value]) => (
          <div key={label} className="rounded-lg border border-line-2 bg-card p-3">
            <dt className="text-xs text-muted">{label}</dt>
            <dd className="font-serif text-xl">{value}</dd>
          </div>
        ))}
      </dl>
      <section>
        <h3 className="mb-2 text-xs font-medium tracking-wide text-muted uppercase">Tools it may call</h3>
        {tools.length === 0 && <p className="text-sm text-muted">None.</p>}
        <ul className="flex flex-wrap gap-2">
          {tools.map((tool) => (
            <li
              key={tool}
              className="rounded-full bg-link-soft px-2.5 py-0.5 font-mono text-xs text-link-ink"
            >
              {tool}
            </li>
          ))}
        </ul>
      </section>
      <section>
        <h3 className="mb-2 text-xs font-medium tracking-wide text-muted uppercase">Applications</h3>
        {applications.length === 0 && <p className="text-sm text-muted">Not linked to an application.</p>}
        <ul className="flex flex-wrap gap-2">
          {applications.map((a) => (
            <li key={a.name} className="rounded-full border border-line px-2.5 py-0.5 text-xs">
              {a.name} <span className="font-mono text-muted">@{a.version}</span>
            </li>
          ))}
        </ul>
      </section>
      <section>
        <h3 className="mb-2 text-xs font-medium tracking-wide text-muted uppercase">Model</h3>
        <p className="font-mono text-sm">{definition.model.name ?? 'Not chosen yet'}</p>
      </section>
    </div>
  );
}

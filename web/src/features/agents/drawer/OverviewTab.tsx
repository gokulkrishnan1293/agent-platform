import type { AgentDefinition } from '../../../lib/contracts';
import { stepTools } from '../definitionFacts';

/** Tiles and the tools the agent may call. Scores, counts and cost arrive with runs and evals. */
export function OverviewTab({ definition }: { definition: AgentDefinition }) {
  const tiles = [
    ['Eval score', 'No eval yet'],
    ['Items · 30d', '—'],
    ['Runs · 30d', '—'],
    ['Tokens · 30d', '—'],
    ['Cost · 30d', '—'],
    ['p50 duration', '—'],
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
        <h3 className="mb-2 text-xs font-medium tracking-wide text-muted uppercase">Model</h3>
        <p className="font-mono text-sm">{definition.model.name ?? 'Not chosen yet'}</p>
      </section>
    </div>
  );
}

import { Pill } from '../../ui';
import type { Data } from './api';

/** The items `load_memory` or `recall_memory` gave a run, with their rank and whether the output cited them. */
export function MemoryLoaded({ data, cited }: { data: Data; cited: Set<string> }) {
  const items = data.items ?? [];
  const searched = data.source === 'recall_memory';
  return (
    <section className="space-y-2 text-xs">
      <h4 className="font-semibold">
        {searched ? 'Memory searched' : 'Memory loaded'} · {data.scope} · {items.length} item
        {items.length === 1 ? '' : 's'}
      </h4>
      {searched && <p className="font-mono break-words">“{data.query}”</p>}
      {!items.length && <p className="text-muted">Nothing in this scope matched the run.</p>}
      <ol className="space-y-1">
        {items.map((item) => (
          <li key={item.memory_id} className="flex flex-wrap items-center gap-2">
            <span className="font-mono">#{item.rank ?? '–'}</span>
            <Pill tone="memory">{item.kind ?? 'memory'}</Pill>
            <span className="font-mono">{item.memory_id.slice(-8)}</span>
            {item.score != null && <span className="text-muted">score {item.score.toFixed(2)}</span>}
            {cited.has(item.memory_id) ? <Pill tone="good">cited</Pill> : <Pill>not cited</Pill>}
          </li>
        ))}
      </ol>
    </section>
  );
}

import { INPUT_CLASS } from '../../../ui';
import type { CatalogItem } from '../api';
import { shownStatus, type ToolFilter } from './toolFilter';

const STATUSES = ['', 'active', 'degraded', 'deprecated', 'missing'];

type Props = {
  tools: CatalogItem[];
  filter: ToolFilter;
  change: (key: keyof ToolFilter, value: string) => void;
};

/** Status chips with counts, a tag picker and a search over name, description and tags. */
export function ToolFilters({ tools, filter, change }: Props) {
  const tags = [...new Set(tools.flatMap((t) => t.tags))].sort();
  return (
    <div className="flex flex-wrap items-center gap-3">
      <div role="group" aria-label="Status" className="flex flex-wrap gap-2">
        {STATUSES.map((status) => {
          const count = tools.filter((t) => !status || shownStatus(t) === status).length;
          if (status && !count) return null;
          const on = filter.status === status;
          return (
            <button
              key={status || 'all'}
              type="button"
              aria-pressed={on}
              onClick={() => change('status', status)}
              className={
                'rounded-full border px-3 py-1 text-sm capitalize ' +
                (on ? 'border-ink bg-ink text-white' : 'border-line bg-surface text-ink-2 hover:bg-soft')
              }
            >
              {status || 'All'} <span className={on ? 'text-white/70' : 'text-muted'}>{count}</span>
            </button>
          );
        })}
      </div>
      <div className="ml-auto grid grid-cols-[11rem_18rem] gap-2 max-sm:w-full max-sm:grid-cols-1">
        <select
          aria-label="Tag"
          className={INPUT_CLASS}
          value={filter.tag}
          onChange={(e) => change('tag', e.target.value)}
        >
          <option value="">Any tag</option>
          {tags.map((tag) => (
            <option key={tag}>{tag}</option>
          ))}
        </select>
        <input
          aria-label="Search tools"
          className={INPUT_CLASS}
          placeholder="Search name, description or tag"
          value={filter.q}
          onChange={(e) => change('q', e.target.value)}
        />
      </div>
    </div>
  );
}

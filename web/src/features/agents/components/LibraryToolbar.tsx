import { Plus, Search } from 'lucide-react';

import { Button } from '../../../ui';

export type LibraryView = 'cards' | 'table';

type Props = {
  filter: string;
  onFilter: (text: string) => void;
  view: LibraryView;
  onView: (view: LibraryView) => void;
  onNew: () => void;
};

/** The Agents page's actions: search, the Cards · Table switch and New agent. */
export function LibraryToolbar({ filter, onFilter, view, onView, onNew }: Props) {
  return (
    <>
      <label className="flex w-64 items-center gap-2 rounded-[10px] border border-line bg-surface px-3 shadow-sm focus-within:ring-2 focus-within:ring-accent">
        <Search size={16} className="shrink-0 text-muted" aria-hidden />
        <input
          aria-label="Search agents"
          className="min-w-0 flex-1 py-2 text-sm outline-none! placeholder:text-muted"
          value={filter}
          onChange={(e) => onFilter(e.target.value)}
          placeholder="Search agents"
        />
      </label>
      <div
        role="group"
        aria-label="View"
        className="flex gap-0.5 rounded-[10px] border border-line bg-surface p-0.5"
      >
        {(['cards', 'table'] as const).map((option) => (
          <button
            key={option}
            type="button"
            aria-pressed={view === option}
            onClick={() => onView(option)}
            className="rounded-lg px-3 py-1.5 text-[13px] capitalize text-ink-2 aria-pressed:bg-ink aria-pressed:text-white"
          >
            {option}
          </button>
        ))}
      </div>
      <Button variant="primary" onClick={onNew}>
        <Plus aria-hidden size={16} />
        New agent
      </Button>
    </>
  );
}

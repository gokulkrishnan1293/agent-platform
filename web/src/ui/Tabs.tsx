export type Tab<T extends string> = { id: T; label: string };

type Props<T extends string> = {
  tabs: Tab<T>[];
  value: T;
  onChange: (id: T) => void;
  label: string;
};

/** A row of tabs (ARIA tablist); arrow keys move between them. */
export function Tabs<T extends string>({ tabs, value, onChange, label }: Props<T>) {
  const move = (step: number, bar: HTMLDivElement) => {
    const index = tabs.findIndex((tab) => tab.id === value);
    const next = tabs[(index + step + tabs.length) % tabs.length];
    if (next) {
      onChange(next.id);
      bar.querySelectorAll('button')[tabs.indexOf(next)]?.focus();
    }
  };
  return (
    <div
      role="tablist"
      aria-label={label}
      className="flex max-w-full gap-1 overflow-x-auto rounded-xl border border-line bg-surface p-1 whitespace-nowrap shadow-sm"
      onKeyDown={(e) =>
        e.key === 'ArrowRight'
          ? move(1, e.currentTarget)
          : e.key === 'ArrowLeft'
            ? move(-1, e.currentTarget)
            : undefined
      }
    >
      {tabs.map((tab) => {
        const active = tab.id === value;
        return (
          <button
            key={tab.id}
            type="button"
            role="tab"
            aria-selected={active}
            tabIndex={active ? 0 : -1}
            onClick={() => onChange(tab.id)}
            className={`rounded-lg px-3.5 py-2 text-sm font-medium transition-colors ${active ? 'bg-accent-soft text-accent-ink' : 'text-muted hover:bg-soft hover:text-ink'}`}
          >
            {tab.label}
          </button>
        );
      })}
    </div>
  );
}

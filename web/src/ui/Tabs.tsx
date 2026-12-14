export type Tab<T extends string> = { id: T; label: string };

type Props<T extends string> = {
  tabs: Tab<T>[];
  value: T;
  onChange: (id: T) => void;
  label: string;
  /** `line`: an underlined row for object pages; `boxed` (default): a pill row inside a page. */
  variant?: 'boxed' | 'line';
};

const STYLES = {
  boxed: {
    bar: 'gap-1 rounded-xl border border-line bg-surface p-1 shadow-sm',
    tab: 'rounded-lg px-3.5 py-2',
    on: 'bg-accent-soft text-accent-ink',
    off: 'text-muted hover:bg-soft hover:text-ink',
  },
  line: {
    bar: 'gap-1',
    tab: 'border-b-2 px-3 py-2.5',
    on: 'border-accent text-ink font-semibold',
    off: 'border-transparent text-muted hover:text-ink',
  },
} as const;

/** A row of tabs (ARIA tablist); arrow keys move between them. */
export function Tabs<T extends string>({ tabs, value, onChange, label, variant = 'boxed' }: Props<T>) {
  const style = STYLES[variant];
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
      className={`flex max-w-full overflow-x-auto whitespace-nowrap ${style.bar}`}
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
            className={`text-sm font-medium transition-colors ${style.tab} ${active ? style.on : style.off}`}
          >
            {tab.label}
          </button>
        );
      })}
    </div>
  );
}

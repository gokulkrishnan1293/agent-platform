import { ChevronsLeft, ChevronsRight } from 'lucide-react';
import { type ReactNode, useState } from 'react';

type Props = {
  palette: ReactNode;
  /** The canvas's top row: what it shows on the left, its switches on the right. */
  title: ReactNode;
  controls: ReactNode;
  canvas: ReactNode;
  /** The problems bar (and, for applications, the changes against live). */
  bar?: ReactNode;
  inspector: ReactNode;
};

/** Build at full height (docs/10-ui.md#builder-agent-page): palette (collapsible) · canvas with its bar ·
 *  inspector, each scrolling inside itself. Agents and applications share it. */
export function BuildFrame({ palette, title, controls, canvas, bar, inspector }: Props) {
  const [folded, setFolded] = useState(false);
  return (
    <div
      className={`grid min-h-0 flex-1 grid-cols-1 ${folded ? 'lg:grid-cols-[2.75rem_minmax(0,1fr)_22rem]' : 'lg:grid-cols-[13rem_minmax(0,1fr)_22rem]'}`}
    >
      <div className="relative min-h-0 overflow-y-auto border-line bg-surface lg:border-r">
        <button
          type="button"
          onClick={() => setFolded((f) => !f)}
          aria-label={folded ? 'Show palette' : 'Hide palette'}
          aria-expanded={!folded}
          className="absolute top-3 right-2 z-10 hidden rounded-md p-1 text-muted hover:bg-soft lg:block"
        >
          {folded ? <ChevronsRight aria-hidden size={16} /> : <ChevronsLeft aria-hidden size={16} />}
        </button>
        <div className={folded ? 'lg:hidden' : ''}>{palette}</div>
      </div>
      <section aria-label="Canvas" className="flex min-h-[32rem] min-w-0 flex-col bg-canvas lg:min-h-0">
        <div className="flex flex-wrap items-center gap-2 px-4 py-2.5">
          <span className="text-[13px] font-medium text-ink-2">{title}</span>
          <span className="ml-auto flex flex-wrap items-center gap-2">{controls}</span>
        </div>
        <div className="min-h-0 flex-1">{canvas}</div>
        {bar}
      </section>
      <div className="min-h-0 overflow-y-auto border-line bg-surface lg:border-l">{inspector}</div>
    </div>
  );
}

import type { ReactNode } from 'react';

type Props = { eyebrow: ReactNode; title: string; actions?: ReactNode; children: ReactNode };

/** A list page (docs/10-ui.md#shell): eyebrow, serif title and the page's actions, then its content. */
export function ListPage({ eyebrow, title, actions, children }: Props) {
  return (
    <div className="mx-auto flex max-w-7xl flex-col gap-5 px-4 py-6 md:px-10 md:py-8">
      <header className="flex flex-wrap items-end gap-4">
        <div className="min-w-0 flex-1">
          <p className="text-xs font-semibold tracking-[0.08em] text-accent-ink uppercase">{eyebrow}</p>
          <h1 className="mt-1 font-serif text-[2.5rem] leading-none tracking-tight">{title}</h1>
        </div>
        {actions && <div className="flex flex-wrap items-center gap-3">{actions}</div>}
      </header>
      {children}
    </div>
  );
}

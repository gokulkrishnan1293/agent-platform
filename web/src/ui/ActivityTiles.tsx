import { Children, type ReactNode } from 'react';

/** The row of activity tiles under a list page's title; nothing when no tile has anything to show. */
export function ActivityTiles({ children }: { children: ReactNode }) {
  if (!Children.toArray(children).length) return null;
  return (
    <section aria-label="Activity" className="grid grid-cols-[repeat(auto-fit,minmax(15rem,1fr))] gap-3">
      {children}
    </section>
  );
}

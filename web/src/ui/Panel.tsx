import type { ReactNode } from 'react';

export function Panel({ children }: { children: ReactNode }) {
  return <section className="rounded-xl border border-line bg-surface p-6">{children}</section>;
}

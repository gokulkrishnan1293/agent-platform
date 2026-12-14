import type { ReactNode } from 'react';

export function Panel({ children }: { children: ReactNode }) {
  return (
    <section className="rounded-2xl shadow-sm overflow-x-auto border border-line bg-surface p-4 sm:p-6">
      {children}
    </section>
  );
}

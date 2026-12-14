import type { ReactNode } from 'react';

type Props = { title: string; hint?: string; open?: boolean; children: ReactNode };

/** A section of an inspector that opens on demand (e.g. Limits), so the usual settings stay short. */
export function Disclosure({ title, hint, open = false, children }: Props) {
  return (
    <details open={open} className="group rounded-lg border border-line-2">
      <summary className="flex list-none items-baseline gap-2 px-3 py-2.5 text-sm font-medium [&::-webkit-details-marker]:hidden">
        <span aria-hidden className="text-muted transition-transform group-open:rotate-90">
          ›
        </span>
        {title}
        {hint && <span className="truncate text-xs font-normal text-muted">{hint}</span>}
      </summary>
      <div className="flex flex-col gap-3 border-t border-line-2 p-3">{children}</div>
    </details>
  );
}

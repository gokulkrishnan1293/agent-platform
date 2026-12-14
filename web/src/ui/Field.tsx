import type { ReactNode } from 'react';

export const INPUT_CLASS =
  'w-full min-w-0 rounded-lg border border-line bg-card px-3 py-2 focus:bg-surface text-sm disabled:bg-soft disabled:text-muted';

type Props = { label: string; htmlFor: string; hint?: ReactNode; error?: string; children: ReactNode };

/** A label, its control, an optional hint and an error message. */
export function Field({ label, htmlFor, hint, error, children }: Props) {
  return (
    <div className="flex flex-col gap-1">
      <label htmlFor={htmlFor} className="text-xs font-medium tracking-wide text-muted uppercase">
        {label}
      </label>
      {children}
      {hint && <p className="text-xs text-muted">{hint}</p>}
      {error && <p className="text-xs text-danger">{error}</p>}
    </div>
  );
}

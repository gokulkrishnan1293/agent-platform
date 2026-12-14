import { MoreHorizontal } from 'lucide-react';
import { type ReactNode, useEffect, useRef } from 'react';

/** The `⋯` menu of an object page's header. Its items stay mounted while it is closed, so the dialogs they
 *  open (rendered at the end of <body>) outlive it; choosing an item or clicking outside closes it. */
export function MoreMenu({ label, children }: { label: string; children: ReactNode }) {
  const ref = useRef<HTMLDetailsElement>(null);
  useEffect(() => {
    const close = (event: MouseEvent) => {
      if (ref.current && !ref.current.contains(event.target as Node)) ref.current.open = false;
    };
    document.addEventListener('click', close);
    return () => document.removeEventListener('click', close);
  }, []);
  return (
    <details ref={ref} className="relative">
      <summary
        aria-label={label}
        className="grid size-9 list-none place-items-center rounded-[10px] border border-line bg-surface text-ink-2 shadow-sm hover:bg-soft [&::-webkit-details-marker]:hidden"
      >
        <MoreHorizontal aria-hidden size={18} />
      </summary>
      <div
        className="absolute right-0 z-20 mt-2 flex min-w-44 flex-col gap-1 rounded-xl border border-line bg-surface p-1.5 shadow-md [&_button]:w-full [&_button]:justify-start [&_button]:border-0 [&_button]:shadow-none"
        onClick={() => ref.current && (ref.current.open = false)}
      >
        {children}
      </div>
    </details>
  );
}

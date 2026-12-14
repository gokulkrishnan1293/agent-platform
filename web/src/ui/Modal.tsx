import { type ReactNode, useEffect, useRef } from 'react';
import { createPortal } from 'react-dom';

type Props = { title: string; onClose: () => void; children: ReactNode; footer?: ReactNode };

/** A centred dialog, rendered at the end of <body> so a closed menu that opened it can't hide it.
 *  Escape and the backdrop close it; focus moves into it. */
export function Modal({ title, onClose, children, footer }: Props) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    ref.current?.focus();
    const onKey = (event: KeyboardEvent) => event.key === 'Escape' && onClose();
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [onClose]);
  return createPortal(
    <div className="fixed inset-0 z-30 flex items-center justify-center p-6">
      <div aria-hidden className="absolute inset-0 bg-ink/25" onClick={onClose} />
      <div
        ref={ref}
        tabIndex={-1}
        role="dialog"
        aria-modal="true"
        aria-label={title}
        className="relative flex max-h-full w-full max-w-xl flex-col rounded-xl border border-line bg-surface shadow-xl outline-none"
      >
        <h2 className="border-b border-line px-6 py-4 font-serif text-2xl">{title}</h2>
        <div className="flex-1 overflow-y-auto px-6 py-5">{children}</div>
        {footer && <div className="flex justify-end gap-2 border-t border-line px-6 py-3">{footer}</div>}
      </div>
    </div>,
    document.body,
  );
}

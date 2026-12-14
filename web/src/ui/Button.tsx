import type { ButtonHTMLAttributes } from 'react';

const VARIANTS = {
  primary: 'bg-accent text-white hover:bg-accent-ink disabled:opacity-50',
  danger: 'bg-danger text-white hover:opacity-90 disabled:opacity-50',
  quiet:
    'border border-line bg-surface text-ink-2 hover:bg-soft aria-pressed:bg-ink aria-pressed:text-white disabled:opacity-50',
} as const;

type Props = ButtonHTMLAttributes<HTMLButtonElement> & { variant?: keyof typeof VARIANTS };

export function Button({ variant = 'quiet', className = '', type = 'button', ...props }: Props) {
  return (
    <button
      type={type}
      className={`inline-flex items-center justify-center gap-2 rounded-[10px] px-3.5 py-2 transition-colors shadow-sm disabled:cursor-not-allowed text-sm font-medium ${VARIANTS[variant]} ${className}`}
      {...props}
    />
  );
}

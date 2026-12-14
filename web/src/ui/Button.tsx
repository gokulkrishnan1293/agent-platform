import type { ButtonHTMLAttributes } from 'react';

const VARIANTS = {
  primary: 'bg-accent text-white hover:bg-accent-ink disabled:opacity-50',
  quiet: 'border border-line bg-surface text-ink-2 hover:bg-soft disabled:opacity-50',
} as const;

type Props = ButtonHTMLAttributes<HTMLButtonElement> & { variant?: keyof typeof VARIANTS };

export function Button({ variant = 'quiet', className = '', type = 'button', ...props }: Props) {
  return (
    <button
      type={type}
      className={`rounded-md px-3 py-1.5 text-sm font-medium ${VARIANTS[variant]} ${className}`}
      {...props}
    />
  );
}

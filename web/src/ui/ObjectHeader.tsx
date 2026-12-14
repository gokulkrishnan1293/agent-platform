import type { ReactNode } from 'react';
import { Link } from 'react-router-dom';

type Props = {
  crumbs: { to: string; label: string }[];
  current: ReactNode;
  title: ReactNode;
  /** Version, status and draft state, beside the title. */
  meta?: ReactNode;
  actions?: ReactNode;
  children?: ReactNode;
};

/** The header of an object page: breadcrumb, serif name with what it is now, and its actions. */
export function ObjectHeader({ crumbs, current, title, meta, actions, children }: Props) {
  return (
    <header className="flex flex-col gap-2">
      <nav aria-label="Breadcrumb" className="flex flex-wrap gap-1.5 text-[13px] text-muted">
        {crumbs.map((crumb) => (
          <span key={crumb.to} className="flex gap-1.5">
            <Link to={crumb.to} className="text-link hover:underline">
              {crumb.label}
            </Link>
            /
          </span>
        ))}
        <span className="break-all">{current}</span>
      </nav>
      <div className="flex flex-wrap items-center gap-3">
        <h1 className="flex min-w-0 items-center gap-3 font-serif text-[2.1rem] leading-none tracking-tight break-all">
          {title}
        </h1>
        {meta}
        {actions && <div className="ml-auto flex flex-wrap items-center gap-2">{actions}</div>}
      </div>
      {children}
    </header>
  );
}

import { Link, useLocation } from 'react-router-dom';

const STUDIOS = [
  { label: 'Agent Studio', to: '/agents', paths: ['/agents', '/tools'] },
  { label: 'Application Studio', to: '/applications', paths: ['/applications', '/runs'] },
];

/** The two-way switch between Agent Studio and Application Studio (docs/10-ui.md#shell). */
export function StudioSwitch() {
  const { pathname } = useLocation();
  return (
    <nav aria-label="Studio" className="inline-flex gap-1 rounded-xl bg-soft p-1">
      {STUDIOS.map((studio) => {
        const active = studio.paths.some((path) => pathname.startsWith(path));
        return (
          <Link
            key={studio.to}
            to={studio.to}
            aria-current={active ? 'page' : undefined}
            className={`rounded-lg px-3 py-1.5 text-sm transition-colors ${active ? 'bg-surface font-medium shadow-sm' : 'text-muted hover:text-ink'}`}
          >
            {studio.label}
          </Link>
        );
      })}
    </nav>
  );
}

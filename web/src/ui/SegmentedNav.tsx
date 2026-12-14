import { NavLink } from 'react-router-dom';

export type Segment = { to: string; label: string; count?: number };

/** A segmented switch whose segments are routes (e.g. Agents · Tools). */
export function SegmentedNav({ segments, label }: { segments: Segment[]; label: string }) {
  return (
    <nav
      aria-label={label}
      className="inline-flex gap-1 rounded-xl border border-line bg-surface p-1 shadow-sm"
    >
      {segments.map((segment) => (
        <NavLink
          key={segment.to}
          to={segment.to}
          className={({ isActive }) =>
            `rounded-lg px-3 py-1.5 text-sm font-medium transition-colors ${isActive ? 'bg-ink text-white' : 'text-ink-2 hover:bg-soft'}`
          }
        >
          {segment.label}
          {segment.count !== undefined && <span className="ml-1.5 font-mono text-xs">{segment.count}</span>}
        </NavLink>
      ))}
    </nav>
  );
}

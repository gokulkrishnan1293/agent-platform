import { NavLink } from 'react-router-dom';

import type { Area } from './menuAreas';

/** One area in the left menu; icon only (label as tooltip and accessible name) when compact. */
export function MenuLink({ area, count, compact }: { area: Area; count?: number; compact: boolean }) {
  const Icon = area.icon;
  return (
    <NavLink
      to={area.to}
      title={compact ? area.label : undefined}
      aria-label={compact ? area.label : undefined}
      className={({ isActive }) =>
        `flex items-center gap-2.5 rounded-lg text-sm transition-colors ${compact ? 'size-11 justify-center' : 'h-9 px-2.5'} ${isActive ? 'bg-accent-soft font-medium text-accent-ink' : 'text-ink-2 hover:bg-soft hover:text-ink'}`
      }
    >
      <Icon aria-hidden size={compact ? 19 : 16} />
      {!compact && (
        <>
          <span className="flex-1">{area.label}</span>
          {count !== undefined && <span className="text-xs text-muted">{count}</span>}
        </>
      )}
    </NavLink>
  );
}

import { PanelLeftClose, PanelLeftOpen, Search } from 'lucide-react';

import { HealthBadge } from '../../features/system';
import { Brand } from './Brand';
import { MENU } from './menuAreas';
import { MenuLink } from './MenuLink';
import { useMenuCounts } from './useMenuCounts';
import { UserMenu } from './UserMenu';

type Props = { compact: boolean; onToggle: () => void; onJump: () => void };

/** The left menu (docs/10-ui.md#shell): Jump to, the areas by group, the user and the database status.
 *  Compact (icons only) on object pages unless the user expands it; above the page at phone width. */
export function SideMenu({ compact, onToggle, onJump }: Props) {
  const counts = useMenuCounts();
  return (
    <nav
      aria-label="Main"
      className={`flex shrink-0 flex-col gap-1 border-line bg-surface p-3 max-md:border-b md:sticky md:top-0 md:h-dvh md:border-r ${compact ? 'md:w-16 md:items-center md:px-2.5' : 'md:w-60'}`}
    >
      <div className={`flex items-center gap-2 pt-1 pb-3 ${compact ? 'md:flex-col' : 'justify-between'}`}>
        <Brand compact={compact} />
        <button
          type="button"
          onClick={onToggle}
          aria-label={compact ? 'Expand menu' : 'Collapse menu'}
          title={compact ? 'Expand menu' : 'Collapse menu'}
          className="hidden rounded-md p-1.5 text-muted hover:bg-soft hover:text-ink md:block"
        >
          {compact ? <PanelLeftOpen aria-hidden size={17} /> : <PanelLeftClose aria-hidden size={17} />}
        </button>
      </div>
      <button
        type="button"
        onClick={onJump}
        aria-label="Jump to (⌘K)"
        title={compact ? 'Jump to (⌘K)' : undefined}
        className={`mb-3 flex items-center gap-2 rounded-lg border border-line bg-soft text-sm text-muted hover:text-ink ${compact ? 'size-11 justify-center' : 'h-9 px-2.5'}`}
      >
        <Search aria-hidden size={15} />
        {!compact && (
          <>
            <span className="flex-1 text-left">Jump to…</span>
            <kbd className="rounded border border-line bg-surface px-1.5 font-mono text-[11px]">⌘K</kbd>
          </>
        )}
      </button>
      <div className="flex flex-wrap gap-1 md:flex-col md:flex-nowrap">
        {MENU.map(({ group, areas }) => (
          <div key={group} className="flex gap-1 md:flex-col">
            {!compact && (
              <p className="hidden px-2.5 pt-3 pb-1 text-[11px] font-semibold tracking-[0.08em] text-muted uppercase md:block">
                {group}
              </p>
            )}
            {areas.map((area) => (
              <MenuLink key={area.id} area={area} count={counts[area.id]} compact={compact} />
            ))}
          </div>
        ))}
      </div>
      {!compact && (
        <div className="mt-auto hidden flex-col gap-2 border-t border-line-2 px-1 pt-3 md:flex">
          <UserMenu />
          <HealthBadge />
        </div>
      )}
    </nav>
  );
}

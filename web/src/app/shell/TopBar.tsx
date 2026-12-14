import { HealthBadge } from '../../features/system';
import { StudioSwitch } from './StudioSwitch';
import { UserMenu } from './UserMenu';

export function TopBar() {
  return (
    <header className="sticky top-0 z-10 border-b border-line bg-surface/90 backdrop-blur">
      <div className="mx-auto flex h-14 max-w-6xl items-center gap-6 px-7">
        <span className="font-serif text-2xl">Agent Platform</span>
        <StudioSwitch />
        <div className="ml-auto flex items-center gap-4">
          <HealthBadge />
          <UserMenu />
        </div>
      </div>
    </header>
  );
}

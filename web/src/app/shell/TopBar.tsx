import { Link } from 'react-router-dom';
import { HealthBadge } from '../../features/system';
import { StudioSwitch } from './StudioSwitch';
import { UserMenu } from './UserMenu';

export function TopBar() {
  return (
    <header className="sticky top-0 z-20 border-b border-line bg-surface/95 backdrop-blur">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center gap-3 px-4 py-3 md:gap-5 lg:gap-8 md:px-8">
        <Link to="/agents" className="flex items-center gap-2.5 font-semibold tracking-tight">
          <svg aria-hidden="true" viewBox="0 0 32 32" className="size-8 rounded-[10px] bg-ink">
            <path
              d="M8 22 16 8l8 14H8Z"
              fill="none"
              stroke="white"
              strokeWidth="1.7"
              strokeLinejoin="round"
            />
            <circle cx="16" cy="8" r="3.5" className="fill-accent-soft" />
            <circle cx="8" cy="22" r="3.5" className="fill-white" />
            <circle cx="24" cy="22" r="3.5" className="fill-accent" />
          </svg>
          Agent Platform
        </Link>
        <div className="order-last w-full md:order-none md:w-auto">
          <StudioSwitch />
        </div>
        <div className="ml-auto flex items-center gap-4">
          <HealthBadge />
          <div className="hidden border-l border-line pl-4 lg:block">
            <UserMenu />
          </div>
        </div>
      </div>
    </header>
  );
}

import { Link } from 'react-router-dom';

/** The product mark, and its name unless the menu is compact. */
export function Brand({ compact }: { compact: boolean }) {
  return (
    <Link
      to="/agents"
      aria-label={compact ? 'Agent Platform' : undefined}
      className="flex items-center gap-2.5 px-2 font-semibold tracking-tight"
    >
      <svg aria-hidden="true" viewBox="0 0 32 32" className="size-8 shrink-0 rounded-[10px] bg-ink">
        <path d="M8 22 16 8l8 14H8Z" fill="none" stroke="white" strokeWidth="1.7" strokeLinejoin="round" />
        <circle cx="16" cy="8" r="3.5" className="fill-accent-soft" />
        <circle cx="8" cy="22" r="3.5" className="fill-white" />
        <circle cx="24" cy="22" r="3.5" className="fill-accent" />
      </svg>
      {!compact && 'Agent Platform'}
    </Link>
  );
}

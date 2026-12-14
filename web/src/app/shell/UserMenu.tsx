/** No sign-in in phase 1: the API acts as the seeded user `local` (open question #7). */
export function UserMenu() {
  return (
    <span className="flex items-center gap-2 text-sm text-ink-2">
      <span className="grid size-7 place-items-center rounded-full bg-chip font-mono text-xs">L</span>
      local
    </span>
  );
}

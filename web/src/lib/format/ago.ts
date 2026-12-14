/** A past time relative to now, e.g. "just now", "4m ago", "2h ago", "3d ago"; the exact time is formatTime's. */
export function formatAgo(iso: string, now: number = Date.now()): string {
  const seconds = Math.max(0, Math.round((now - new Date(iso).getTime()) / 1000));
  if (seconds < 45) return 'just now';
  const minutes = Math.round(seconds / 60);
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.round(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  return `${Math.round(hours / 24)}d ago`;
}

/** The calendar day a time falls on, as a heading: "Today", "Yesterday" or "Dec 12". */
export function formatDay(iso: string, now: number = Date.now()): string {
  const day = (t: number) => new Date(t).toDateString();
  const at = new Date(iso).getTime();
  if (day(at) === day(now)) return 'Today';
  if (day(at) === day(now - 86_400_000)) return 'Yesterday';
  return new Date(iso).toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
}

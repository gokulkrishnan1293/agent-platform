import type { Application } from './types';

/** Why the live version can't be run now, or null when it can. */
export function runBlocked(application: Application): string | null {
  if (!application.live_version) return 'Nothing is live yet: publish a version first.';
  if (application.status === 'paused') return 'The application is paused: resume it in Settings.';
  return null;
}

/** `ui-<date>-<time>`, so runs started in the UI are told apart from a consuming system's cases. */
export function uiCaseKey(now = new Date()): string {
  const stamp = now.toISOString().slice(0, 19).replace(/[-:]/g, '');
  return 'ui-' + stamp.replace('T', '-');
}

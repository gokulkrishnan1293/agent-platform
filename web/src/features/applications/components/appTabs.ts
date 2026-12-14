import type { Tab } from '../../../ui';

/** The application page's tabs, in order. */
export type AppTab =
  'build' | 'contract' | 'versions' | 'memory' | 'feedback' | 'evals' | 'runs' | 'settings';
export const APP_TABS: Tab<AppTab>[] = [
  { id: 'build', label: 'Build' },
  { id: 'contract', label: 'Contract' },
  { id: 'versions', label: 'Versions' },
  { id: 'memory', label: 'Memory' },
  { id: 'feedback', label: 'Feedback' },
  { id: 'evals', label: 'Evals' },
  { id: 'runs', label: 'Runs' },
  { id: 'settings', label: 'Settings' },
];

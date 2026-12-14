import type { Tab } from '../../../ui';

export type TabId = 'build' | 'skill' | 'contract' | 'playground' | 'memory' | 'evals' | 'versions';
export const TABS: Tab<TabId>[] = [
  { id: 'build', label: 'Build' },
  { id: 'skill', label: 'Skill' },
  { id: 'contract', label: 'Contract' },
  { id: 'playground', label: 'Playground' },
  { id: 'memory', label: 'Memory' },
  { id: 'evals', label: 'Evals' },
  { id: 'versions', label: 'Versions' },
];
export const LATER: Partial<Record<TabId, number>> = { memory: 6 };

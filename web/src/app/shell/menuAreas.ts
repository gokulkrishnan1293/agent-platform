import { Activity, Layers, LayoutGrid, type LucideIcon, Wrench } from 'lucide-react';

export type AreaId = 'agents' | 'tools' | 'applications' | 'runs';
export type Area = { id: AreaId; label: string; to: string; icon: LucideIcon };

/** The left menu's groups (docs/10-ui.md#shell). */
export const MENU: { group: string; areas: Area[] }[] = [
  {
    group: 'Build',
    areas: [
      { id: 'agents', label: 'Agents', to: '/agents', icon: LayoutGrid },
      { id: 'tools', label: 'Tools', to: '/tools', icon: Wrench },
    ],
  },
  {
    group: 'Ship',
    areas: [{ id: 'applications', label: 'Applications', to: '/applications', icon: Layers }],
  },
  { group: 'Observe', areas: [{ id: 'runs', label: 'Runs', to: '/runs', icon: Activity }] },
];

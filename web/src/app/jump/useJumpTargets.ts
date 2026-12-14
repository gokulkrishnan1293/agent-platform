import { useAgents } from '../../features/agents';
import { useApplications } from '../../features/applications';
import { useTools } from '../../features/tools';

export type JumpTarget = { key: string; kind: string; label: string; to: string };

const ACTIONS: JumpTarget[] = [
  { key: 'new-agent', kind: 'Action', label: 'New agent', to: '/agents?new=1' },
  { key: 'new-application', kind: 'Action', label: 'New application', to: '/applications?new=1' },
];

/** What Jump to can open, filtered by the query: actions, agents (and their playgrounds), applications,
 *  tools, and a pasted run id. Lists come from the query cache the pages already fill. */
export function useJumpTargets(query: string): JumpTarget[] {
  const agents = useAgents().data ?? [];
  const applications = useApplications().data ?? [];
  const tools = useTools().data ?? [];
  const q = query.trim().toLowerCase();
  const all: JumpTarget[] = [
    ...ACTIONS,
    ...agents.map((a) => ({ key: 'a:' + a.name, kind: 'Agent', label: a.name, to: '/agents/' + a.name })),
    ...agents.map((a) => ({
      key: 'p:' + a.name,
      kind: 'Playground',
      label: a.name,
      to: `/agents/${a.name}?tab=playground${a.latest_version ? '&version=' + a.latest_version : ''}`,
    })),
    ...applications.map((a) => ({
      key: 'app:' + a.name,
      kind: 'Application',
      label: a.name,
      to: '/applications/' + a.name,
    })),
    ...tools.map((t) => ({ key: 't:' + t.name, kind: 'Tool', label: t.name, to: '/tools?tool=' + t.name })),
  ];
  const matches = q ? all.filter((t) => `${t.kind} ${t.label}`.toLowerCase().includes(q)) : all;
  const run = /^run_[0-9a-z]+$/i.test(query.trim())
    ? [{ key: 'run', kind: 'Run', label: query.trim(), to: '/runs/' + query.trim() }]
    : [];
  return [...run, ...matches].slice(0, 12);
}

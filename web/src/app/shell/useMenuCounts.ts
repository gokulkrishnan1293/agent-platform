import { useAgents } from '../../features/agents';
import { useApplications } from '../../features/applications';
import { useTools } from '../../features/tools';
import type { AreaId } from './menuAreas';

/** Counts beside each area, from the lists the pages fetch anyway (shared through the query cache). */
export function useMenuCounts(): Partial<Record<AreaId, number>> {
  const agents = useAgents();
  const tools = useTools();
  const applications = useApplications();
  return {
    agents: agents.data?.length,
    tools: tools.data?.filter((t) => t.status !== 'missing').length,
    applications: applications.data?.length,
  };
}

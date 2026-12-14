import { useCallback, useState } from 'react';
import { useSearchParams } from 'react-router-dom';

import { Button, Panel } from '../../../ui';
import { AgentDrawer } from '../drawer/AgentDrawer';
import { useAgents } from '../hooks/useAgents';
import { AgentCard } from './AgentCard';
import { NewAgentDialog } from './NewAgentDialog';

/** The Agents grid. `?agent=<name>` opens the agent's drawer. */
export function AgentsPage() {
  const agents = useAgents();
  const [params, setParams] = useSearchParams();
  const [creating, setCreating] = useState(false);
  const open = params.get('agent');
  const close = useCallback(() => setParams({}), [setParams]);
  return (
    <div className="flex flex-col gap-4">
      <div className="flex justify-end">
        <Button variant="primary" onClick={() => setCreating(true)}>
          New agent
        </Button>
      </div>
      {agents.isPending && <p className="text-sm text-muted">Loading agents…</p>}
      {agents.isError && <p className="text-sm text-danger">Couldn't load agents: {agents.error.message}</p>}
      {agents.data?.length === 0 && (
        <Panel>
          <p className="text-sm text-muted">No agents yet. Create one to open the builder.</p>
        </Panel>
      )}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {agents.data?.map((agent) => (
          <AgentCard key={agent.name} agent={agent} onOpen={() => setParams({ agent: agent.name })} />
        ))}
      </div>
      {open && <AgentDrawer name={open} onClose={close} />}
      {creating && <NewAgentDialog onClose={() => setCreating(false)} />}
    </div>
  );
}

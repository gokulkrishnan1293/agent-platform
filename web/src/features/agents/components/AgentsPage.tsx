import { Plus, Search } from 'lucide-react';
import { RunSpotlight, useWorkspaceRuns } from '../../runs';
import { useCallback, useState } from 'react';
import { useSearchParams } from 'react-router-dom';

import { Button, Panel } from '../../../ui';
import { FirstRun } from './FirstRun';
import { Activity } from './Activity';
import { AgentDrawer } from '../drawer/AgentDrawer';
import { useAgents } from '../hooks/useAgents';
import { AgentCard } from './AgentCard';
import { NewAgentDialog } from './NewAgentDialog';

/** The Agents grid. `?agent=<name>` opens the agent's drawer. */
export function AgentsPage() {
  const agents = useAgents();
  const { active, featured, empty, error } = useWorkspaceRuns(!!agents.data?.length);
  const [params, setParams] = useSearchParams();
  const [creating, setCreating] = useState(false);
  const [filter, search] = useState('');
  const visible = agents.data?.filter((a) =>
    (a.name + ' ' + a.description).toLowerCase().includes(filter.toLowerCase()),
  );
  const open = params.get('agent');
  const close = useCallback(() => setParams({}), [setParams]);
  return (
    <div className="flex flex-col gap-4">
      {error && (
        <p role="status" className="text-sm text-muted">
          Run activity is temporarily unavailable.
        </p>
      )}
      {empty && agents.data?.[0] && <FirstRun agent={agents.data[0]} />}
      {featured && <RunSpotlight key={featured.id} summary={featured} />}
      {agents.data && <Activity agents={agents.data} />}
      <div className="flex items-center justify-between gap-3">
        <label className="flex min-w-0 max-w-md flex-1 items-center gap-2 rounded-xl border border-line bg-surface px-3 shadow-sm focus-within:ring-2 focus-within:ring-accent">
          <Search size={17} className="shrink-0 text-muted" aria-hidden />
          <input
            aria-label="Search agents"
            className="min-w-0 flex-1 py-2.5 text-sm outline-none! placeholder:text-muted"
            value={filter}
            onChange={(e) => search(e.target.value)}
            placeholder="Search agents"
          />
        </label>
        <Button variant="primary" onClick={() => setCreating(true)}>
          <Plus aria-hidden size={16} />
          New agent
        </Button>
      </div>
      {agents.isPending && <p className="text-sm text-muted">Loading agents…</p>}
      {agents.isError && <p className="text-sm text-danger">Couldn't load agents: {agents.error.message}</p>}
      {agents.data?.length === 0 && (
        <Panel>
          <div className="py-10 text-center">
            <h2 className="font-serif text-4xl">Create your first agent</h2>
            <p className="mt-2 text-sm text-muted">
              Start a draft, add tools and skills, then test it in the playground.
            </p>
          </div>
        </Panel>
      )}
      {!!agents.data?.length && !visible?.length && (
        <Panel>
          No matching agents. <Button onClick={() => search('')}>Clear search</Button>
        </Panel>
      )}
      <div className={`grid gap-5 md:grid-cols-2 ${(agents.data?.length ?? 0) > 2 ? 'xl:grid-cols-3' : ''}`}>
        {visible?.map((agent) => (
          <AgentCard
            key={agent.name}
            agent={agent}
            running={active.filter((r) => r.agent === agent.name).length}
            onOpen={() => setParams({ agent: agent.name })}
          />
        ))}
      </div>
      {open && <AgentDrawer name={open} onClose={close} />}
      {creating && <NewAgentDialog onClose={() => setCreating(false)} />}
    </div>
  );
}

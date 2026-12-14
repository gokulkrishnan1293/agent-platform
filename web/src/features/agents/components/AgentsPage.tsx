import { useState } from 'react';
import { useSearchParams } from 'react-router-dom';

import { Button, ListPage, Panel } from '../../../ui';
import { useWorkspaceRuns } from '../../runs';
import { AgentDrawer } from '../drawer/AgentDrawer';
import { useAgents } from '../hooks/useAgents';
import { AgentActivity } from './AgentActivity';
import { AgentCard } from './AgentCard';
import { AgentTable } from './AgentTable';
import { DraftRows } from './DraftRows';
import { type LibraryView, LibraryToolbar } from './LibraryToolbar';
import { NewAgentDialog } from './NewAgentDialog';

/** The Agents list (docs/10-ui.md#agents-list). `?agent=<name>` opens the drawer; `?new=1` New agent. */
export function AgentsPage() {
  const agents = useAgents();
  const { active, featured, empty, error } = useWorkspaceRuns(!!agents.data?.length);
  const [params, setParams] = useSearchParams();
  const [filter, setFilter] = useState('');
  const [view, setView] = useState<LibraryView>('cards');
  const all = agents.data ?? [];
  const visible = all.filter((a) =>
    (a.name + ' ' + a.description).toLowerCase().includes(filter.toLowerCase()),
  );
  const published = visible.filter((a) => a.latest_version);
  const running = (name: string) => active.filter((r) => r.agent === name).length;
  const open = (name: string) => setParams({ agent: name });
  const count = all.filter((a) => a.latest_version).length;
  const eyebrow = `Build · ${count} published · ${all.length - count} draft${all.length - count === 1 ? '' : 's'}`;
  return (
    <ListPage
      eyebrow={eyebrow}
      title="Agents"
      actions={
        <LibraryToolbar
          filter={filter}
          onFilter={setFilter}
          view={view}
          onView={setView}
          onNew={() => setParams({ new: '1' })}
        />
      }
    >
      {error && (
        <p role="status" className="text-sm text-muted">
          Run activity is temporarily unavailable.
        </p>
      )}
      <AgentActivity agents={all} featured={featured} noRuns={empty} />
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
      {!!all.length && !visible.length && (
        <Panel>
          No matching agents. <Button onClick={() => setFilter('')}>Clear search</Button>
        </Panel>
      )}
      {!!published.length && (
        <section aria-label="Published agents" className="flex flex-col gap-2.5">
          <h2 className="text-[15px] font-semibold">
            Published <span className="font-normal text-muted">· {published.length}</span>
          </h2>
          {view === 'table' ? (
            <AgentTable agents={published} running={running} onOpen={open} />
          ) : (
            <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
              {published.map((agent) => (
                <AgentCard
                  key={agent.name}
                  agent={agent}
                  running={running(agent.name)}
                  onOpen={() => open(agent.name)}
                />
              ))}
            </div>
          )}
        </section>
      )}
      <DraftRows agents={visible.filter((a) => !a.latest_version)} />
      {params.get('agent') && <AgentDrawer name={params.get('agent') ?? ''} onClose={() => setParams({})} />}
      {params.get('new') === '1' && <NewAgentDialog onClose={() => setParams({})} />}
    </ListPage>
  );
}

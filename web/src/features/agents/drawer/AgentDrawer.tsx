import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { Link } from 'react-router-dom';

import { Button, Drawer, type Tab, Tabs } from '../../../ui';
import { ComingInSlice } from '../../studio';
import { getDraft } from '../api';
import { useAgent, useAgentVersion } from '../hooks/useAgents';
import { ContractView } from './ContractView';
import { OverviewTab } from './OverviewTab';
import { StepsList } from './StepsList';
import { VersionList } from './VersionList';

type TabId = 'overview' | 'steps' | 'contract' | 'memory' | 'review' | 'evals' | 'versions' | 'call';
const TABS: Tab<TabId>[] = [
  { id: 'overview', label: 'Overview' },
  { id: 'steps', label: 'Steps' },
  { id: 'contract', label: 'Contract' },
  { id: 'memory', label: 'Memory' },
  { id: 'review', label: 'Review' },
  { id: 'evals', label: 'Evals' },
  { id: 'versions', label: 'Versions' },
  { id: 'call', label: 'Call it' },
];
const LATER: Partial<Record<TabId, [string, number]>> = {
  memory: ['Memory', 6],
  review: ['Review', 6],
  evals: ['Evals', 5],
  call: ['Call it', 7],
};

/** A quick look at one agent: its latest version, or its draft before the first publish. */
export function AgentDrawer({ name, onClose }: { name: string; onClose: () => void }) {
  const [tab, setTab] = useState<TabId>('overview');
  const agent = useAgent(name);
  const latest = agent.data?.latest_version ?? null;
  const version = useAgentVersion(name, latest);
  const draft = useQuery({ queryKey: ['agents', name, 'draft'], queryFn: () => getDraft(name) });
  const definition = latest ? version.data?.definition : draft.data?.definition;
  const later = LATER[tab];
  const title = (
    <>
      <h2 className="font-serif text-3xl">{name}</h2>
      <p className="font-mono text-xs text-muted">{`${name}@${latest ?? 'draft'}`}</p>
      {agent.data?.description && <p className="mt-1 text-sm text-ink-2">{agent.data.description}</p>}
      <div className="mt-3 flex gap-2">
        <Link
          to={`/agents/${name}`}
          className="rounded-md bg-accent px-3 py-1.5 text-sm font-medium text-white"
        >
          Open builder
        </Link>
        <Button disabled title="Arrives in slice 4">
          Playground
        </Button>
        <Button disabled title="Arrives in slice 5">
          Run evals
        </Button>
      </div>
    </>
  );
  return (
    <Drawer title={title} onClose={onClose} label={`Agent ${name}`}>
      <Tabs tabs={TABS} value={tab} onChange={setTab} label="Agent" />
      <div role="tabpanel" className="pt-5">
        {agent.isError && <p className="text-sm text-danger">{agent.error.message}</p>}
        {tab === 'overview' && definition && <OverviewTab definition={definition} />}
        {tab === 'steps' && definition && <StepsList definition={definition} name={name} />}
        {tab === 'contract' && definition && <ContractView definition={definition} />}
        {tab === 'versions' && <VersionList name={name} versions={agent.data?.published ?? []} />}
        {later && <ComingInSlice area={later[0]} slice={later[1]} />}
      </div>
    </Drawer>
  );
}

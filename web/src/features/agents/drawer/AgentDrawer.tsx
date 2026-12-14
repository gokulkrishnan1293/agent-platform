import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { Link } from 'react-router-dom';

import { AgentMark, Drawer, type Tab, Tabs } from '../../../ui';
import { LatestEval } from '../../evals';
import { MemoryTab, ReviewTab } from '../../memory';
import { ComingInSlice } from '../../studio';
import { getDraft } from '../api';
import { stepSkills } from '../definitionFacts';
import { useAgent, useAgentVersion } from '../hooks/useAgents';
import { ContractView } from './ContractView';
import { CopyAgent } from './CopyAgent';
import { DeleteAgent } from './DeleteAgent';
import { RenameAgent } from './RenameAgent';
import { CallIt } from './CallIt';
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
const LATER: Partial<Record<TabId, [string, number]>> = {};

/** A quick look at one agent: its latest version, or its draft before the first publish. */
export function AgentDrawer({ name, onClose }: { name: string; onClose: () => void }) {
  const [tab, setTab] = useState<TabId>('overview');
  const agent = useAgent(name);
  const latest = agent.data?.latest_version ?? null;
  const version = useAgentVersion(name, latest);
  const draft = useQuery({ queryKey: ['agents', name, 'draft'], queryFn: () => getDraft(name) });
  const definition = latest ? version.data?.definition : draft.data?.definition;
  const later = LATER[tab];
  const apps = agent.data?.applications ?? [];
  const title = (
    <>
      <div className="flex items-center gap-3">
        <AgentMark name={name} small />
        <h2 className="font-serif text-3xl break-all">{name}</h2>
      </div>
      <p className="mt-2 font-mono text-xs break-all text-muted">{`${name}@${latest ?? 'draft'}`}</p>
      {agent.data?.description && <p className="mt-1 text-sm text-ink-2">{agent.data.description}</p>}
      <div className="mt-3 flex flex-wrap items-center gap-2">
        <Link
          to={`/agents/${name}`}
          className="rounded-md bg-accent px-3 py-1.5 text-sm font-medium text-white"
        >
          Open builder
        </Link>
        <Link
          className="rounded-lg border border-line px-3 py-1.5 text-sm"
          to={'/agents/' + name + '?tab=playground' + (latest ? '&version=' + latest : '')}
        >
          Playground
        </Link>
        <Link
          className="rounded-lg border border-line px-3 py-1.5 text-sm"
          to={'/agents/' + name + '?tab=evals'}
        >
          Run evals
        </Link>
        {agent.data && <CopyAgent agent={agent.data} />}
        <RenameAgent key={name} name={name} />
        <DeleteAgent name={name} />
      </div>
    </>
  );
  return (
    <Drawer title={title} onClose={onClose} label={`Agent ${name}`}>
      <Tabs tabs={TABS} value={tab} onChange={setTab} label="Agent" />
      <div role="tabpanel" className="pt-5">
        {agent.isError && <p className="text-sm text-danger">{agent.error.message}</p>}
        {tab === 'overview' && definition && <OverviewTab definition={definition} applications={apps} />}
        {tab === 'steps' && definition && <StepsList definition={definition} name={name} />}
        {tab === 'contract' && definition && <ContractView definition={definition} />}
        {tab === 'memory' && <MemoryTab agent={name} choices={apps.map((a) => a.name)} />}
        {tab === 'review' && definition && <ReviewTab agent={name} skills={stepSkills(definition)} />}
        {tab === 'evals' && <LatestEval agent={name} />}
        {tab === 'versions' && (
          <VersionList name={name} versions={agent.data?.published ?? []} applications={apps} />
        )}
        {tab === 'call' && <CallIt agent={name} definition={definition} applications={apps} />}
        {later && <ComingInSlice area={later[0]} slice={later[1]} />}
      </div>
    </Drawer>
  );
}

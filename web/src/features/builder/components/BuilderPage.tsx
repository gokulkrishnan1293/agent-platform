import { useState } from 'react';
import { useParams, useSearchParams } from 'react-router-dom';

import { type Tab, Tabs } from '../../../ui';
import { stepSkills, useAgent, useAgentVersion, useDraftEditor, VersionList } from '../../agents';
import { SkillsPanel } from '../../skills';
import { ComingInSlice } from '../../studio';
import { BuildTab } from '../build/BuildTab';
import { ContractTab } from '../contract/ContractTab';
import { BuilderHeader } from './BuilderHeader';
import { PublishDialog } from './PublishDialog';

type TabId = 'build' | 'skill' | 'contract' | 'playground' | 'memory' | 'evals' | 'versions';
const TABS: Tab<TabId>[] = [
  { id: 'build', label: 'Build' },
  { id: 'skill', label: 'Skill' },
  { id: 'contract', label: 'Contract' },
  { id: 'playground', label: 'Playground' },
  { id: 'memory', label: 'Memory' },
  { id: 'evals', label: 'Evals' },
  { id: 'versions', label: 'Versions' },
];
const LATER: Partial<Record<TabId, number>> = { playground: 4, memory: 6, evals: 5 };

/** The agent page: the draft (editable, autosaved) or a published version (read-only). */
export function BuilderPage() {
  const name = useParams().name ?? '';
  const [params, setParams] = useSearchParams();
  const tab = (params.get('tab') as TabId | null) ?? 'build';
  const viewing = params.get('version');
  const go = (next: { tab?: TabId; version?: string | null }) => {
    const merged = { tab: next.tab ?? tab, version: next.version === undefined ? viewing : next.version };
    setParams(Object.fromEntries(Object.entries(merged).filter(([, v]) => v)) as Record<string, string>);
  };
  const agent = useAgent(name);
  const editor = useDraftEditor(name);
  const version = useAgentVersion(name, viewing);
  const [publishing, setPublishing] = useState(false);
  const definition = viewing ? version.data?.definition : editor.definition;
  const validation = viewing ? undefined : editor.validation;
  const errors = (validation?.problems ?? []).filter((p) => p.severity === 'error').length;
  const failed = agent.error ?? editor.draft.error;

  return (
    <div className="mx-auto flex max-w-[96rem] flex-col gap-5 px-7 py-6">
      <BuilderHeader
        name={name}
        versions={agent.data?.published ?? []}
        viewing={viewing}
        onView={(v) => go({ version: v })}
        state={editor.state}
        errors={errors}
        onPublish={() => setPublishing(true)}
      />
      <Tabs tabs={TABS} value={tab} onChange={(id) => go({ tab: id })} label="Agent builder" />
      {failed && <p className="text-sm text-danger">{failed.message}</p>}
      <div role="tabpanel">
        {definition && tab === 'build' && (
          <BuildTab
            key={viewing ?? 'draft'}
            definition={definition}
            validation={validation}
            readOnly={!!viewing}
            onChange={editor.update}
          />
        )}
        {definition && tab === 'skill' && <SkillsPanel used={stepSkills(definition)} />}
        {definition && tab === 'contract' && (
          <ContractTab
            definition={definition}
            problems={validation?.problems ?? []}
            readOnly={!!viewing}
            onChange={editor.update}
          />
        )}
        {tab === 'versions' && (
          <VersionList
            name={name}
            versions={agent.data?.published ?? []}
            onView={(v) => go({ tab: 'build', version: v })}
            onRestored={(draft) => {
              editor.reload(draft.definition, draft.validation);
              go({ tab: 'build', version: null });
            }}
          />
        )}
        {LATER[tab] && (
          <ComingInSlice area={TABS.find((t) => t.id === tab)?.label ?? ''} slice={LATER[tab] ?? 0} />
        )}
      </div>
      {publishing && <PublishDialog name={name} onClose={() => setPublishing(false)} />}
    </div>
  );
}

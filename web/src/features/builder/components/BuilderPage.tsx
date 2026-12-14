import { useState } from 'react';
import { useParams, useSearchParams } from 'react-router-dom';

import { ObjectPage, Tabs } from '../../../ui';
import { stepSkills, useAgent, useAgentVersion, useDraftEditor, VersionList } from '../../agents';
import { Playground } from '../../playground';
import { SkillsPanel } from '../../skills';
import { EvalsTab } from '../../evals';
import { MemoryTab, ReviewTab } from '../../memory';
import { BuildTab } from '../build/BuildTab';
import { ContractTab } from '../contract/ContractTab';
import { BuilderHeader } from './BuilderHeader';
import { TABS, type TabId } from './builderTabs';
import { PublishDialog } from './PublishDialog';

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

  const header = (
    <BuilderHeader
      name={name}
      agent={agent.data}
      viewing={viewing}
      onView={(v) => go({ version: v })}
      state={editor.state}
      errors={errors}
      onPublish={() => setPublishing(true)}
      onRunEvals={() => go({ tab: 'evals' })}
    />
  );
  const tabs = (
    <Tabs tabs={TABS} value={tab} onChange={(id) => go({ tab: id })} label="Agent" variant="line" />
  );
  return (
    <ObjectPage header={header} tabs={tabs} fill={tab === 'build'}>
      {failed && <p className="p-4 text-sm text-danger">{failed.message}</p>}
      <div role="tabpanel" className={tab === 'build' ? 'flex min-h-0 flex-1 flex-col' : ''}>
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
        {tab === 'playground' && definition && (
          <Playground definition={definition} ready={!!viewing || (editor.state === 'saved' && !errors)} />
        )}
        {tab === 'evals' && definition && (
          <EvalsTab
            agent={name}
            definition={definition}
            versions={(agent.data?.published ?? []).map((v) => v.version)}
            onChange={viewing ? undefined : editor.update}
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
        {tab === 'memory' && definition && (
          <div className="space-y-4">
            <ReviewTab agent={name} skills={stepSkills(definition)} />
            <MemoryTab agent={name} choices={(agent.data?.applications ?? []).map((a) => a.name)} />
          </div>
        )}
      </div>
      {publishing && <PublishDialog name={name} onClose={() => setPublishing(false)} />}
    </ObjectPage>
  );
}

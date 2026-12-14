import { useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { type Tab, Tabs } from '../../../ui';
import { ComingInSlice } from '../../studio';
import {
  WorkflowBuild,
  WorkflowContract,
  WorkflowPublishDialog,
  WorkflowVersions,
  useWorkflowEditor,
  useWorkflowVersion,
} from '../../workflows';
import { useApplication } from '../hooks/useApplications';
import { ApplicationHeader } from './ApplicationHeader';
import { FeedbackTab } from './FeedbackTab';
import { MemoryPanel } from './MemoryPanel';
import { RunsTab } from './RunsTab';
import { SettingsTab } from './SettingsTab';

type TabId = 'build' | 'contract' | 'versions' | 'memory' | 'feedback' | 'evals' | 'runs' | 'settings';
const TABS: Tab<TabId>[] = [
  { id: 'build', label: 'Build' },
  { id: 'contract', label: 'Contract' },
  { id: 'versions', label: 'Versions' },
  { id: 'memory', label: 'Memory' },
  { id: 'feedback', label: 'Feedback' },
  { id: 'evals', label: 'Evals' },
  { id: 'runs', label: 'Runs' },
  { id: 'settings', label: 'Settings' },
];

/** One application: header, then its tabs; Build edits the draft workflow (docs/10-ui.md#applications). */
export function ApplicationView({ name }: { name: string }) {
  const [params, setParams] = useSearchParams();
  const tab = (params.get('tab') as TabId | null) ?? 'build';
  const viewing = params.get('version');
  const go = (next: TabId, version: string | null = viewing) =>
    setParams({ app: name, tab: next, ...(version ? { version } : {}) }, { replace: true });
  const app = useApplication(name);
  const editor = useWorkflowEditor(name);
  const version = useWorkflowVersion(name, viewing);
  const [publishing, setPublishing] = useState(false);
  if (app.error) return <p role="alert">{app.error.message}</p>;
  if (!app.data) return <p role="status">Loading {name}…</p>;
  const application = app.data;
  const definition = viewing ? version.data?.definition : editor.definition;
  const problems = viewing ? [] : (editor.validation?.problems ?? []);
  const errors = problems.filter((p) => p.severity === 'error').length;
  const shared = { readOnly: !!viewing, onChange: editor.update };
  return (
    <section className="flex min-w-0 flex-col gap-5">
      <ApplicationHeader
        application={application}
        state={editor.state}
        errors={errors}
        viewing={viewing}
        onDraft={() => go(tab, null)}
        onPublish={() => setPublishing(true)}
        onCopied={(copy) => setParams({ app: copy, tab: 'build' })}
        onRenamed={(renamed) => setParams({ app: renamed, tab })}
        onDeleted={() => setParams({})}
      />
      <Tabs tabs={TABS} value={tab} label="Application" onChange={(next) => go(next)} />
      <div role="tabpanel">
        {tab === 'build' && definition && (
          <WorkflowBuild
            key={viewing ?? 'draft'}
            definition={definition}
            validation={viewing ? undefined : editor.validation}
            {...shared}
          />
        )}
        {tab === 'contract' && definition && (
          <WorkflowContract definition={definition} problems={problems} {...shared} />
        )}
        {tab === 'versions' && (
          <WorkflowVersions
            name={name}
            onView={(v) => go('build', v)}
            onRestored={(draft) => {
              editor.reload(draft.definition, draft.validation);
              go('build', null);
            }}
          />
        )}
        {tab === 'memory' && <MemoryPanel application={application} />}
        {tab === 'feedback' && <FeedbackTab application={application} />}
        {tab === 'evals' && <ComingInSlice area="Application evals: memory on vs off" slice={9} />}
        {tab === 'runs' && <RunsTab application={application} />}
        {tab === 'settings' && <SettingsTab key={application.name} application={application} />}
      </div>
      {publishing && <WorkflowPublishDialog name={name} onClose={() => setPublishing(false)} />}
    </section>
  );
}

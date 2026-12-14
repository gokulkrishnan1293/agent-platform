import { useState } from 'react';
import { useNavigate, useParams, useSearchParams } from 'react-router-dom';

import { ObjectPage, Tabs } from '../../../ui';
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
import { APP_TABS, type AppTab } from './appTabs';
import { ApplicationHeader } from './ApplicationHeader';
import { FeedbackTab } from './FeedbackTab';
import { MemoryPanel } from './MemoryPanel';
import { RunsTab } from './RunsTab';
import { SettingsTab } from './SettingsTab';

/** One application at `/applications/:name`, an object page; Build edits the draft workflow at full height. */
export function ApplicationPage() {
  const name = useParams().name ?? '';
  const navigate = useNavigate();
  const [params, setParams] = useSearchParams();
  const tab = (params.get('tab') as AppTab | null) ?? 'build';
  const viewing = params.get('version');
  const go = (next: AppTab, version: string | null = viewing) =>
    setParams({ tab: next, ...(version ? { version } : {}) }, { replace: true });
  const app = useApplication(name);
  const editor = useWorkflowEditor(name);
  const version = useWorkflowVersion(name, viewing);
  const [publishing, setPublishing] = useState(false);
  if (!app.data)
    return (
      <p role={app.error ? 'alert' : 'status'} className="p-8">
        {app.error ? app.error.message : `Loading ${name}…`}
      </p>
    );
  const application = app.data;
  const definition = viewing ? version.data?.definition : editor.definition;
  const problems = viewing ? [] : (editor.validation?.problems ?? []);
  const errors = problems.filter((p) => p.severity === 'error').length;
  const shared = { readOnly: !!viewing, onChange: editor.update };
  const header = (
    <ApplicationHeader
      application={application}
      state={editor.state}
      errors={errors}
      viewing={viewing}
      onDraft={() => go(tab, null)}
      onPublish={() => setPublishing(true)}
      onCopied={(copy) => navigate(`/applications/${copy}?tab=build`)}
      onRenamed={(renamed) => navigate(`/applications/${renamed}?tab=${tab}`, { replace: true })}
      onDeleted={() => navigate('/applications')}
    />
  );
  const tabs = (
    <Tabs tabs={APP_TABS} value={tab} label="Application" variant="line" onChange={(next) => go(next)} />
  );
  return (
    <ObjectPage header={header} tabs={tabs} fill={tab === 'build'}>
      {tab === 'build' && definition && (
        <WorkflowBuild
          key={viewing ?? 'draft'}
          name={name}
          live={viewing ? null : application.live_version}
          definition={definition}
          validation={viewing ? undefined : editor.validation}
          onPublish={() => setPublishing(true)}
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
      {tab === 'evals' && <ComingInSlice area="Application evals: memory on vs off" slice={11} />}
      {tab === 'runs' && <RunsTab application={application} />}
      {tab === 'settings' && <SettingsTab key={application.name} application={application} />}
      {publishing && <WorkflowPublishDialog name={name} onClose={() => setPublishing(false)} />}
    </ObjectPage>
  );
}

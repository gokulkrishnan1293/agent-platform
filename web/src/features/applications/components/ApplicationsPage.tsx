import { useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Button, Panel } from '../../../ui';
import { RunSpotlight, useWorkspaceRuns } from '../../runs';
import { useApplications } from '../hooks/useApplications';
import { ApplicationList } from './ApplicationList';
import { ApplicationView } from './ApplicationView';
import { NewApplicationDialog } from './NewApplicationDialog';

/** Application Studio's list page: applications on the left, the selected one on the right. */
export function ApplicationsPage() {
  const [params, setParams] = useSearchParams();
  const [creating, setCreating] = useState(false);
  const apps = useApplications();
  const { featured } = useWorkspaceRuns(true, 'application');
  const selected = params.get('app') ?? apps.data?.[0]?.name;
  const select = (name: string) => setParams({ app: name });
  return (
    <>
      {featured && <RunSpotlight key={featured.id} summary={featured} />}
      <div className="grid gap-6 md:grid-cols-[16rem_1fr]">
        <aside className="flex flex-col gap-3">
          <Button variant="primary" onClick={() => setCreating(true)}>
            New application
          </Button>
          <Panel>
            {apps.error && <p role="alert">{apps.error.message}</p>}
            {apps.data && <ApplicationList applications={apps.data} selected={selected} onSelect={select} />}
          </Panel>
        </aside>
        {selected ? (
          <ApplicationView key={selected} name={selected} />
        ) : (
          apps.data && (
            <Panel>
              <h2 className="font-serif text-3xl">Applications</h2>
              <p className="mt-2 text-sm text-muted">
                An application is a workflow of published agents and tools, built like an agent: steps in
                order or in parallel, each agent pinned at a version, with its own memory and feedback. Create
                one, build it, publish it, then call it from the consuming system.
              </p>
            </Panel>
          )
        )}
      </div>
      {creating && (
        <NewApplicationDialog
          onClose={() => setCreating(false)}
          onCreated={(name) => {
            setCreating(false);
            select(name);
          }}
        />
      )}
    </>
  );
}

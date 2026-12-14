import { Plus } from 'lucide-react';
import { Navigate, useNavigate, useSearchParams } from 'react-router-dom';

import { Button, ListPage, Panel } from '../../../ui';
import { useApplications } from '../hooks/useApplications';
import { AppActivity } from './AppActivity';
import { ApplicationTable } from './ApplicationTable';
import { NewApplicationDialog } from './NewApplicationDialog';

/** The Applications list (docs/10-ui.md#applications). `?new=1` opens New application; the old
 *  `?app=<name>` form redirects to the application's own page. */
export function ApplicationsPage() {
  const [params, setParams] = useSearchParams();
  const navigate = useNavigate();
  const apps = useApplications();
  const legacy = params.get('app');
  if (legacy) {
    const rest = new URLSearchParams(params);
    rest.delete('app');
    const query = rest.toString();
    return <Navigate replace to={`/applications/${legacy}${query ? '?' + query : ''}`} />;
  }
  const all = apps.data ?? [];
  const live = all.filter((a) => a.live_version).length;
  const paused = all.filter((a) => a.status === 'paused').length;
  return (
    <ListPage
      eyebrow={`Ship · ${live} live${paused ? ` · ${paused} paused` : ''}`}
      title="Applications"
      actions={
        <Button variant="primary" onClick={() => setParams({ new: '1' })}>
          <Plus aria-hidden size={16} /> New application
        </Button>
      }
    >
      <AppActivity applications={all} />
      {apps.error && <p role="alert">{apps.error.message}</p>}
      {apps.isPending && <p className="text-sm text-muted">Loading applications…</p>}
      {apps.data?.length === 0 && (
        <Panel>
          <h2 className="font-serif text-3xl">No applications yet</h2>
          <p className="mt-2 text-sm text-muted">
            An application is a workflow of published agents and tools, built like an agent: steps in order or
            in parallel, each agent pinned at a version, with its own memory and feedback. Create one, build
            it, publish it, then call it from the consuming system.
          </p>
        </Panel>
      )}
      {!!all.length && <ApplicationTable applications={all} />}
      {params.get('new') === '1' && (
        <NewApplicationDialog
          onClose={() => setParams({})}
          onCreated={(name) => navigate('/applications/' + name)}
        />
      )}
    </ListPage>
  );
}

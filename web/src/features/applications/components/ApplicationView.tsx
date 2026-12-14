import { useSearchParams } from 'react-router-dom';
import { Pill, type Tab, Tabs } from '../../../ui';
import { ComingInSlice } from '../../studio';
import { useApplication } from '../hooks/useApplications';
import { AgentsTab } from './AgentsTab';
import { FeedbackTab } from './FeedbackTab';
import { MemoryPanel } from './MemoryPanel';
import { RunsTab } from './RunsTab';
import { SettingsTab } from './SettingsTab';

type TabId = 'agents' | 'memory' | 'feedback' | 'evals' | 'runs' | 'settings';
const TABS: Tab<TabId>[] = [
  { id: 'agents', label: 'Agents' },
  { id: 'memory', label: 'Memory' },
  { id: 'feedback', label: 'Feedback' },
  { id: 'evals', label: 'Evals' },
  { id: 'runs', label: 'Runs' },
  { id: 'settings', label: 'Settings' },
];

/** One application: header, then its tabs (docs/10-ui.md#applications). */
export function ApplicationView({ name }: { name: string }) {
  const [params, setParams] = useSearchParams();
  const tab = (params.get('tab') as TabId | null) ?? 'agents';
  const app = useApplication(name);
  if (app.error) return <p role="alert">{app.error.message}</p>;
  if (!app.data) return <p role="status">Loading {name}…</p>;
  const application = app.data;
  return (
    <section className="flex min-w-0 flex-col gap-5">
      <header>
        <div className="flex flex-wrap items-center gap-3">
          <h2 className="font-serif text-4xl break-all">{application.name}</h2>
          <Pill tone={application.status === 'active' ? 'good' : 'warn'}>{application.status}</Pill>
        </div>
        <p className="mt-1 text-sm text-ink-2">{application.description || 'No objective written yet.'}</p>
        <p className="mt-1 font-mono text-xs text-muted">{application.id}</p>
      </header>
      <Tabs
        tabs={TABS}
        value={tab}
        label="Application"
        onChange={(next) => setParams({ app: name, tab: next }, { replace: true })}
      />
      <div role="tabpanel">
        {tab === 'agents' && <AgentsTab application={application} />}
        {tab === 'memory' && <MemoryPanel application={application} />}
        {tab === 'feedback' && <FeedbackTab application={application} />}
        {tab === 'evals' && <ComingInSlice area="Application evals: memory on vs off" slice={8} />}
        {tab === 'runs' && <RunsTab application={application} />}
        {tab === 'settings' && <SettingsTab key={application.name} application={application} />}
      </div>
    </section>
  );
}

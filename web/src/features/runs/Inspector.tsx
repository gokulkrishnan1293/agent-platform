import { lazy, Suspense, useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { CodeBlock, ObjectPage, Tabs } from '../../ui';
import { useTrace } from './useTrace';
import { LiveCalls } from './LiveCalls';
import { RunHeading } from './RunHeading';
import { Replay } from './Replay';
import { Timeline } from './Timeline';
import { SidePanel } from './inspector/SidePanel';
import { StepBars } from './inspector/StepBars';

const Steps = lazy(async () => ({ default: (await import('./Steps')).Steps }));

const views = { Steps, Timeline, Replay };
type Mode = keyof typeof views;
const tabs = (Object.keys(views) as Mode[]).map((id) => ({ id, label: id }));

/** The run inspector (docs/10-ui.md#runs-and-the-run-inspector), an object page at /runs/:id. */
export function Inspector() {
  const id = useParams().id ?? '';
  return <Detail key={id} id={id} />;
}
function Detail({ id }: { id: string }) {
  const { run, events, error, offline, calls } = useTrace(id);
  const [tab, setTab] = useState<Mode>('Steps');
  const [selected, select] = useState(0);
  useEffect(() => {
    const escape = (e: KeyboardEvent) => e.key === 'Escape' && select(0);
    window.addEventListener('keydown', escape);
    return () => window.removeEventListener('keydown', escape);
  }, []);
  if (!run) return <p className="p-6">{error?.message ?? 'Loading run…'}</p>;
  const View = views[tab];
  const view = { events, selected, select, status: run.status };
  const change = (t: Mode) => {
    setTab(t);
    if (t === 'Replay' && !selected) select(1);
  };
  return (
    <ObjectPage
      header={<RunHeading run={run} events={events} />}
      tabs={<Tabs label="Trace" variant="line" tabs={tabs} value={tab} onChange={change} />}
      fill={tab === 'Steps'}
    >
      {run.error && (
        <p role="alert" className="border-b border-line bg-danger-soft px-7 py-2 text-sm text-danger">
          {run.error.message}
        </p>
      )}
      {offline && <p className="px-7 py-2 text-sm">Reconnecting to trace…</p>}
      <div
        role="tabpanel"
        className={tab === 'Steps' ? 'flex min-h-0 flex-1 flex-col overflow-y-auto' : 'space-y-5'}
      >
        {!events.length && <p className="p-6">Waiting for worker…</p>}
        {!!events.length && tab === 'Steps' && (
          <>
            <div className="grid min-h-[24rem] flex-1 grid-rows-[minmax(0,1fr)] lg:grid-cols-[minmax(0,1fr)_25rem]">
              <Suspense fallback={<p className="p-6">Loading graph…</p>}>
                <Steps {...view} />
              </Suspense>
              <div className="min-h-0 space-y-4 overflow-y-auto border-l border-line bg-surface p-4">
                <LiveCalls calls={calls} runId={id} />
                <SidePanel run={run} events={events} selected={selected} select={select} />
              </div>
            </div>
            <StepBars events={events} select={select} />
          </>
        )}
        {!!events.length && tab !== 'Steps' && <View {...view} />}
        {tab !== 'Steps' && (
          <details className="rounded-xl border border-line bg-surface p-4 text-sm">
            <summary>Input, output and item lineage</summary>
            <CodeBlock value={{ input: run.input, output: run.output, items: run.items }} />
          </details>
        )}
      </div>
    </ObjectPage>
  );
}

import { lazy, Suspense, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { AgentMark, Tabs, CodeBlock } from '../../ui';
import { RunMetrics } from './RunMetrics';
import { useTrace } from './useTrace';
import { RunStatus, Cancel } from './RunStatus';
import { Replay } from './Replay';
import { Timeline } from './Timeline';
import { EventDetail } from './EventDetail';

const Steps = lazy(async () => ({ default: (await import('./Steps')).Steps }));

const views = { Steps, Timeline, Replay };
type Mode = keyof typeof views;
const tabs = (Object.keys(views) as Mode[]).map((id) => ({ id, label: id }));
export function Inspector() {
  const id = useParams().id ?? '';
  return <Detail key={id} id={id} />;
}
function Detail({ id }: { id: string }) {
  const { run, events, error, offline } = useTrace(id);
  const [tab, setTab] = useState<Mode>('Steps');
  const [selected, select] = useState(0);
  useEffect(() => {
    function escape(e: KeyboardEvent) {
      if (e.key === 'Escape') select(0);
    }
    window.addEventListener('keydown', escape);
    return () => window.removeEventListener('keydown', escape);
  }, []);
  if (!run) return <p className="p-6">{error?.message ?? 'Loading run…'}</p>;
  const View = views[tab];
  const current = events[selected - 1];
  return (
    <div className="mx-auto max-w-7xl space-y-5 p-4 md:p-8">
      <Link className="text-sm text-accent" to="/runs">
        ← Run history
      </Link>
      <div className="flex flex-wrap items-center gap-3">
        {run.agent && <AgentMark name={run.agent} />}
        <h1 className="font-serif text-4xl tracking-tight break-all sm:text-5xl">
          {run.agent ?? run.tool?.name}
        </h1>
        <span className="font-mono text-xs">{run.agent_version ?? run.tool?.version}</span>
        <RunStatus status={run.status} />
        <Cancel run={run} />
        <span className="ml-auto text-xs break-all text-muted">
          {run.mode} · {id}
        </span>
      </div>
      <RunMetrics run={run} events={events} />{' '}
      {run.error && (
        <p role="alert" className="text-danger">
          {run.error.message}
        </p>
      )}
      <Tabs
        label="Trace"
        tabs={tabs}
        value={tab}
        onChange={(t) => {
          setTab(t);
          if (t === 'Replay' && !selected) select(1);
        }}
      />
      {offline && <p>Reconnecting to trace…</p>}
      <div
        role="tabpanel"
        className={current ? 'grid items-start gap-4 lg:grid-cols-[minmax(0,1fr)_22rem]' : ''}
      >
        <div className="min-w-0">
          {events.length ? (
            <Suspense fallback="Loading graph…">
              <View {...{ events, selected, select, status: run.status }} />
            </Suspense>
          ) : (
            <p>Waiting for worker…</p>
          )}
        </div>
        {current && (
          <EventDetail
            key={current.id}
            event={current}
            start={events[0]?.ts ?? run.queued_at}
            close={() => select(0)}
            cited={new Set((run.items ?? []).flatMap((item) => item.memory_used ?? []))}
          />
        )}
      </div>
      <details className="rounded-xl border border-line bg-surface p-4 text-sm">
        <summary>Input, output and item lineage</summary>
        <CodeBlock value={{ input: run.input, output: run.output, items: run.items }} />
      </details>
    </div>
  );
}

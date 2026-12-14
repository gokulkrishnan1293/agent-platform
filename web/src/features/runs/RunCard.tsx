import { useState } from 'react';
import { Link } from 'react-router-dom';
import { SaveAsCase } from '../evals';
import { CodeBlock, Button } from '../../ui';
import { RunActivity } from './RunActivity';
import { describeRun } from './describeRun';
import { duration, live } from './api';
import { useTrace } from './useTrace';
import { RunStatus, Cancel } from './RunStatus';
export function RunCard({ id }: { id: string }) {
  const { run, events, error, offline } = useTrace(id);
  const [saving, setSaving] = useState(false);
  if (!run) return <p>{error?.message ?? 'Loading run…'}</p>;
  const progress = describeRun(run, events, run.items);
  return (
    <article className="min-w-0 space-y-4 rounded-2xl border border-line bg-surface p-5 shadow-sm">
      <div className="flex flex-wrap items-center gap-3">
        <RunStatus status={run.status} />
        <span className="text-xs text-muted">
          {new Date(run.queued_at).toLocaleTimeString()} · {run.agent_version}
          {run.usage?.duration_ms != null && ' · ' + duration(run.usage.duration_ms)}
        </span>
        <Cancel run={run} />
        <Link className="ml-auto text-sm font-medium text-accent" to={'/runs/' + id}>
          Open run ↗
        </Link>
      </div>
      <div aria-live="polite">
        <h3 className="font-serif text-3xl break-words">{progress.headline}</h3>
        {live(run) && <p className="mt-1 text-sm text-muted">{progress.caption}</p>}
      </div>
      <details className="rounded-lg bg-soft p-3 text-xs">
        <summary>Submitted input</summary>
        <CodeBlock value={run.input} />
      </details>
      <p className="border-t border-line-2 pt-4 text-xs font-medium tracking-wide text-muted uppercase">
        {offline
          ? 'Reconnecting…'
          : 'Run activity · ' + events.length + (events.length === 1 ? ' event' : ' events')}
      </p>
      <RunActivity events={events} status={run.status} />
      {run.error && (
        <p role="alert" className="text-danger">
          {run.error.message}
        </p>
      )}
      {run.status === 'succeeded' && (
        <>
          <div className="flex items-center justify-between">
            <h3 className="font-medium">Output</h3>
            <span className="flex gap-2">
              {run.agent && <Button onClick={() => setSaving(true)}>Save as eval case</Button>}
              <Button onClick={() => void navigator.clipboard.writeText(JSON.stringify(run.output, null, 2))}>
                Copy output
              </Button>
            </span>
          </div>
          <CodeBlock value={run.output} />
        </>
      )}
      {saving && run.agent && (
        <SaveAsCase agent={run.agent} runId={id} output={run.output} onClose={() => setSaving(false)} />
      )}
    </article>
  );
}

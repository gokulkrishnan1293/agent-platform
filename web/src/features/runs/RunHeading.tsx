import { formatAgo } from '../../lib/format';
import { AgentMark, ObjectHeader } from '../../ui';
import { runPath, type Run, type TraceEvent } from './api';
import { SaveRunAsCase } from './inspector/SaveRunAsCase';
import { RunMetrics } from './RunMetrics';
import { Cancel, RunStatus } from './RunStatus';

/** The inspector's header: breadcrumb (through the workflow run, for a child run), what ran with its version,
 *  status, mode, case key and age, its actions, and the totals as small boxes. */
export function RunHeading({ run, events }: { run: Run; events: TraceEvent[] }) {
  const workflow = !run.agent && !run.tool;
  const name = run.agent ?? run.tool?.name ?? 'Workflow';
  const version = run.agent_version ?? run.tool?.version ?? run.application_version;
  const item = run.item_index != null ? ` [${run.item_index}]` : '';
  const crumbs = [{ to: '/runs', label: 'Runs' }];
  if (run.parent_run_id)
    crumbs.push({
      to: runPath(run.parent_run_id),
      label: `Workflow run · step ${run.parent_step_id}${item}`,
    });
  return (
    <ObjectHeader
      crumbs={crumbs}
      current={<span className="font-mono">{run.id}</span>}
      title={
        <>
          {run.agent && <AgentMark name={run.agent} small />}
          {name}
        </>
      }
      meta={
        <>
          <span className="font-mono text-xs">{workflow ? `application ${version ?? ''}` : version}</span>
          <RunStatus status={run.status} />
          <span className="text-xs text-muted" title={new Date(run.queued_at).toLocaleString()}>
            {run.mode}
            {run.case_key && <span className="font-mono"> · {run.case_key}</span>} ·{' '}
            {formatAgo(run.queued_at)}
          </span>
        </>
      }
      actions={
        <>
          <Cancel run={run} />
          <SaveRunAsCase run={run} />
        </>
      }
    >
      <RunMetrics run={run} events={events} />
    </ObjectHeader>
  );
}

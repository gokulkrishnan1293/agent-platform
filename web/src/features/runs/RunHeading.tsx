import { Link } from 'react-router-dom';

import { AgentMark } from '../../ui';
import { runPath, type Run } from './api';
import { Cancel, RunStatus } from './RunStatus';

/** Back link (to the workflow run, for a child run), what ran, its version, status and cancel. */
export function RunHeading({ run }: { run: Run }) {
  const workflow = !run.agent && !run.tool;
  const name = run.agent ?? run.tool?.name ?? `workflow ${run.case_key ?? ''}`;
  const version = run.agent_version ?? run.tool?.version ?? run.application_version;
  return (
    <>
      <nav aria-label="Breadcrumb" className="flex gap-2 text-sm">
        <Link className="text-accent" to="/runs">
          ← Run history
        </Link>
        {run.parent_run_id && (
          <>
            <span className="text-muted">/</span>
            <Link className="text-accent" to={runPath(run.parent_run_id)}>
              workflow run · step {run.parent_step_id}
              {run.item_index !== undefined && run.item_index !== null ? ` [${run.item_index}]` : ''}
            </Link>
          </>
        )}
      </nav>
      <div className="flex flex-wrap items-center gap-3">
        {run.agent && <AgentMark name={run.agent} />}
        <h1 className="font-serif text-4xl tracking-tight break-all sm:text-5xl">{name}</h1>
        <span className="font-mono text-xs">{workflow ? `application ${version ?? ''}` : version}</span>
        <RunStatus status={run.status} />
        <Cancel run={run} />
        <span className="ml-auto text-xs break-all text-muted">
          {run.mode} · {run.id}
        </span>
      </div>
    </>
  );
}

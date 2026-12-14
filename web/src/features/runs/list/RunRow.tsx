import { ChevronRight } from 'lucide-react';
import { Link } from 'react-router-dom';
import { formatAgo } from '../../../lib/format';
import { AgentMark } from '../../../ui';
import { duration, runPath, type Run } from '../api';
import { RunStatus } from '../RunStatus';
import { isWorkflow, whatRan } from './runRowParts';

type Props = { run: Run; child?: boolean; open?: boolean; onToggle?: () => void };

/** One run in the runs table; a workflow run has a button that shows its child runs under it. */
export function RunRow({ run, child = false, open = false, onToggle }: Props) {
  const tokens = run.usage ? (run.usage.tokens_in ?? 0) + (run.usage.tokens_out ?? 0) : null;
  return (
    <tr className={'border-t border-line-2 hover:bg-soft ' + (child ? 'bg-card' : '')}>
      <td className="w-10 pl-3">
        {isWorkflow(run) && onToggle && (
          <button
            type="button"
            aria-expanded={open}
            aria-label={(open ? 'Hide' : 'Show') + ' child runs of ' + run.id}
            onClick={onToggle}
            className="grid size-7 place-items-center rounded-md text-muted hover:bg-chip"
          >
            <ChevronRight
              aria-hidden
              className={'size-4 transition-transform ' + (open ? 'rotate-90' : '')}
            />
          </button>
        )}
      </td>
      <td className={'py-3 pr-4 ' + (child ? 'pl-8' : '')}>
        <Link
          className="flex items-center gap-3 font-medium text-accent-ink hover:underline"
          to={runPath(run.id)}
        >
          {run.agent && <AgentMark name={run.agent} small />}
          <span>
            {whatRan(run)}
            <span className="block font-mono text-xs text-muted">
              {run.id.slice(-8)}
              {run.parent_step_id && ` · step ${run.parent_step_id}`}
              {run.item_index != null && ` [${run.item_index}]`}
            </span>
          </span>
        </Link>
      </td>
      <td className="px-4">
        <RunStatus status={run.status} />
      </td>
      <td className="px-4">
        {run.mode}
        {run.case_key && <span className="block font-mono text-xs text-muted">{run.case_key}</span>}
      </td>
      <td className="px-4">{duration(run.usage?.duration_ms)}</td>
      <td className="px-4">{tokens == null ? '—' : tokens.toLocaleString()}</td>
      <td className="px-4 text-xs text-muted" title={new Date(run.queued_at).toLocaleString()}>
        {formatAgo(run.queued_at)}
      </td>
    </tr>
  );
}

import { StatusDot, ActivityTile } from '../../ui';
import { formatAgo } from '../../lib/format';
import { duration, live, type Run } from './api';
import { describeRun } from './describeRun';
import { useTrace } from './useTrace';

/** The activity tile for the running or the last run: what ran, its headline (distinct items for parallel
 *  steps), calls and duration; it opens the run in the inspector. */
export function RunTile({ summary }: { summary: Run }) {
  const running = live(summary);
  const { run, events } = useTrace(summary.id, running);
  const current = running && run ? run : summary;
  const { headline } = describeRun(current, events, run?.items);
  const usage = current.usage;
  const what = current.agent
    ? `${current.agent}@${current.agent_version ?? 'draft'}`
    : `workflow ${current.application_version ?? ''}`;
  const calls = usage ? ` · ${usage.model_calls} model · ${usage.tool_calls} tool calls` : '';
  return (
    <ActivityTile
      to={'/runs/' + current.id}
      label={running ? 'Running now' : 'Last run · ' + formatAgo(current.queued_at)}
      tone={running ? 'running' : current.status === 'failed' ? 'attention' : 'neutral'}
      title={
        <>
          <StatusDot
            tone={current.status === 'failed' ? 'bad' : running ? 'neutral' : 'good'}
            live={running}
          />
          {what}
        </>
      }
      detail={`${headline}${calls}${usage?.duration_ms != null ? ' · ' + duration(usage.duration_ms) : ''} →`}
    />
  );
}

import { ArrowRight, Cpu, Wrench } from 'lucide-react';
import { Link } from 'react-router-dom';
import { duration, live, type Run } from './api';
import { RunStatus } from './RunStatus';
import { useTrace } from './useTrace';
import { PaperStack } from './PaperStack';
import { describeRun } from './describeRun';

export function RunSpotlight({ summary }: { summary: Run }) {
  const { run, events, offline } = useTrace(summary.id, live(summary));
  const current = live(summary) && run ? run : summary;
  const { headline, caption, count } = describeRun(current, events, run?.items);
  const usage = current.usage;
  const tools = usage?.tool_calls ?? 0;
  const models = usage?.model_calls ?? 0;
  return (
    <section
      aria-label="Featured run"
      className="mb-2 overflow-hidden rounded-2xl border border-line bg-surface shadow-sm"
    >
      <div className="flex flex-wrap items-center justify-between gap-5 p-5 sm:px-7 sm:py-6">
        <div className="min-w-0 flex-auto">
          <div className="flex flex-wrap items-center gap-3">
            <RunStatus status={current.status} />
            <span className="font-mono text-xs break-all text-muted">
              {current.agent ?? 'workflow'}@{current.agent_version ?? current.application_version}
            </span>
            {!live(current) && <span className="text-xs text-muted">Latest run</span>}
          </div>
          <h2 className="mt-3 font-serif text-4xl tracking-tight break-words sm:text-[2.6rem]">{headline}</h2>
          <p className="mt-1 text-sm break-words text-muted">
            {offline && live(current) ? 'Reconnecting to run…' : caption}
          </p>
        </div>
        <PaperStack count={count} status={current.status} />
      </div>
      <div className="flex flex-wrap items-center gap-x-5 gap-y-3 border-t border-line-2 bg-card px-5 py-3 text-xs text-muted sm:px-7">
        {usage && (
          <>
            <span className="inline-flex items-center gap-2">
              <Cpu size={15} aria-hidden className="text-accent" />
              {models} model {models === 1 ? 'call' : 'calls'}
            </span>
            <span className="inline-flex items-center gap-2">
              <Wrench size={15} aria-hidden className="text-link" />
              {tools} tool {tools === 1 ? 'call' : 'calls'}
            </span>
            {usage.duration_ms != null && <span>{duration(usage.duration_ms)}</span>}
          </>
        )}
        <Link
          to={'/runs/' + current.id}
          className="ml-auto inline-flex items-center gap-2 rounded-[10px] bg-accent px-4 py-2 text-sm font-medium text-white hover:bg-accent-ink"
        >
          Inspect run <ArrowRight aria-hidden size={16} />
        </Link>
      </div>
    </section>
  );
}

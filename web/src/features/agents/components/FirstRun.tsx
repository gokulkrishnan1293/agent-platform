import { ArrowRight, Box, FileInput, Workflow } from 'lucide-react';
import { Link } from 'react-router-dom';
import type { AgentSummary } from '../types';

export function FirstRun({ agent }: { agent: AgentSummary }) {
  const ready = agent.latest_version || (!agent.draft_errors && agent.steps > 0);
  const version = agent.latest_version ? '&version=' + agent.latest_version : '';
  return (
    <section className="mb-2 flex flex-wrap items-center justify-between gap-6 overflow-hidden rounded-2xl border border-line bg-surface px-6 py-7 shadow-sm sm:px-8">
      <div className="min-w-0">
        <p className="font-mono text-xs break-all text-accent">
          {agent.name}@{agent.latest_version ?? 'draft'}
        </p>
        <h2 className="mt-2 font-serif text-4xl tracking-tight sm:text-[2.6rem]">
          {ready ? 'Try a playground run' : 'Finish setting up your agent'}
        </h2>
        <p className="mt-2 text-sm text-muted">
          {ready
            ? 'Follow the steps, inspect tool calls and review the output.'
            : 'Configure the draft in the builder, then test it in the playground.'}
        </p>
        <Link
          className="mt-5 inline-flex items-center gap-2 rounded-[10px] bg-accent px-4 py-2 text-sm font-medium text-white hover:bg-accent-ink"
          to={'/agents/' + agent.name + (ready ? '?tab=playground' + version : '')}
        >
          {ready ? 'Open playground' : 'Open builder'} <ArrowRight aria-hidden size={16} />
        </Link>
      </div>
      <div aria-hidden className="hidden items-center pr-6 lg:flex">
        {[FileInput, Workflow, Box].map((Icon, i) => (
          <div key={i} className="flex items-center">
            {i > 0 && <span className="w-10 border-t-2 border-dashed border-accent/40" />}
            <div
              className={`grid place-items-center rounded-2xl border shadow-sm ${i === 1 ? 'size-20 -rotate-6 border-accent bg-accent text-white ring-4 ring-accent-soft' : 'size-14 border-line bg-card text-accent'}`}
            >
              <Icon size={i === 1 ? 34 : 24} strokeWidth={1.6} />
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}

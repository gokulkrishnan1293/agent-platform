import { History, Plus } from 'lucide-react';
import { Link } from 'react-router-dom';
import type { AgentDefinition } from '../../lib/contracts';
import { AgentMark, Button } from '../../ui';
import { Inputs } from './Inputs';
import { RunInbox } from './RunInbox';
import { useSession } from './useSession';

type Props = { definition: AgentDefinition; ready: boolean };
export function Playground({ definition, ready }: Props) {
  const { session, agent, runs, action } = useSession(definition);
  return (
    <div className="space-y-4">
      <header className="flex flex-wrap items-center gap-3 rounded-2xl border border-line bg-surface px-5 py-4 shadow-sm">
        <div className="mr-auto min-w-0">
          <h2 className="font-semibold">Playground · {definition.version}</h2>
          <p className="mt-1 font-mono text-xs break-all text-muted">
            {session
              ? session.id + ' · ' + new Date(session.started_at).toLocaleTimeString()
              : 'Your first run starts a session'}
          </p>
        </div>
        <Link
          className="inline-flex items-center gap-2 text-sm font-medium text-accent hover:underline"
          to={'/runs?agent=' + agent}
        >
          <History size={16} aria-hidden /> View history
        </Link>
        <Button disabled={action.isPending} onClick={() => action.mutate('new')}>
          <Plus size={16} aria-hidden />
          New session
        </Button>
        {session && (
          <Button disabled={action.isPending} onClick={() => action.mutate('end')}>
            End session
          </Button>
        )}
      </header>
      <div className="grid items-start gap-4 lg:grid-cols-[minmax(0,1fr)_20rem] xl:grid-cols-[minmax(0,1fr)_22rem]">
        <div className="order-last min-w-0 space-y-4 lg:order-first">
          {runs.error && <p role="alert">{runs.error.message}</p>}
          {runs.isLoading && <p role="status">Loading session…</p>}
          {runs.data?.length ? (
            <RunInbox key={runs.data[0]?.id} runs={runs.data} />
          ) : (
            !runs.error &&
            !runs.isLoading && (
              <div className="flex min-h-80 flex-col items-center justify-center gap-3 rounded-2xl border border-dashed border-dot bg-card/85 p-8 text-center">
                <AgentMark name={agent} />
                <h3 className="max-w-full font-serif text-3xl break-words">Ready to test {agent}</h3>
                <p className="max-w-sm text-sm leading-relaxed text-muted">
                  Fill in the run inputs or paste JSON. Follow each step here as it runs, then open the trace
                  to replay it.
                </p>
              </div>
            )
          )}
        </div>
        <aside className="min-w-0 space-y-3">
          {!ready && (
            <p className="rounded-lg bg-warn-soft p-3 text-sm text-warn-ink">
              Save the draft and resolve any errors before running.
            </p>
          )}
          {action.error && (
            <p role="alert" className="text-sm text-danger">
              {action.error.message}
            </p>
          )}
          <Inputs
            key={definition.version}
            definition={definition}
            disabled={!ready || action.isPending}
            submit={(input, memory, caseKey) => action.mutate({ input, memory, caseKey })}
          />
        </aside>
      </div>
    </div>
  );
}

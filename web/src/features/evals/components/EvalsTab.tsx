import { useState } from 'react';

import type { AgentDefinition } from '../../../lib/contracts';
import { type Tab, Tabs } from '../../../ui';
import { useEvalSets } from '../hooks/useEvals';
import { CasesPanel } from './CasesPanel';
import { GatePanel } from './GatePanel';
import { RunsPanel } from './RunsPanel';
import { ScoringPanel } from './ScoringPanel';
import { SetList } from './SetList';

type View = 'runs' | 'cases' | 'scoring' | 'gate';
const VIEWS: Tab<View>[] = [
  { id: 'runs', label: 'Runs' },
  { id: 'cases', label: 'Cases' },
  { id: 'scoring', label: 'Scoring' },
  { id: 'gate', label: 'Gate' },
];

type Props = {
  agent: string;
  definition: AgentDefinition;
  versions: string[];
  onChange?: (change: (current: AgentDefinition) => AgentDefinition) => void;
};

/** The builder's Evals tab: eval sets, their cases and scoring, eval runs, and the draft's gate. */
export function EvalsTab({ agent, definition, versions, onChange }: Props) {
  const sets = useEvalSets(agent);
  const [picked, setPicked] = useState<string>();
  const [view, setView] = useState<View>('runs');
  const gate = definition.eval_gate as { eval_set?: string; min?: Record<string, number> } | undefined;
  const all = sets.data ?? [];
  const current = all.find((s) => s.id === picked) ?? all.find((s) => s.name === gate?.eval_set) ?? all[0];
  const minimums = current?.name === gate?.eval_set ? gate?.min : undefined;
  return (
    <div className="grid min-w-0 items-start gap-4 md:grid-cols-[14rem_minmax(0,1fr)]">
      <SetList agent={agent} sets={all} selected={current?.id} onSelect={setPicked} />
      <section className="flex min-w-0 flex-col gap-4 rounded-2xl border border-line bg-surface p-5 shadow-sm">
        {sets.isError && <p className="text-sm text-danger">{sets.error.message}</p>}
        {!current && sets.data && (
          <p className="text-sm text-muted">
            Add an eval set, then cases with the output you expect. Eval runs score the draft or a version
            against them, and the gate decides whether a draft may be published.
          </p>
        )}
        {current && (
          <>
            <Tabs tabs={VIEWS} value={view} onChange={setView} label={`Eval set ${current.name}`} />
            {view === 'runs' && (
              <RunsPanel key={current.id} set={current} versions={versions} minimums={minimums} />
            )}
            {view === 'cases' && <CasesPanel key={current.id} set={current} />}
            {view === 'scoring' && <ScoringPanel key={current.id} set={current} />}
            {view === 'gate' && (
              <GatePanel agent={agent} sets={all} definition={definition} onChange={onChange} />
            )}
          </>
        )}
      </section>
    </div>
  );
}

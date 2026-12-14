import { useState } from 'react';

import { Button, INPUT_CLASS } from '../../../ui';
import { useEvalActions } from '../hooks/useEvals';
import type { EvalSet } from '../types';

type Props = { agent: string; sets: EvalSet[]; selected?: string; onSelect: (id: string) => void };

/** The agent's eval sets, and a short form to add one. */
export function SetList({ agent, sets, selected, onSelect }: Props) {
  const { createSet } = useEvalActions(agent);
  const [name, setName] = useState('');
  const add = () =>
    createSet.mutate(
      { name, description: '' },
      {
        onSuccess: (created) => {
          setName('');
          onSelect(created.id);
        },
      },
    );
  return (
    <aside className="flex min-w-0 flex-col gap-2 rounded-2xl border border-line bg-surface p-2 shadow-sm">
      <h3 className="px-3 py-2 text-sm font-semibold">Eval sets · {sets.length}</h3>
      {sets.map((s) => (
        <button
          key={s.id}
          aria-pressed={s.id === selected}
          onClick={() => onSelect(s.id)}
          className="flex flex-col items-start rounded-xl border border-transparent px-3 py-2 text-left hover:bg-soft aria-pressed:border-accent/30 aria-pressed:bg-accent-soft"
        >
          <span className="font-mono text-sm">{s.name}</span>
          <span className="text-xs text-muted">
            {s.cases} case{s.cases === 1 ? '' : 's'}
          </span>
        </button>
      ))}
      <form
        className="flex flex-col gap-2 border-t border-line-2 p-2"
        onSubmit={(e) => {
          e.preventDefault();
          add();
        }}
      >
        <input
          aria-label="New eval set name"
          placeholder="new-set-name"
          className={`${INPUT_CLASS} font-mono text-xs`}
          value={name}
          onChange={(e) => setName(e.target.value)}
        />
        <Button type="submit" disabled={!name || createSet.isPending}>
          Add eval set
        </Button>
        {createSet.isError && <p className="text-xs text-danger">{createSet.error.message}</p>}
      </form>
    </aside>
  );
}

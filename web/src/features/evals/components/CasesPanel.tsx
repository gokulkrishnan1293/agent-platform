import { useRef, useState } from 'react';

import { Button, Pill } from '../../../ui';
import type { CaseBody } from '../api';
import { useCases, useEvalActions } from '../hooks/useEvals';
import type { EvalCase, EvalSet } from '../types';
import { CaseDialog } from './CaseDialog';

const EMPTY: CaseBody = { input: {}, expected: {}, tags: [] };
const brief = (value: unknown) => JSON.stringify(value).slice(0, 90);

/** The set's cases: add one, upload JSONL (`{input, expected, tags?}` per line), edit, archive. */
export function CasesPanel({ set }: { set: EvalSet }) {
  const cases = useCases(set.id);
  const actions = useEvalActions(set.agent);
  const [editing, setEditing] = useState<EvalCase | 'new'>();
  const file = useRef<HTMLInputElement>(null);
  const save = editing === 'new' ? actions.addCase : actions.revise;
  const onSave = (body: CaseBody) => {
    const done = { onSuccess: () => setEditing(undefined) };
    if (editing === 'new') actions.addCase.mutate({ setId: set.id, body }, done);
    else if (editing) actions.revise.mutate({ id: editing.id, body }, done);
  };
  return (
    <div className="flex flex-col gap-3">
      <div className="flex flex-wrap gap-2">
        <Button onClick={() => setEditing('new')}>Add case</Button>
        <Button onClick={() => file.current?.click()}>Upload JSONL</Button>
        <input
          ref={file}
          type="file"
          accept=".jsonl,.json,.txt"
          className="hidden"
          aria-label="JSONL file of cases"
          onChange={(e) => {
            const chosen = e.target.files?.[0];
            if (chosen) actions.upload.mutate({ setId: set.id, file: chosen });
            e.target.value = '';
          }}
        />
        {actions.upload.isError && <p className="text-xs text-danger">{actions.upload.error.message}</p>}
      </div>
      <ul className="flex flex-col divide-y divide-line-2 rounded-xl border border-line text-sm">
        {(cases.data ?? []).map((c) => (
          <li key={c.id} className="flex flex-wrap items-center gap-3 px-4 py-2.5">
            <span className="font-mono text-xs text-ink-2">
              {c.id.slice(-8)} · r{c.revision}
            </span>
            <Pill>{c.source}</Pill>
            {c.tags.map((t) => (
              <Pill key={t}>{t}</Pill>
            ))}
            <span className="min-w-0 flex-1 truncate font-mono text-xs text-muted">{brief(c.expected)}</span>
            <Button onClick={() => setEditing(c)}>Edit</Button>
            <Button onClick={() => actions.archive.mutate(c.id)}>Archive</Button>
          </li>
        ))}
        {cases.data?.length === 0 && <li className="px-4 py-3 text-muted">No cases yet.</li>}
      </ul>
      {editing && (
        <CaseDialog
          title={editing === 'new' ? 'New eval case' : `Edit case ${editing.id.slice(-8)}`}
          initial={editing === 'new' ? EMPTY : editing}
          busy={save.isPending}
          error={save.error?.message}
          onSave={onSave}
          onClose={() => setEditing(undefined)}
        />
      )}
    </div>
  );
}

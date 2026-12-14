import { useState } from 'react';
import { useNavigate } from 'react-router-dom';

import type { JsonSchema } from '../../../lib/contracts';
import { Button, Field, INPUT_CLASS, Modal } from '../../../ui';
import { InputForm, useInputForm } from '../../playground';
import { useWorkflowVersion } from '../../workflows';
import { useApplicationChange } from '../hooks/useApplications';
import { uiCaseKey } from '../run';

type Props = { name: string; version: string; onClose: () => void };

/** The live version's input form and a case key; Run posts them and opens the run in the inspector. */
export function RunDialog({ name, version, onClose }: Props) {
  const live = useWorkflowVersion(name, version);
  const schema = live.data?.definition.input_schema;
  return (
    <Modal title={`Run ${name} ${version}`} onClose={onClose}>
      {schema ? (
        <RunForm name={name} schema={schema} onClose={onClose} />
      ) : (
        <p className="text-sm text-muted">{live.error ? live.error.message : 'Loading the live version…'}</p>
      )}
    </Modal>
  );
}

function RunForm({ name, schema, onClose }: { name: string; schema: JsonSchema; onClose: () => void }) {
  const form = useInputForm(schema);
  const [caseKey, setCaseKey] = useState(uiCaseKey);
  const { run } = useApplicationChange();
  const navigate = useNavigate();
  const submit = () => {
    form.mark(true);
    if (form.input === null || !caseKey.trim()) return;
    const body = { name, input: form.input, case_key: caseKey.trim() };
    run.mutate(body, { onSuccess: (started) => navigate('/runs/' + started.run_id) });
  };
  return (
    <form
      className="flex flex-col gap-4"
      onSubmit={(e) => {
        e.preventDefault();
        submit();
      }}
    >
      <InputForm form={form} title="Input" />
      <Field label="Case key" htmlFor="run-case-key" error={caseKey.trim() ? undefined : 'Required'}>
        <input
          id="run-case-key"
          className={`${INPUT_CLASS} font-mono`}
          value={caseKey}
          onChange={(e) => setCaseKey(e.target.value)}
        />
      </Field>
      <p className="text-xs leading-relaxed text-muted">
        A real run of the live version: it uses and writes this application&apos;s memory, and waits for
        feedback under this case key.
      </p>
      {run.error && <p className="text-sm text-danger">{run.error.message}</p>}
      <div className="flex justify-end gap-2">
        <Button onClick={onClose}>Cancel</Button>
        <Button variant="primary" type="submit" disabled={run.isPending}>
          Run
        </Button>
      </div>
    </form>
  );
}

import { Play } from 'lucide-react';
import { useState } from 'react';
import type { AgentDefinition } from '../../lib/contracts';
import { Button } from '../../ui';
import { InputForm } from './InputForm';
import { useInputForm } from './useInputForm';
import { RunOptions } from './RunOptions';

type Props = {
  definition: AgentDefinition;
  submit: (input: unknown, memory: string, caseKey: string) => void;
  disabled: boolean;
};

export function Inputs({ definition, submit, disabled }: Props) {
  const form = useInputForm(definition.input_schema);
  const [memory, mode] = useState('on');
  const [caseKey, setCaseKey] = useState('');
  return (
    <form
      className="space-y-5 rounded-2xl border border-line bg-surface p-5 shadow-sm"
      onSubmit={(e) => {
        e.preventDefault();
        form.mark(true);
        if (form.valid) submit(form.input, memory, caseKey.trim());
      }}
    >
      <InputForm form={form} title="Run inputs" />
      <RunOptions memory={memory} caseKey={caseKey} onMemory={mode} onCaseKey={setCaseKey} />
      <Button className="w-full py-3" variant="primary" type="submit" disabled={disabled}>
        <Play aria-hidden size={16} /> Run agent
      </Button>
      <p className="text-xs leading-relaxed text-muted">
        Playground runs are separate from application metrics.
      </p>
    </form>
  );
}

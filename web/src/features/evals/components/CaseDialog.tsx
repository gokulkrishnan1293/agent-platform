import { useState } from 'react';

import { Button, Field, INPUT_CLASS, JsonEditor, Modal } from '../../../ui';
import type { CaseBody } from '../api';

type Props = {
  title: string;
  initial: CaseBody;
  error?: string;
  busy: boolean;
  onSave: (body: CaseBody) => void;
  onClose: () => void;
};

/** Edit a case's input, expected output (a partial one is fine) and tags. */
export function CaseDialog({ title, initial, error, busy, onSave, onClose }: Props) {
  const [input, setInput] = useState(initial.input);
  const [expected, setExpected] = useState(initial.expected);
  const [tags, setTags] = useState(initial.tags.join(', '));
  const body = {
    input,
    expected,
    tags: tags
      .split(',')
      .map((t) => t.trim())
      .filter(Boolean),
  };
  const footer = (
    <>
      <Button onClick={onClose}>Cancel</Button>
      <Button variant="primary" disabled={busy} onClick={() => onSave(body)}>
        Save case
      </Button>
    </>
  );
  return (
    <Modal title={title} onClose={onClose} footer={footer}>
      <div className="flex flex-col gap-4">
        <Field label="Input" htmlFor="case-input" hint="Valid against the agent's input schema.">
          <JsonEditor
            id="case-input"
            value={input}
            rows={6}
            onChange={(v) => setInput(v as CaseBody['input'])}
          />
        </Field>
        <Field label="Expected output" htmlFor="case-expected" hint="Leave out what should not be scored.">
          <JsonEditor
            id="case-expected"
            value={expected}
            rows={8}
            onChange={(v) => setExpected(v as CaseBody['expected'])}
          />
        </Field>
        <Field label="Tags" htmlFor="case-tags" hint="Comma separated.">
          <input
            id="case-tags"
            className={INPUT_CLASS}
            value={tags}
            onChange={(e) => setTags(e.target.value)}
          />
        </Field>
        {error && <p className="text-sm text-danger">{error}</p>}
      </div>
    </Modal>
  );
}

import { useState } from 'react';
import { Button, Field, INPUT_CLASS, Modal } from '../../../ui';

type Props = {
  title: string;
  initial?: string;
  kinds?: boolean;
  error?: string;
  busy?: boolean;
  onSave: (text: string, kind: 'lesson' | 'fact') => void;
  onClose: () => void;
};

/** Write or edit the text of a lesson or fact. The server refuses text that looks like an identifier. */
export function TextDialog({ title, initial = '', kinds, error, busy, onSave, onClose }: Props) {
  const [text, setText] = useState(initial);
  const [kind, setKind] = useState<'lesson' | 'fact'>('lesson');
  const footer = (
    <>
      <Button onClick={onClose}>Cancel</Button>
      <Button variant="primary" disabled={!text.trim() || busy} onClick={() => onSave(text.trim(), kind)}>
        Save
      </Button>
    </>
  );
  return (
    <Modal title={title} onClose={onClose} footer={footer}>
      <div className="flex flex-col gap-4">
        {kinds && (
          <Field label="Kind" htmlFor="memory-kind">
            <select
              id="memory-kind"
              className={INPUT_CLASS}
              value={kind}
              onChange={(e) => setKind(e.target.value as 'lesson' | 'fact')}
            >
              <option value="lesson">Lesson: how to work</option>
              <option value="fact">Fact: something true about the domain</option>
            </select>
          </Field>
        )}
        <Field
          label="Text"
          htmlFor="memory-text"
          hint="Shown to the model as written. No patient identifiers or record text."
          error={error}
        >
          <textarea
            id="memory-text"
            rows={5}
            maxLength={1000}
            className={INPUT_CLASS}
            value={text}
            onChange={(e) => setText(e.target.value)}
          />
        </Field>
      </div>
    </Modal>
  );
}

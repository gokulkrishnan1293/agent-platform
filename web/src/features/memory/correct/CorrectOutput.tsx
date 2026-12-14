import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { Button, JsonEditor, Modal } from '../../../ui';
import { sendFeedback } from '../api';
import { CollectionEditor } from './CollectionEditor';
import { itemsAt, withItems } from './paths';

type Props = { runId: string; output: unknown; collections: Record<string, string>; onClose: () => void };

/** Correct a playground run's output and send it as feedback; the feedback job turns it into memory. */
export function CorrectOutput({ runId, output, collections, onClose }: Props) {
  const client = useQueryClient();
  const [value, setValue] = useState(output);
  const [json, setJson] = useState(!Object.keys(collections).length);
  const send = useMutation({
    mutationFn: () => sendFeedback(runId, value),
    onSuccess: async () => {
      await client.invalidateQueries({ queryKey: ['run-feedback', runId] });
      onClose();
    },
  });
  const footer = (
    <>
      <Button onClick={() => setJson(!json)}>{json ? 'Edit items' : 'Edit JSON'}</Button>
      <Button onClick={onClose}>Cancel</Button>
      <Button variant="primary" disabled={send.isPending} onClick={() => send.mutate()}>
        Send correction
      </Button>
    </>
  );
  return (
    <Modal title="Correct output" onClose={onClose} footer={footer}>
      <div className="flex flex-col gap-4">
        <p className="text-sm text-muted">
          Change what the agent got wrong. Each item becomes confirmed, corrected, extra or missed; repeated
          corrections become candidate lessons.
        </p>
        {json ? (
          <JsonEditor
            id="corrected-output"
            label="Corrected output"
            value={value}
            rows={14}
            onChange={setValue}
          />
        ) : (
          Object.entries(collections).map(([name, path]) => (
            <CollectionEditor
              key={name}
              name={name}
              items={itemsAt(value, path)}
              onChange={(items) => setValue(withItems(value, path, items))}
            />
          ))
        )}
        {send.isError && (
          <p role="alert" className="text-sm text-danger">
            {send.error.message}
          </p>
        )}
      </div>
    </Modal>
  );
}

import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';

import { Button, Field, INPUT_CLASS, Modal } from '../../../ui';
import { workflowChanges } from '../api';
import { useWorkflowActions } from '../hooks/useWorkflow';
import { WorkflowChangeList } from './WorkflowChangeList';

/** Publish the application's draft: changes against live, version number, note, and whether to make it live. */
export function WorkflowPublishDialog({ name, onClose }: { name: string; onClose: () => void }) {
  const changes = useQuery({
    queryKey: ['applications', name, 'changes'],
    queryFn: () => workflowChanges(name),
    gcTime: 0,
  });
  const { publish } = useWorkflowActions(name);
  const [version, setVersion] = useState<string>();
  const [note, setNote] = useState('');
  const [live, setLive] = useState(true);
  const [ungated, setUngated] = useState(false);
  const chosen = version ?? changes.data?.proposed_version ?? '';
  const blocked = !ungated || (changes.data?.blocking.length ?? 0) > 0 || !!changes.data?.same_as_live;
  const send = () =>
    publish.mutate(
      { version: chosen, note: note || undefined, ungated: true, make_live: live },
      { onSuccess: onClose },
    );
  const footer = (
    <>
      <Button onClick={onClose}>Cancel</Button>
      <Button variant="primary" disabled={!changes.data || blocked || publish.isPending} onClick={send}>
        Publish {chosen}
      </Button>
    </>
  );
  return (
    <Modal title={`Publish ${name}`} onClose={onClose} footer={footer}>
      {changes.isPending && <p className="text-sm text-muted">Checking the draft…</p>}
      {changes.isError && <p className="text-sm text-danger">{changes.error.message}</p>}
      {changes.data && (
        <div className="flex flex-col gap-4">
          <WorkflowChangeList changes={changes.data} />
          <div className="grid grid-cols-[8rem_1fr] gap-3">
            <Field
              label="Version"
              htmlFor="publish-version"
              hint={`Proposed ${changes.data.proposed_version}`}
            >
              <input
                id="publish-version"
                className={`${INPUT_CLASS} font-mono`}
                value={chosen}
                onChange={(e) => setVersion(e.target.value)}
              />
            </Field>
            <Field label="Note" htmlFor="publish-note">
              <input
                id="publish-note"
                className={INPUT_CLASS}
                placeholder="What changed and why"
                value={note}
                onChange={(e) => setNote(e.target.value)}
              />
            </Field>
          </div>
          <label className="flex items-center gap-2 text-sm">
            <input type="checkbox" checked={live} onChange={(e) => setLive(e.target.checked)} />
            Make it live now
          </label>
          <label className="flex items-center gap-2 text-sm">
            <input type="checkbox" checked={ungated} onChange={(e) => setUngated(e.target.checked)} />
            Publish without an eval gate (applications have none until slice 11)
          </label>
          {publish.isError && <p className="text-sm text-danger">{publish.error.message}</p>}
        </div>
      )}
    </Modal>
  );
}

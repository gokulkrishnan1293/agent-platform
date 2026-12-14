import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';

import { Button, Field, INPUT_CLASS, Modal } from '../../../ui';
import { getChanges, publishDraft } from '../../agents';
import { type GateCheck, GateStatus } from '../../evals';
import { ChangeSummary } from './ChangeSummary';

/** What changed since the last version, what blocks publishing, and the version number to confirm. */
export function PublishDialog({ name, onClose }: { name: string; onClose: () => void }) {
  const client = useQueryClient();
  const changes = useQuery({
    queryKey: ['agents', name, 'changes'],
    queryFn: () => getChanges(name),
    gcTime: 0,
  });
  const [version, setVersion] = useState<string>();
  const [note, setNote] = useState('');
  const [ungated, setUngated] = useState(false);
  const chosen = version ?? changes.data?.proposed_version ?? '';
  const publish = useMutation({
    mutationFn: () => publishDraft(name, chosen, note, ungated),
    onSuccess: () => {
      void client.invalidateQueries({ queryKey: ['agents'] });
      void client.invalidateQueries({ queryKey: ['tools'] });
      void client.invalidateQueries({ queryKey: ['skills'] });
      onClose();
    },
  });
  const gate = changes.data?.gate as GateCheck | undefined;
  const unconfirmed = gate !== undefined && !gate.configured && !ungated;
  const gateBlocks = gate?.configured === true && !gate.passed;
  const blocked =
    unconfirmed ||
    gateBlocks ||
    ((changes.data?.blocking.length ?? 0) > 0 && chosen === changes.data?.proposed_version);
  const footer = (
    <>
      <Button onClick={onClose}>Cancel</Button>
      <Button
        variant="primary"
        disabled={!changes.data || blocked || publish.isPending}
        onClick={() => publish.mutate()}
      >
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
          <ChangeSummary changes={changes.data} />
          {gate && <GateStatus gate={gate} />}
          {gate && !gate.configured && (
            <label className="flex items-center gap-2 text-sm">
              <input type="checkbox" checked={ungated} onChange={(e) => setUngated(e.target.checked)} />
              Publish without an eval gate (recorded on the version)
            </label>
          )}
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
          {publish.isError && <p className="text-sm text-danger">{publish.error.message}</p>}
        </div>
      )}
    </Modal>
  );
}

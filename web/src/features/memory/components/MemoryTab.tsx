import { useState } from 'react';
import { Button, INPUT_CLASS, Modal, Panel } from '../../../ui';
import { useMemoryChange, useMemoryList } from '../hooks/useMemory';
import { MemoryList } from './MemoryList';
import { TextDialog } from './TextDialog';

const KINDS = ['', 'lesson', 'fact', 'correction', 'episode'];
const STATUSES = ['', 'candidate', 'active', 'addressed', 'retired'];

/** The agent's playground memory: browse by kind and status, write lessons, reset. */
export function MemoryTab({ agent }: { agent: string }) {
  const [kind, setKind] = useState('');
  const [status, setStatus] = useState('');
  const [writing, setWriting] = useState(false);
  const [resetting, setResetting] = useState(false);
  const list = useMemoryList(agent, { kind, status });
  const { write, reset } = useMemoryChange(agent);
  return (
    <Panel>
      <div className="mb-4 flex flex-wrap items-end gap-3">
        <div className="mr-auto">
          <h3 className="font-semibold">Playground memory</h3>
          <p className="text-xs text-muted">Shared by everyone testing {agent}; spans versions.</p>
        </div>
        <Choice label="Kind" value={kind} options={KINDS} onChange={setKind} />
        <Choice label="Status" value={status} options={STATUSES} onChange={setStatus} />
        <Button variant="primary" onClick={() => setWriting(true)}>
          Write lesson
        </Button>
        <Button onClick={() => setResetting(true)}>Reset</Button>
      </div>
      {list.error && <p role="alert">{list.error.message}</p>}
      {list.isLoading && <p role="status">Loading memory…</p>}
      {list.data && (
        <MemoryList
          agent={agent}
          items={list.data}
          empty="No memory yet. Run the agent in the playground with memory on, then correct its output."
        />
      )}
      {writing && (
        <TextDialog
          title="Write a lesson or fact"
          kinds
          busy={write.isPending}
          error={write.error?.message}
          onClose={() => setWriting(false)}
          onSave={(text, k) => write.mutate({ kind: k, text }, { onSuccess: () => setWriting(false) })}
        />
      )}
      {resetting && (
        <Modal
          title="Reset playground memory?"
          onClose={() => setResetting(false)}
          footer={
            <>
              <Button onClick={() => setResetting(false)}>Cancel</Button>
              <Button
                variant="primary"
                disabled={reset.isPending}
                onClick={() => reset.mutate(undefined, { onSuccess: () => setResetting(false) })}
              >
                Delete all items
              </Button>
            </>
          }
        >
          <p className="text-sm">
            Deletes every memory item of {agent}&apos;s playground. Runs and their feedback stay.
          </p>
        </Modal>
      )}
    </Panel>
  );
}

type ChoiceProps = { label: string; value: string; options: string[]; onChange: (value: string) => void };

function Choice({ label, value, options, onChange }: ChoiceProps) {
  return (
    <label className="space-y-1 text-xs text-muted">
      {label}
      <select className={INPUT_CLASS} value={value} onChange={(e) => onChange(e.target.value)}>
        {options.map((o) => (
          <option key={o} value={o}>
            {o || 'all'}
          </option>
        ))}
      </select>
    </label>
  );
}

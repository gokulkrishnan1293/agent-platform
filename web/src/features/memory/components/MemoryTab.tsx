import { useState } from 'react';
import { Button, Panel } from '../../../ui';
import { useMemoryChange, useMemoryList } from '../hooks/useMemory';
import { Choice } from './Choice';
import { MemoryList } from './MemoryList';
import { ResetDialog } from './ResetDialog';
import { TextDialog } from './TextDialog';

const KINDS = ['', 'lesson', 'fact', 'correction', 'episode'];
const STATUSES = ['', 'candidate', 'active', 'addressed', 'retired', 'expired'];
const AUTHORS = ['', 'agent', 'person', 'promotion_job', 'feedback_job', 'write_episode'];
const WRITERS = {
  '': 'anyone',
  promotion_job: 'promotion',
  feedback_job: 'feedback',
  write_episode: 'episode',
};

type Props = {
  agent: string;
  /** Show this application's memory of the agent instead of the playground's. */
  application?: string;
  /** Applications the reader may switch to; the selector shows when there are any. */
  choices?: string[];
};

/** One memory scope of an agent: browse by kind and status, write lessons; the playground can be reset. */
export function MemoryTab({ agent, application, choices = [] }: Props) {
  const [chosen, setChosen] = useState(application ?? '');
  const [kind, setKind] = useState('');
  const [status, setStatus] = useState('');
  const [author, setAuthor] = useState('');
  const [writing, setWriting] = useState(false);
  const [resetting, setResetting] = useState(false);
  const scope = { agent, application: chosen || undefined };
  const list = useMemoryList(scope, { kind, status, written_by: author });
  const { write } = useMemoryChange(scope);
  return (
    <Panel>
      <div className="mb-4 flex flex-wrap items-end gap-3">
        <div className="mr-auto">
          <h3 className="font-semibold">{chosen ? `Memory in ${chosen}` : 'Playground memory'}</h3>
          <p className="text-xs text-muted">
            {chosen
              ? `Written by ${agent}'s runs and feedback in ${chosen} only; kept across pinned versions.`
              : `Shared by everyone testing ${agent}; spans versions.`}
          </p>
        </div>
        {choices.length > 0 && (
          <Choice
            label="Scope"
            value={chosen}
            options={['', ...choices]}
            names={{ '': 'playground' }}
            onChange={setChosen}
          />
        )}
        <Choice label="Kind" value={kind} options={KINDS} onChange={setKind} />
        <Choice label="Status" value={status} options={STATUSES} onChange={setStatus} />
        <Choice label="Written by" value={author} options={AUTHORS} names={WRITERS} onChange={setAuthor} />
        <Button variant="primary" onClick={() => setWriting(true)}>
          Write lesson
        </Button>
        {!chosen && <Button onClick={() => setResetting(true)}>Reset</Button>}
      </div>
      {list.error && <p role="alert">{list.error.message}</p>}
      {list.isLoading && <p role="status">Loading memory…</p>}
      {list.data && (
        <MemoryList
          scope={scope}
          items={list.data}
          empty={
            chosen
              ? `No memory yet. It fills from ${chosen}'s runs and the final answers it sends back.`
              : 'No memory yet. Run the agent in the playground with memory on, then correct its output.'
          }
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
      {resetting && <ResetDialog agent={agent} onClose={() => setResetting(false)} />}
    </Panel>
  );
}

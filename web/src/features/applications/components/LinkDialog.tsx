import { useState } from 'react';
import { Button, Field, INPUT_CLASS, Modal } from '../../../ui';
import { useAgent, useAgents, useAgentVersion } from '../../agents';
import { useApplicationChange } from '../hooks/useApplications';
import type { FeedbackPolicy, LinkedAgent } from '../types';
import { ErrorList } from './ErrorList';
import { PolicyField } from './PolicyField';

type Props = { application: string; current?: LinkedAgent; onClose: () => void };

/** Link an agent (its memory here starts empty) or re-pin it; memory stays across versions. */
export function LinkDialog({ application, current, onClose }: Props) {
  const agents = useAgents();
  const [agent, setAgent] = useState(current?.agent ?? '');
  const detail = useAgent(agent);
  const published = (detail.data?.published ?? []).filter((v) => v.status === 'published');
  const [version, setVersion] = useState(current?.pinned_version ?? '');
  const chosen = version || published[0]?.version || '';
  const definition = useAgentVersion(agent, chosen || null).data?.definition;
  const [memory, setMemory] = useState(current?.memory_mode ?? 'on');
  const [policy, setPolicy] = useState<FeedbackPolicy | null>(current?.feedback_policy ?? null);
  const { link } = useApplicationChange();
  const save = () =>
    link.mutate(
      { name: application, agent, body: { version: chosen, memory_mode: memory, feedback_policy: policy } },
      { onSuccess: onClose },
    );
  const footer = (
    <>
      <Button onClick={onClose}>Cancel</Button>
      <Button variant="primary" disabled={!agent || !chosen || link.isPending} onClick={save}>
        {current ? 'Save' : 'Link agent'}
      </Button>
    </>
  );
  return (
    <Modal title={current ? `Re-pin ${current.agent}` : 'Link an agent'} onClose={onClose} footer={footer}>
      <div className="flex flex-col gap-4">
        <Field label="Agent" htmlFor="link-agent">
          <select
            id="link-agent"
            className={INPUT_CLASS}
            value={agent}
            disabled={!!current}
            onChange={(e) => {
              setAgent(e.target.value);
              setVersion('');
            }}
          >
            <option value="">Choose a published agent</option>
            {(agents.data ?? [])
              .filter((a) => a.latest_version)
              .map((a) => (
                <option key={a.name}>{a.name}</option>
              ))}
          </select>
        </Field>
        <Field
          label="Pinned version"
          htmlFor="link-version"
          hint="Upgrading keeps this application's memory."
        >
          <select
            id="link-version"
            className={INPUT_CLASS}
            value={chosen}
            onChange={(e) => setVersion(e.target.value)}
          >
            {published.map((v) => (
              <option key={v.version}>{v.version}</option>
            ))}
          </select>
        </Field>
        <Field label="Memory" htmlFor="link-memory">
          <select
            id="link-memory"
            className={INPUT_CLASS}
            value={memory}
            onChange={(e) => setMemory(e.target.value as 'on' | 'off')}
          >
            <option value="on">on: runs read and write this application&apos;s memory</option>
            <option value="off">off: runs neither read nor write memory</option>
          </select>
        </Field>
        <PolicyField policy={policy} definition={definition} onChange={setPolicy} />
        {link.error && <ErrorList error={link.error} />}
      </div>
    </Modal>
  );
}

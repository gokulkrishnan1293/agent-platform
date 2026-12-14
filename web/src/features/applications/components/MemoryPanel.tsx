import { useState } from 'react';
import { INPUT_CLASS, Panel } from '../../../ui';
import { MemoryTab } from '../../memory';
import type { Application } from '../types';

/** The application's memory of one linked agent at a time, candidates included. */
export function MemoryPanel({ application }: { application: Application }) {
  const names = application.agents.map((a) => a.agent);
  const [agent, setAgent] = useState(names[0] ?? '');
  if (!names.length) {
    return (
      <Panel>
        <p className="text-sm text-muted">Link an agent first; its memory here starts empty.</p>
      </Panel>
    );
  }
  const shown = names.includes(agent) ? agent : (names[0] ?? '');
  return (
    <div className="flex flex-col gap-3">
      <label className="flex max-w-xs flex-col gap-1 text-xs text-muted">
        Agent
        <select className={INPUT_CLASS} value={shown} onChange={(e) => setAgent(e.target.value)}>
          {names.map((n) => (
            <option key={n}>{n}</option>
          ))}
        </select>
      </label>
      <MemoryTab key={shown} agent={shown} application={application.name} />
    </div>
  );
}

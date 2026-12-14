import { useState } from 'react';
import { useNavigate } from 'react-router-dom';

import { INPUT_CLASS, Modal } from '../../ui';
import { useJumpTargets } from './useJumpTargets';

/** The command palette (⌘K): type to find an agent, application, tool or run, or an action; Enter opens the
 *  first match, and every match is a button. */
export function JumpTo({ onClose }: { onClose: () => void }) {
  const [query, setQuery] = useState('');
  const targets = useJumpTargets(query);
  const navigate = useNavigate();
  const open = (to: string) => {
    onClose();
    navigate(to);
  };
  return (
    <Modal title="Jump to" onClose={onClose}>
      <input
        autoFocus
        aria-label="Search agents, applications, tools, runs and actions"
        placeholder="Agent, application, tool, run id or action…"
        className={INPUT_CLASS}
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        onKeyDown={(e) => e.key === 'Enter' && targets[0] && open(targets[0].to)}
      />
      <ul aria-label="Matches" className="mt-3 flex flex-col">
        {targets.map((target) => (
          <li key={target.key}>
            <button
              type="button"
              onClick={() => open(target.to)}
              className="flex w-full items-center gap-3 rounded-lg px-3 py-2 text-left hover:bg-soft"
            >
              <span className="w-24 shrink-0 text-xs text-muted">{target.kind}</span>
              <span className="truncate font-mono text-sm">{target.label}</span>
            </button>
          </li>
        ))}
        {!targets.length && <li className="px-3 py-2 text-sm text-muted">Nothing matches.</li>}
      </ul>
    </Modal>
  );
}

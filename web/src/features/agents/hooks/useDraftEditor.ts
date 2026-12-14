import { useQueryClient } from '@tanstack/react-query';

import type { AgentDefinition } from '../../../lib/contracts';
import { getDraft, saveDraft } from '../api';
import { useAutosaveDraft } from './useAutosaveDraft';

export type { SaveState } from './useAutosaveDraft';

/** The agent's draft being edited: local definition, autosaved after a pause; every save re-validates. */
export function useDraftEditor(name: string) {
  const client = useQueryClient();
  return useAutosaveDraft<AgentDefinition>({
    queryKey: ['agents', name, 'draft'],
    load: () => getDraft(name),
    save: (next) => saveDraft(name, next),
    onSaved: () => {
      void client.invalidateQueries({ queryKey: ['agents'], exact: true });
      void client.invalidateQueries({ queryKey: ['agents', name, 'gate'] });
    },
  });
}

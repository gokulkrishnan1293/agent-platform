import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useCallback, useEffect, useRef, useState } from 'react';

import type { AgentDefinition } from '../../../lib/contracts';
import { getDraft, saveDraft } from '../api';
import type { Validation } from '../types';

const SAVE_DELAY_MS = 600;
export type SaveState = 'saved' | 'unsaved' | 'saving' | 'failed';

/** The draft being edited: local definition, autosaved after a pause; every save re-validates. */
export function useDraftEditor(name: string) {
  const client = useQueryClient();
  const draft = useQuery({ queryKey: ['agents', name, 'draft'], queryFn: () => getDraft(name) });
  const [definition, setLocal] = useState<AgentDefinition>();
  const [validation, setValidation] = useState<Validation>();
  const [state, setState] = useState<SaveState>('saved');
  const stateRef = useRef<SaveState>('saved');
  const mark = useCallback((next: SaveState) => {
    stateRef.current = next;
    setState(next);
  }, []);
  const timer = useRef<ReturnType<typeof setTimeout>>(undefined);
  const latest = useRef<AgentDefinition>(undefined);
  const save = useMutation({
    mutationFn: (next: AgentDefinition) => saveDraft(name, next),
    onSuccess: (saved) => {
      setValidation(saved.validation);
      if (stateRef.current === 'saving') mark('saved');
      client.setQueryData(['agents', name, 'draft'], saved);
      void client.invalidateQueries({ queryKey: ['agents'], exact: true });
      void client.invalidateQueries({ queryKey: ['agents', name, 'gate'] });
    },
    onError: () => mark('failed'),
  });

  useEffect(() => {
    if (!draft.data) return;
    if (!latest.current) {
      latest.current = draft.data.definition;
      setLocal(draft.data.definition);
    }
    // A refetch re-validates against the registry (e.g. a skill was just published): take its problems
    // when nothing local is waiting to be saved.
    if (stateRef.current === 'saved') setValidation(draft.data.validation);
  }, [draft.data]);
  useEffect(() => () => clearTimeout(timer.current), []);

  const { mutate } = save;
  const update = useCallback(
    (change: (current: AgentDefinition) => AgentDefinition) => {
      if (!latest.current) return;
      const next = change(latest.current);
      latest.current = next;
      setLocal(next);
      mark('unsaved');
      clearTimeout(timer.current);
      timer.current = setTimeout(() => {
        mark('saving');
        mutate(next);
      }, SAVE_DELAY_MS);
    },
    [mutate, mark],
  );
  /** Forget local edits and take the server's draft (after "new draft from version"). */
  const reload = useCallback(
    (fresh: AgentDefinition, freshValidation: Validation) => {
      clearTimeout(timer.current);
      latest.current = fresh;
      setLocal(fresh);
      setValidation(freshValidation);
      mark('saved');
    },
    [mark],
  );

  return { draft, definition, validation, state, update, reload };
}

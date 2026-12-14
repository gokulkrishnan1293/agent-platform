import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useCallback, useEffect, useRef, useState } from 'react';

import type { Validation } from '../types';

const SAVE_DELAY_MS = 600;
export type SaveState = 'saved' | 'unsaved' | 'saving' | 'failed';
type Saved<D> = { definition: D; validation: Validation };

type Options<D> = {
  queryKey: readonly unknown[];
  load: () => Promise<Saved<D>>;
  save: (definition: D) => Promise<Saved<D>>;
  onSaved?: () => void;
};

/** A draft being edited (an agent's or an application's): local, autosaved after a pause, re-validated. */
export function useAutosaveDraft<D>({ queryKey, load, save, onSaved }: Options<D>) {
  const client = useQueryClient();
  const draft = useQuery({ queryKey, queryFn: load });
  const [definition, setLocal] = useState<D>();
  const [validation, setValidation] = useState<Validation>();
  const [state, setState] = useState<SaveState>('saved');
  const stateRef = useRef<SaveState>('saved');
  const mark = useCallback((next: SaveState) => {
    stateRef.current = next;
    setState(next);
  }, []);
  const timer = useRef<ReturnType<typeof setTimeout>>(undefined);
  const latest = useRef<D>(undefined);
  const saving = useMutation({
    mutationFn: save,
    onSuccess: (saved) => {
      setValidation(saved.validation);
      if (stateRef.current === 'saving') mark('saved');
      client.setQueryData(queryKey, saved);
      onSaved?.();
    },
    onError: () => mark('failed'),
  });

  useEffect(() => {
    if (!draft.data) return;
    if (!latest.current) {
      latest.current = draft.data.definition;
      setLocal(draft.data.definition);
    }
    // A refetch re-validates against the registry: take its problems when nothing local waits to be saved.
    if (stateRef.current === 'saved') setValidation(draft.data.validation);
  }, [draft.data]);
  useEffect(() => () => clearTimeout(timer.current), []);

  const { mutate } = saving;
  const update = useCallback(
    (change: (current: D) => D) => {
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
    (fresh: D, freshValidation: Validation) => {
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

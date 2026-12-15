import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  editMemory,
  listMemory,
  resetMemory,
  reviewMemory,
  writeMemory,
  type MemoryFilters,
  type MemoryScope,
  type ReviewAction,
} from '../api';

const key = ({ agent, application }: MemoryScope) => ['memory', agent, application ?? 'playground'];

export function useMemoryList(scope: MemoryScope, filters: MemoryFilters = {}) {
  return useQuery({ queryKey: [...key(scope), filters], queryFn: () => listMemory(scope, filters) });
}

/** Every change to an agent's memory refreshes its lists, the agents grid and the applications (review counts). */
export function useMemoryChange(scope: MemoryScope) {
  const client = useQueryClient();
  const refresh = () =>
    Promise.all(
      [['memory', scope.agent], ['agents'], ['applications']].map((queryKey) =>
        client.invalidateQueries({ queryKey }),
      ),
    );
  const review = useMutation({
    mutationFn: ({ id, action }: { id: string; action: ReviewAction }) => reviewMemory(id, action),
    onSuccess: refresh,
  });
  const edit = useMutation({
    mutationFn: ({ id, text }: { id: string; text: string }) => editMemory(id, text),
    onSuccess: refresh,
  });
  const write = useMutation({
    mutationFn: ({ kind, text }: { kind: 'lesson' | 'fact'; text: string }) => writeMemory(scope, kind, text),
    onSuccess: refresh,
  });
  const reset = useMutation({ mutationFn: () => resetMemory(scope.agent), onSuccess: refresh });
  return { review, edit, write, reset };
}

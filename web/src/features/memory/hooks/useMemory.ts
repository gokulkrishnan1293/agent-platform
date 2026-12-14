import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { editMemory, listMemory, resetMemory, reviewMemory, writeMemory, type ReviewAction } from '../api';

const key = (agent: string) => ['memory', agent];

export function useMemoryList(agent: string, filters: { kind?: string; status?: string } = {}) {
  return useQuery({ queryKey: [...key(agent), filters], queryFn: () => listMemory(agent, filters) });
}

/** Every change to an agent's memory refreshes its lists and the agents grid (the review count). */
export function useMemoryChange(agent: string) {
  const client = useQueryClient();
  const refresh = () =>
    Promise.all([
      client.invalidateQueries({ queryKey: key(agent) }),
      client.invalidateQueries({ queryKey: ['agents'] }),
    ]);
  const review = useMutation({
    mutationFn: ({ id, action }: { id: string; action: ReviewAction }) => reviewMemory(id, action),
    onSuccess: refresh,
  });
  const edit = useMutation({
    mutationFn: ({ id, text }: { id: string; text: string }) => editMemory(id, text),
    onSuccess: refresh,
  });
  const write = useMutation({
    mutationFn: ({ kind, text }: { kind: 'lesson' | 'fact'; text: string }) => writeMemory(agent, kind, text),
    onSuccess: refresh,
  });
  const reset = useMutation({ mutationFn: () => resetMemory(agent), onSuccess: refresh });
  return { review, edit, write, reset };
}

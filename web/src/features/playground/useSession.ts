import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import type { AgentDefinition } from '../../lib/contracts';
import { start, end, enqueue, type Session } from './api';
import { listRuns, live } from '../runs';
export function useSession(definition: AgentDefinition) {
  const client = useQueryClient();
  const agent = definition.name;
  const key = ['active-session', agent];
  const { data: session } = useQuery<Session | null>({
    queryKey: key,
    queryFn: () => null,
    initialData: null,
    staleTime: Infinity,
    gcTime: Infinity,
  });
  const runs = useQuery({
    queryKey: ['runs', 'session', session?.id],
    queryFn: () => listRuns('session_id=' + session?.id),
    enabled: !!session,
    refetchInterval: (q) => (q.state.data?.some(live) ? 3000 : false),
  });
  const create = async () => {
    const next = await start(agent);
    client.setQueryData(key, next);
    return next;
  };
  const action = useMutation({
    mutationFn: async (command: 'new' | 'end' | { memory: string; input: unknown; caseKey: string }) => {
      if (typeof command === 'string') {
        if (session) await end(session);
        client.setQueryData(key, null);
        if (command === 'new') await create();
        return;
      }
      const active = session ?? (await create());
      await enqueue(active, definition.version, command.memory, command.input, command.caseKey);
      await client.invalidateQueries({ queryKey: ['runs', 'session', active.id] });
    },
  });
  return { session, agent, runs, action };
}

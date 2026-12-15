import { useQuery, useQueryClient } from '@tanstack/react-query';
import { useEffect, useState } from 'react';
import { getRun, runPath, live, type TraceEvent } from './api';
import { addDelta, settle, type Delta, type LiveCall } from './liveDeltas';

const kinds = [
  'run_started',
  'step_started',
  'tool_call',
  'model_call',
  'log',
  'validation',
  'memory_read',
  'memory_write',
  'error',
  'step_finished',
  'run_finished',
];

export function useTrace(id: string, stream = true) {
  const client = useQueryClient();
  const run = useQuery({
    queryKey: ['run', id],
    queryFn: () => getRun(id),
    refetchInterval: (q) => (q.state.data && live(q.state.data) ? 3000 : false),
  });
  const [events, setEvents] = useState<TraceEvent[]>([]);
  const [calls, setCalls] = useState<LiveCall[]>([]);
  const [offline, setOffline] = useState(false);
  const exists = !!run.data && stream;
  useEffect(() => {
    if (!exists) return;
    const source = new EventSource('/api' + runPath(id) + '/events');
    const receive = (msg: Event) => {
      if (!(msg instanceof MessageEvent)) return;
      const next = JSON.parse(String(msg.data)) as TraceEvent;
      setEvents((prev) => (next.seq <= (prev.at(-1)?.seq ?? 0) ? prev : [...prev, next]));
      setCalls((prev) => settle(prev, next));
      if (next.kind === 'run_started') void client.invalidateQueries({ queryKey: ['run', id] });
    };
    kinds.forEach((k) => source.addEventListener(k, receive));
    source.addEventListener('delta', (msg) => {
      if (msg instanceof MessageEvent)
        setCalls((prev) => addDelta(prev, JSON.parse(String(msg.data)) as Delta));
    });
    source.onopen = () => setOffline(false);
    source.onerror = (event) => {
      if (!(event instanceof MessageEvent)) setOffline(true);
    };
    source.addEventListener('done', () => {
      source.close();
      setCalls([]);
      void client.invalidateQueries({ queryKey: ['run', id] });
      void client.invalidateQueries({ queryKey: ['agents'], exact: true });
      void client.invalidateQueries({ queryKey: ['runs'] });
    });
    return () => source.close();
  }, [client, id, exists]);
  return { run: run.data, error: run.error, events, offline, calls };
}

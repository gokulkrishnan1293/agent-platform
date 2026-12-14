import { useQuery } from '@tanstack/react-query';
import { runFeedback } from '../api';

/** A run's item collections and newest feedback, polled while the feedback job has not processed it. */
export function useRunFeedback(runId: string, enabled = true) {
  return useQuery({
    queryKey: ['run-feedback', runId],
    queryFn: () => runFeedback(runId),
    enabled,
    refetchInterval: (q) => (q.state.data?.feedback?.status === 'queued' ? 1500 : false),
  });
}

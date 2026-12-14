import { useQuery } from '@tanstack/react-query';
import { listRuns } from './api';

export function useWorkspaceRuns(enabled: boolean, mode?: 'application') {
  const scope = mode ? '&mode=' + mode : '';
  const runningFilter = 'status=running' + scope;
  const recentFilter = 'limit=20' + scope;
  const running = useQuery({
    queryKey: ['runs', runningFilter],
    queryFn: () => listRuns(runningFilter),
    enabled,
    refetchInterval: 5000,
  });
  const active = running.data?.filter((r) => r.agent) ?? [];
  const recent = useQuery({
    queryKey: ['runs', recentFilter],
    queryFn: () => listRuns(recentFilter),
    enabled: enabled && running.isSuccess && !active.length,
    refetchInterval: 10000,
  });
  const featured = enabled ? (active[0] ?? recent.data?.find((r) => r.agent)) : undefined;
  const error = running.error ?? (!active.length ? recent.error : null);
  return { active, featured, empty: recent.isSuccess && !featured, error };
}

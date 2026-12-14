import { Pill } from '../../../ui';
import type { ToolStatus } from '../api';

/** Status from the tools table, with `degraded` (high error rate in the last hour) taking precedence. */
export function ToolStatusPill({ status, degraded = false }: { status: ToolStatus; degraded?: boolean }) {
  if (status === 'missing') return <Pill tone="bad">missing</Pill>;
  if (degraded) return <Pill tone="warn">degraded</Pill>;
  if (status === 'deprecated') return <Pill tone="neutral">deprecated</Pill>;
  return <Pill tone="good">active</Pill>;
}

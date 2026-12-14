import type { Run } from '../api';

/** A workflow run: an application run of the workflow itself, not of one of its steps' agents. */
export const isWorkflow = (run: Run) => run.mode === 'application' && !run.agent && !run.tool;

/** What ran, in words: the agent or tool and its version, or the workflow and its application version. */
export function whatRan(run: Run): string {
  if (run.agent) return `${run.agent} · ${run.agent_version ?? ''}`;
  if (run.tool) return `${run.tool.name} · ${run.tool.version}`;
  return `Workflow · ${run.application_version ?? ''}`;
}

/** The runs in groups by the day they were queued, newest first as the API returns them. */
export function byDay(rows: Run[], day: (iso: string) => string): [string, Run[]][] {
  const groups = new Map<string, Run[]>();
  for (const run of rows) {
    const key = day(run.queued_at);
    groups.set(key, [...(groups.get(key) ?? []), run]);
  }
  return [...groups];
}

import { ActivityTile, ActivityTiles } from '../../../ui';
import { RunTile, type Run } from '../../runs';
import type { AgentSummary } from '../types';

type Props = { agents: AgentSummary[]; featured?: Run; noRuns: boolean };

const plural = (n: number, word: string) => `${n} ${word}${n === 1 ? '' : 's'}`;

/** The Agents page's tiles: the running or last run, a draft with problems, lessons waiting for review; with
 *  no run yet, a shortcut to test (or finish) the first agent. */
export function AgentActivity({ agents, featured, noRuns }: Props) {
  const broken = agents.find((a) => a.draft_errors > 0);
  const reviewing = agents.filter((a) => a.to_review);
  const lessons = reviewing.reduce((n, a) => n + (a.to_review ?? 0), 0);
  const first = agents[0];
  const ready = first && (first.latest_version || (!first.draft_errors && first.steps > 0));
  return (
    <ActivityTiles>
      {featured && <RunTile key={featured.id} summary={featured} />}
      {noRuns && first && (
        <ActivityTile
          to={`/agents/${first.name}${ready ? '?tab=playground' : ''}`}
          label="Try it"
          title={`${first.name}@${first.latest_version ?? 'draft'}`}
          detail={ready ? 'Try a playground run →' : 'Finish setting up in the builder →'}
        />
      )}
      {broken && (
        <ActivityTile
          to={'/agents/' + broken.name}
          label="Needs attention"
          tone="attention"
          title={broken.name + '@draft'}
          detail={`${plural(broken.draft_errors, 'problem')} in draft · fix in builder →`}
        />
      )}
      {reviewing[0] && (
        <ActivityTile
          to={`/agents/${reviewing[0].name}?tab=memory`}
          label="To review"
          tone="memory"
          title={reviewing.length === 1 ? reviewing[0].name : plural(reviewing.length, 'agent')}
          detail={`${plural(lessons, 'candidate lesson')} waiting →`}
        />
      )}
    </ActivityTiles>
  );
}

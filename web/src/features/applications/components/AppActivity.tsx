import { ActivityTile, ActivityTiles } from '../../../ui';
import { RunTile, useWorkspaceRuns } from '../../runs';
import type { Application } from '../types';

/** The Applications page's tiles: the running (or last) application run, a draft with problems or ahead of
 *  the live version, and lessons waiting for review in an application's memory. */
export function AppActivity({ applications }: { applications: Application[] }) {
  const { featured } = useWorkspaceRuns(applications.length > 0, 'application');
  const broken = applications.find((a) => (a.draft?.errors ?? 0) > 0);
  const ahead = applications.find((a) => a.live_version && a.draft?.unpublished_changes && !a.draft.errors);
  const review = applications
    .map((a) => ({ name: a.name, count: a.agents.reduce((n, l) => n + l.to_review, 0) }))
    .filter((a) => a.count > 0);
  const lessons = review.reduce((n, a) => n + a.count, 0);
  return (
    <ActivityTiles>
      {featured && <RunTile key={featured.id} summary={featured} />}
      {broken && (
        <ActivityTile
          to={'/applications/' + broken.name}
          label="Needs attention"
          tone="attention"
          title={broken.name + ' · draft'}
          detail={`${broken.draft?.errors} problem${broken.draft?.errors === 1 ? '' : 's'} · fix in Build →`}
        />
      )}
      {ahead && (
        <ActivityTile
          to={'/applications/' + ahead.name}
          label="Draft ahead of live"
          tone="draft"
          title={`${ahead.name} · live ${ahead.live_version}`}
          detail="Changes not published · review →"
        />
      )}
      {review[0] && (
        <ActivityTile
          to={`/applications/${review[0].name}?tab=memory`}
          label="To review"
          tone="memory"
          title={review.length === 1 ? review[0].name : `${review.length} applications`}
          detail={`${lessons} candidate lesson${lessons === 1 ? '' : 's'} waiting →`}
        />
      )}
    </ActivityTiles>
  );
}

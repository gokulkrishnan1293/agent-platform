import { useSearchParams } from 'react-router-dom';

import { ListPage, Panel } from '../../../ui';
import { useTools } from '../hooks/useTools';
import { ToolDrawer } from './ToolDrawer';
import { filterTools, type ToolFilter } from './toolFilter';
import { ToolFilters } from './ToolFilters';
import { ToolsTable } from './ToolsTable';

/** The Tools catalog: every tool synced from code, filtered by status, tag and search. `?tool=<name>` opens its
 *  drawer. */
export function ToolsPage() {
  const tools = useTools();
  const [params, setParams] = useSearchParams();
  const change = (key: string, value: string) => {
    const next = new URLSearchParams(params);
    if (value) next.set(key, value);
    else next.delete(key);
    setParams(next, { replace: true });
  };
  const filter: ToolFilter = {
    q: params.get('q') ?? '',
    status: params.get('status') ?? '',
    tag: params.get('tag') ?? '',
  };
  const open = params.get('tool');
  const all = tools.data ?? [];
  const shown = filterTools(all, filter);
  return (
    <ListPage eyebrow="Build" title="Tools">
      {all.length > 0 && <ToolFilters tools={all} filter={filter} change={change} />}
      {tools.isPending && <p className="text-sm text-muted">Loading tools…</p>}
      {tools.isError && <p className="text-sm text-danger">Couldn't load tools: {tools.error.message}</p>}
      {tools.data?.length === 0 && (
        <Panel>
          <p className="text-sm text-muted">No tools synced yet. Tools register when the API starts.</p>
        </Panel>
      )}
      {all.length > 0 && shown.length === 0 && (
        <Panel>
          <p className="text-sm text-muted">No tools match these filters.</p>
        </Panel>
      )}
      {shown.length > 0 && (
        <div className="overflow-x-auto rounded-2xl border border-line bg-surface shadow-sm">
          <ToolsTable tools={shown} onOpen={(name) => change('tool', name)} />
        </div>
      )}
      {open && <ToolDrawer name={open} onClose={() => change('tool', '')} />}
    </ListPage>
  );
}

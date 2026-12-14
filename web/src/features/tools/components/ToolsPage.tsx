import { useCallback } from 'react';
import { useSearchParams } from 'react-router-dom';

import { Panel } from '../../../ui';
import { useTools } from '../hooks/useTools';
import { ToolDrawer } from './ToolDrawer';
import { ToolsTable } from './ToolsTable';

/** The Tools catalog: every tool synced from code. `?tool=<name>` opens its drawer. */
export function ToolsPage() {
  const tools = useTools();
  const [params, setParams] = useSearchParams();
  const open = params.get('tool');
  const close = useCallback(() => setParams({}), [setParams]);
  return (
    <Panel>
      {tools.isPending && <p className="text-sm text-muted">Loading tools…</p>}
      {tools.isError && <p className="text-sm text-danger">Couldn't load tools: {tools.error.message}</p>}
      {tools.data?.length === 0 && (
        <p className="text-sm text-muted">No tools synced yet. Tools register when the API starts.</p>
      )}
      {tools.data && tools.data.length > 0 && (
        <ToolsTable tools={tools.data} onOpen={(name) => setParams({ tool: name })} />
      )}
      {open && <ToolDrawer name={open} onClose={close} />}
    </Panel>
  );
}

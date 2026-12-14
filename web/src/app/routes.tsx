import { Navigate, type RouteObject } from 'react-router-dom';

import { AgentsPage } from '../features/agents';
import { ApplicationPage, ApplicationsPage } from '../features/applications';
import { Inspector, RunsPage } from '../features/runs';
import { ToolsPage } from '../features/tools';
import { BuilderRoute } from './BuilderRoute';
import { Shell } from './shell/Shell';

/** One route per area and per object (docs/10-ui.md#shell). `/applications?app=<name>` (the old form)
 *  redirects to `/applications/<name>` inside ApplicationsPage. */
export const routes: RouteObject[] = [
  {
    element: <Shell />,
    children: [
      { index: true, element: <Navigate to="/agents" replace /> },
      { path: 'agents', element: <AgentsPage /> },
      { path: 'agents/:name', element: <BuilderRoute /> },
      { path: 'tools', element: <ToolsPage /> },
      { path: 'applications', element: <ApplicationsPage /> },
      { path: 'applications/:name', element: <ApplicationPage /> },
      { path: 'runs', element: <RunsPage /> },
      { path: 'runs/:id', element: <Inspector /> },
    ],
  },
];

import { Navigate, type RouteObject } from 'react-router-dom';

import { AgentsPage } from '../features/agents';
import { BuilderRoute } from './BuilderRoute';
import { StudioPage } from '../features/studio';
import { ApplicationsPage } from '../features/applications';
import { Inspector, RunsPage } from '../features/runs';
import { ToolsPage } from '../features/tools';
import { Shell } from './shell/Shell';

const agentStudio = [
  { to: '/agents', label: 'Agents' },
  { to: '/tools', label: 'Tools' },
];
const applicationStudio = [
  { to: '/applications', label: 'Applications' },
  { to: '/runs', label: 'Runs' },
];

export const routes: RouteObject[] = [
  {
    element: <Shell />,
    children: [
      { index: true, element: <Navigate to="/agents" replace /> },
      { path: 'runs/:id', element: <Inspector /> },
      {
        path: 'agents/:name',
        element: <BuilderRoute />,
      },
      {
        element: <StudioPage title="Agent Studio" segments={agentStudio} />,
        children: [
          { path: 'agents', element: <AgentsPage /> },
          { path: 'tools', element: <ToolsPage /> },
        ],
      },
      {
        element: <StudioPage title="Application Studio" segments={applicationStudio} />,
        children: [
          { path: 'applications', element: <ApplicationsPage /> },
          { path: 'runs', element: <RunsPage /> },
        ],
      },
    ],
  },
];

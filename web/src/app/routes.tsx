import { Navigate, type RouteObject } from 'react-router-dom';

import { AgentsPage } from '../features/agents';
import { BuilderPage } from '../features/builder';
import { ComingInSlice, StudioPage } from '../features/studio';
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
      { path: 'agents/:name', element: <BuilderPage /> },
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
          { path: 'applications', element: <ComingInSlice area="Applications" slice={7} /> },
          { path: 'runs', element: <ComingInSlice area="Runs" slice={4} /> },
        ],
      },
    ],
  },
];

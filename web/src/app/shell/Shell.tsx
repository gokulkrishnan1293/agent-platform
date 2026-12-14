import { Outlet } from 'react-router-dom';

import { TopBar } from './TopBar';

export function Shell() {
  return (
    <div className="min-h-screen">
      <TopBar />
      <main>
        <Outlet />
      </main>
    </div>
  );
}

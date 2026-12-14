import { useCallback, useState } from 'react';
import { Outlet } from 'react-router-dom';

import { JumpTo } from '../jump/JumpTo';
import { useJumpHotkey } from '../jump/useJumpHotkey';
import { SideMenu } from './SideMenu';
import { useMenuMode } from './useMenuMode';

export function Shell() {
  const { compact, toggle } = useMenuMode();
  const [jumping, setJumping] = useState(false);
  const openJump = useCallback(() => setJumping(true), []);
  useJumpHotkey(openJump);
  return (
    <div className="flex min-h-dvh flex-col md:flex-row">
      <SideMenu compact={compact} onToggle={toggle} onJump={openJump} />
      <main className="min-w-0 flex-1">
        <Outlet />
      </main>
      {jumping && <JumpTo onClose={() => setJumping(false)} />}
    </div>
  );
}

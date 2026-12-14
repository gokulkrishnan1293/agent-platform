import { useState } from 'react';

const KEY = 'agent-platform:menu';
type Choice = 'expanded' | 'collapsed' | null;

const stored = (): Choice => {
  const value = typeof localStorage === 'undefined' ? null : localStorage.getItem(KEY);
  return value === 'expanded' || value === 'collapsed' ? value : null;
};

/** Whether the left menu is compact: the user's choice once they have toggled it (kept in this browser),
 *  otherwise compact, to give pages and canvases room. */
export function useMenuMode() {
  const [choice, setChoice] = useState<Choice>(stored);
  const compact = choice !== 'expanded';
  const toggle = () => {
    const next = compact ? 'expanded' : 'collapsed';
    localStorage.setItem(KEY, next);
    setChoice(next);
  };
  return { compact, toggle };
}

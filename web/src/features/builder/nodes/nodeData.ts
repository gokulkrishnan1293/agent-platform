/** What a canvas node shows. Settings live in the inspector; the canvas shows structure only. */
export type StepNodeData = {
  kind: 'tool' | 'agent';
  stepId: string;
  subtitle: string;
  chips: string[];
  forEach?: string;
  errors: string[];
  warnings: number;
  selected: boolean;
  /** What changed against the live version, when the application canvas shows changes. */
  changed?: string;
};

export type LockedNodeData = { stepId: string; note: string; selected: boolean };

export const LOCKED_STEPS = [
  { id: 'load_memory', at: 'start', note: 'Recalls memory for this run (skipped when memory is off).' },
  { id: 'validate_output', at: 'end', note: 'Validates the run output and assigns item ids.' },
  { id: 'write_episode', at: 'end', note: 'Writes the episode (skipped when memory is off or frozen).' },
] as const;

export const NODE_WIDTH = 232;
export const NODE_HEIGHT = 112;

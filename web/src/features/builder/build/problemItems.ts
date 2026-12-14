import type { BarItem } from '../../../ui';
import type { Problem } from '../../agents';

/** The draft's problems as problems-bar rows: errors first, each with its step and field. */
export function problemItems(problems: Problem[]): BarItem[] {
  return [...problems]
    .sort((a, b) => (a.severity === b.severity ? 0 : a.severity === 'error' ? -1 : 1))
    .map((p, index) => ({
      id: `${index}:${p.step ?? ''}:${p.field ?? ''}`,
      where: p.step,
      message: (p.field ? `${p.field}: ` : '') + p.message,
      tone: p.severity === 'error' ? 'bad' : 'warn',
    }));
}

import type { Problem } from '../../agents';
import { problemItems } from '../../builder';
import { ProblemsBar } from '../../../ui';
import type { StepChange } from './stepChanges';

type Props = {
  problems: Problem[];
  changes: StepChange[] | null;
  live: string | null;
  onSelect: (step: string) => void;
  onPublish: () => void;
};

/** Under the workflow canvas: the problems, or (with changes shown and nothing blocking) the changes against
 *  the live version with a way into Publish. */
export function WorkflowBar({ problems, changes, live, onSelect, onPublish }: Props) {
  const items = problemItems(problems);
  if (items.length || !changes) {
    return (
      <ProblemsBar
        items={items}
        summary={`${items.length} problem${items.length === 1 ? '' : 's'}`}
        tone="bad"
        onSelect={onSelect}
      />
    );
  }
  return (
    <ProblemsBar
      items={changes.map((c, i) => ({ id: String(i), where: c.step, message: c.message, tone: 'change' }))}
      summary={`${changes.length} change${changes.length === 1 ? '' : 's'} vs live ${live}`}
      tone="change"
      onSelect={onSelect}
      action={
        <button type="button" onClick={onPublish} className="text-link hover:underline">
          Review &amp; publish →
        </button>
      }
    />
  );
}

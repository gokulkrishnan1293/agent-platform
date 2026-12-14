import { INPUT_CLASS } from '../../ui';

type Props = {
  memory: string;
  caseKey: string;
  onMemory: (mode: string) => void;
  onCaseKey: (key: string) => void;
};

/** How a playground run uses memory, and the case it counts as for promotion. */
export function RunOptions({ memory, caseKey, onMemory, onCaseKey }: Props) {
  return (
    <>
      <label className="block space-y-1 text-xs text-muted">
        Memory mode
        <select className={INPUT_CLASS} value={memory} onChange={(e) => onMemory(e.target.value)}>
          <option value="on">on · reads and writes playground memory</option>
          <option value="off">off · a clean run</option>
        </select>
      </label>
      <label className="block space-y-1 text-xs text-muted">
        Case key
        <input
          className={INPUT_CLASS}
          placeholder="Default: a hash of the input"
          maxLength={200}
          value={caseKey}
          onChange={(e) => onCaseKey(e.target.value)}
        />
      </label>
    </>
  );
}

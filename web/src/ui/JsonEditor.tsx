import { useState } from 'react';

import { INPUT_CLASS } from './Field';

type Props = {
  id: string;
  value: unknown;
  onChange: (value: unknown) => void;
  rows?: number;
  disabled?: boolean;
  label?: string;
};

/** A JSON textarea: edits apply once the text parses; otherwise the parse error shows. */
export function JsonEditor({ id, value, onChange, rows = 10, disabled, label }: Props) {
  const pretty = JSON.stringify(value ?? {}, null, 2);
  const [text, setText] = useState(pretty);
  const [error, setError] = useState<string>();
  const [shown, setShown] = useState(value);
  if (shown !== value) {
    // The value changed from outside (another editor, a reload): show it unless the text already says it.
    setShown(value);
    if (!safeEqual(text, value)) setText(pretty);
  }
  const edit = (next: string) => {
    setText(next);
    try {
      const parsed: unknown = JSON.parse(next);
      setError(undefined);
      onChange(parsed);
    } catch (e) {
      setError((e as Error).message);
    }
  };
  return (
    <div className="flex flex-col gap-1">
      <textarea
        id={id}
        aria-label={label}
        rows={rows}
        spellCheck={false}
        disabled={disabled}
        value={text}
        onChange={(e) => edit(e.target.value)}
        className={`${INPUT_CLASS} font-mono text-xs leading-relaxed`}
      />
      {error && <p className="text-xs text-danger">Not valid JSON yet: {error}</p>}
    </div>
  );
}

function safeEqual(text: string, value: unknown): boolean {
  try {
    return JSON.stringify(JSON.parse(text)) === JSON.stringify(value ?? {});
  } catch {
    return false;
  }
}

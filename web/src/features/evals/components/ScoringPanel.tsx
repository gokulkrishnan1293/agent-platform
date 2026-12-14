import { useState } from 'react';

import { Button, JsonEditor } from '../../../ui';
import { useEvalActions } from '../hooks/useEvals';
import type { EvalSet, Json } from '../types';

const EXAMPLE = '{"collections": {"findings": {"match": ["code"], "compare": {"evidence": "normalised"}}}}';

/** How outputs are compared: per item collection (`match`, `compare`) and per field (docs/07). */
export function ScoringPanel({ set }: { set: EvalSet }) {
  const [scoring, setScoring] = useState<Json>(set.scoring);
  const { saveScoring } = useEvalActions(set.agent);
  return (
    <div className="flex flex-col gap-3">
      <p className="text-xs text-muted">
        Comparators: exact, normalised, set, number (abs_tolerance, rel_tolerance), judge (rubric) and
        tool:&lt;name&gt;@&lt;major&gt;. Collections left out match on whole items; other fields compare
        exact. Example: <code className="font-mono">{EXAMPLE}</code>
      </p>
      <JsonEditor
        id="scoring"
        label="Scoring"
        value={scoring}
        rows={12}
        onChange={(v) => setScoring(v as Json)}
      />
      <div className="flex items-center gap-3">
        <Button
          variant="primary"
          disabled={saveScoring.isPending}
          onClick={() => saveScoring.mutate({ id: set.id, scoring })}
        >
          Save scoring
        </Button>
        {saveScoring.isSuccess && <span className="text-xs text-muted">Saved.</span>}
        {saveScoring.isError && <span className="text-xs text-danger">{saveScoring.error.message}</span>}
      </div>
    </div>
  );
}

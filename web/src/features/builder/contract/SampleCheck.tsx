import { useQuery } from '@tanstack/react-query';
import { useEffect, useState } from 'react';

import type { JsonSchema } from '../../../lib/contracts';
import { JsonEditor, Pill } from '../../../ui';
import { checkSample } from '../../agents';

/** A sample payload checked live against a schema by the API's validator. */
export function SampleCheck({ id, schema }: { id: string; schema: JsonSchema }) {
  const [sample, setSample] = useState<unknown>({});
  const [settled, setSettled] = useState<unknown>({});
  useEffect(() => {
    const timer = setTimeout(() => setSettled(sample), 400);
    return () => clearTimeout(timer);
  }, [sample]);
  const check = useQuery({
    queryKey: ['schema-check', schema, settled],
    queryFn: () => checkSample(schema, settled),
  });
  const result = check.data;
  return (
    <div className="flex flex-col gap-2">
      <JsonEditor id={id} label="Sample payload" rows={6} value={sample} onChange={setSample} />
      <div aria-live="polite" className="flex flex-col gap-1">
        {result && (
          <Pill tone={result.valid ? 'good' : 'bad'}>
            {result.valid ? 'Sample is valid' : 'Sample is not valid'}
          </Pill>
        )}
        {result?.issues.map((issue, index) => (
          <p key={index} className="text-xs text-danger">
            <span className="font-mono">{issue.path || '(root)'}</span>: {issue.message}
          </p>
        ))}
      </div>
    </div>
  );
}

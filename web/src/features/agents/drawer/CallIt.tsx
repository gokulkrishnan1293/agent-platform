import { useState } from 'react';
import { type AgentDefinition, sampleValue } from '../../../lib/contracts';
import { Button, CodeBlock } from '../../../ui';
import type { PinnedBy } from '../types';

type Props = { agent: string; definition?: AgentDefinition; applications: PinnedBy[] };

/** The HTTP calls a consuming system makes: run the pinned version, then send the final answer later. */
export function CallIt({ agent, definition, applications }: Props) {
  const [copied, setCopied] = useState('');
  const app = applications[0]?.name ?? '<application>';
  const input = definition ? sampleValue(definition.input_schema) : {};
  const answer = definition ? sampleValue(definition.output_schema) : {};
  const calls = [
    ['Run', `POST /applications/${app}/runs`, { agent, case_key: 'CASE-1', input }],
    [
      'Send the final answer (any time later)',
      `POST /applications/${app}/feedback`,
      { agent, case_key: 'CASE-1', revision: 1, final_answer: answer },
    ],
  ] as const;
  return (
    <div className="flex flex-col gap-4">
      {applications.length === 0 && (
        <p className="text-sm text-muted">
          Link {agent} to an application in Application Studio; runs then use its pinned version and the
          application&apos;s memory.
        </p>
      )}
      {calls.map(([title, line, body]) => (
        <section key={title} className="flex flex-col gap-2">
          <div className="flex items-center justify-between gap-2">
            <h3 className="text-xs font-medium tracking-wide text-muted uppercase">{title}</h3>
            <Button
              onClick={() =>
                void navigator.clipboard
                  .writeText(`${line}\n${JSON.stringify(body, null, 2)}`)
                  .then(() => setCopied(title))
              }
            >
              {copied === title ? 'Copied' : 'Copy'}
            </Button>
          </div>
          <p className="font-mono text-sm">{line}</p>
          <CodeBlock value={body} label={title} />
        </section>
      ))}
      <p className="text-xs text-muted">
        Results come from <span className="font-mono">GET /runs/{'{id}'}</span> or its event stream. Without a
        mapper in the feedback policy, the final answer must match the agent&apos;s output contract.
      </p>
    </div>
  );
}

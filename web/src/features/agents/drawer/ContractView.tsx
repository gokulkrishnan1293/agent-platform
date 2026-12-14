import type { AgentDefinition } from '../../../lib/contracts';
import { CodeBlock } from '../../../ui';

/** Input and output schemas, read-only. */
export function ContractView({ definition }: { definition: AgentDefinition }) {
  return (
    <div className="flex flex-col gap-5">
      <section>
        <h3 className="mb-2 text-xs font-medium tracking-wide text-muted uppercase">Input schema</h3>
        <CodeBlock value={definition.input_schema} label="Input schema" />
      </section>
      <section>
        <h3 className="mb-2 text-xs font-medium tracking-wide text-muted uppercase">Output schema</h3>
        <CodeBlock value={definition.output_schema} label="Output schema" />
      </section>
    </div>
  );
}

import type { AgentDefinition, ApplicationDefinition } from '../../lib/contracts';
import type { Problem } from '../agents';
import { ContractTab } from '../builder/contract/ContractTab';

type Def = ApplicationDefinition;
type Props = {
  definition: Def;
  problems: Problem[];
  readOnly: boolean;
  onChange: (change: (d: Def) => Def) => void;
};

/** The workflow's input and output schemas, in the agent builder's contract editor (it edits only those). */
export function WorkflowContract({ definition, problems, readOnly, onChange }: Props) {
  return (
    <ContractTab
      definition={definition as unknown as AgentDefinition}
      problems={problems}
      readOnly={readOnly}
      onChange={(change) => onChange((d) => change(d as unknown as AgentDefinition) as unknown as Def)}
    />
  );
}

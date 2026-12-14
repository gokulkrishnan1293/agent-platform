import { useState } from 'react';

import { CodeBlock, Drawer, Pill } from '../../../ui';
import { useTool } from '../hooks/useTools';
import { RecentCalls } from './RecentCalls';
import { Section } from './Section';
import { ToolStatusPill } from './ToolStatusPill';
import { TryItForm } from './TryItForm';
import { VersionPicker } from './VersionPicker';

/** One tool: schemas, Try it, recent calls and who uses each version (docs/10-ui.md#tools). */
export function ToolDrawer({ name, onClose }: { name: string; onClose: () => void }) {
  const tool = useTool(name);
  const [picked, setPicked] = useState<string>();
  const versions = tool.data?.versions ?? [];
  const current = versions.find((v) => v.version === picked) ?? versions.find((v) => v.status !== 'missing');
  const title = (
    <>
      <h2 className="font-mono text-lg">{current ? `${name}@${current.version}` : name}</h2>
      {current && <p className="mt-1 text-sm text-ink-2">{current.description}</p>}
    </>
  );
  return (
    <Drawer title={title} onClose={onClose} label={`Tool ${name}`}>
      {tool.isPending && <p className="text-sm text-muted">Loading…</p>}
      {tool.isError && <p className="text-sm text-danger">{tool.error.message}</p>}
      {current && (
        <>
          <div className="mb-6 flex flex-wrap items-center gap-2">
            <VersionPicker versions={versions} value={current.version} onChange={setPicked} />
            <ToolStatusPill status={current.status} />
            {current.side_effects === 'external' && <Pill tone="warn">calls an outside service</Pill>}
            {current.code_changed_at && <Pill tone="warn">code changed without a version bump</Pill>}
          </div>
          <Section title="Try it">
            <TryItForm key={current.version} name={name} version={current} />
          </Section>
          <Section title="Recent calls">
            <RecentCalls calls={tool.data?.recent_calls ?? []} />
          </Section>
          <Section title="Agents using this version">
            <p className="font-mono text-xs text-ink-2">{current.agents_using.join(', ') || 'None yet.'}</p>
          </Section>
          <Section title="Input schema">
            <CodeBlock value={current.input_schema} label="Input schema" />
          </Section>
          <Section title="Output schema">
            <CodeBlock value={current.output_schema} label="Output schema" />
          </Section>
        </>
      )}
    </Drawer>
  );
}

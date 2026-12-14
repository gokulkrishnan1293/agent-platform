import { formatCount, formatMs, formatPercent } from '../../../lib/format';
import type { CatalogItem } from '../api';
import { ToolStatusPill } from './ToolStatusPill';

const HEAD = ['Tool', 'Versions', 'Tags', 'Agents', 'Calls 7d', 'p50', 'Errors', 'Status'];

export function ToolsTable({ tools, onOpen }: { tools: CatalogItem[]; onOpen: (name: string) => void }) {
  return (
    <table className="w-full text-left text-sm">
      <thead className="border-b border-line bg-soft text-xs whitespace-nowrap text-muted">
        <tr>
          {HEAD.map((label) => (
            <th key={label} scope="col" className="px-3 py-2 font-medium">
              {label}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {tools.map((tool) => (
          <tr
            key={tool.name}
            onClick={() => onOpen(tool.name)}
            className="cursor-pointer border-b border-line-2 align-top last:border-0 hover:bg-soft"
          >
            <td className="max-w-md px-3 py-3">
              <button type="button" className="font-mono text-sm text-accent-ink hover:underline">
                {tool.name}
              </button>
              <p className="mt-1 line-clamp-2 text-xs text-muted">{tool.description}</p>
            </td>
            <td className="px-3 py-3 font-mono text-xs">{tool.versions.join(' · ')}</td>
            <td className="px-3 py-3 text-xs text-ink-2">{tool.tags.join(', ') || '—'}</td>
            <td className="px-3 py-3 font-mono text-xs">{formatCount(tool.agents_using)}</td>
            <td className="px-3 py-3 font-mono text-xs">{formatCount(tool.metrics.calls_7d)}</td>
            <td className="px-3 py-3 font-mono text-xs">{formatMs(tool.metrics.p50_ms)}</td>
            <td className="px-3 py-3 font-mono text-xs">{formatPercent(tool.metrics.error_rate)}</td>
            <td className="px-3 py-3">
              <ToolStatusPill status={tool.status} degraded={tool.metrics.degraded} />
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

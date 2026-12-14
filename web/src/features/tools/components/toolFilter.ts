import type { CatalogItem } from '../api';

export type ToolFilter = { q: string; status: string; tag: string };

/** What a tool shows as its status: `degraded` takes precedence over an active one, as in its pill. */
export const shownStatus = (tool: CatalogItem) =>
  tool.status === 'active' && tool.metrics.degraded ? 'degraded' : tool.status;

/** The tools that match the search (name, description or tag), the status chip and the tag. */
export function filterTools(tools: CatalogItem[], { q, status, tag }: ToolFilter): CatalogItem[] {
  const text = q.trim().toLowerCase();
  return tools.filter(
    (tool) =>
      (!status || shownStatus(tool) === status) &&
      (!tag || tool.tags.includes(tag)) &&
      (!text || [tool.name, tool.description, ...tool.tags].some((s) => s.toLowerCase().includes(text))),
  );
}

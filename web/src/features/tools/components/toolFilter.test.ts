import { expect, test } from 'vitest';

import type { CatalogItem } from '../api';
import { filterTools } from './toolFilter';

const metrics = { calls_7d: 0, p50_ms: 0, error_rate: 0, degraded: false };
const tool = (name: string, tags: string[], extra: Partial<CatalogItem> = {}) =>
  ({ name, description: name + ' tool', tags, status: 'active', metrics, ...extra }) as CatalogItem;
const tools = [
  tool('read_page', ['documents']),
  tool('search_codes', ['coding'], { metrics: { ...metrics, degraded: true } }),
  tool('old_lookup', ['coding'], { status: 'deprecated' }),
];

test('filters by search, status (degraded before active) and tag', () => {
  const names = (q: string, status: string, tag: string) =>
    filterTools(tools, { q, status, tag }).map((t) => t.name);
  expect(names('', '', '')).toHaveLength(3);
  expect(names('PAGE', '', '')).toEqual(['read_page']);
  expect(names('', 'degraded', '')).toEqual(['search_codes']);
  expect(names('', 'active', '')).toEqual(['read_page']);
  expect(names('', '', 'coding')).toEqual(['search_codes', 'old_lookup']);
});

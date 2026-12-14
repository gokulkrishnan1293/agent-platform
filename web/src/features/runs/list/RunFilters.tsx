import { Disclosure, INPUT_CLASS } from '../../../ui';

const MODES = ['playground', 'tool_test', 'application', 'eval'];
const TEXT = { agent: 'Agent', version: 'Version', application_id: 'Application ID' };

type Props = { params: URLSearchParams; change: (key: string, value: string) => void };

/** The filters the API applies: agent, version, application and mode, folded away until needed. */
export function RunFilters({ params, change }: Props) {
  const used = [...Object.keys(TEXT), 'mode'].filter((key) => params.get(key)).length;
  return (
    <Disclosure title="More filters" hint={used ? `${used} in use` : undefined} open={used > 0}>
      <div className="grid grid-cols-2 gap-2 lg:grid-cols-4">
        {Object.entries(TEXT).map(([key, label]) => (
          <input
            key={key}
            aria-label={key}
            className={INPUT_CLASS}
            placeholder={label}
            value={params.get(key) ?? ''}
            onChange={(e) => change(key, e.target.value)}
          />
        ))}
        <select
          aria-label="mode"
          className={INPUT_CLASS}
          value={params.get('mode') ?? ''}
          onChange={(e) => change('mode', e.target.value)}
        >
          <option value="">Any mode</option>
          {MODES.map((v) => (
            <option key={v}>{v}</option>
          ))}
        </select>
      </div>
    </Disclosure>
  );
}

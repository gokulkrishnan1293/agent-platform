import type { ReactNode } from 'react';

type Props = { header: ReactNode; tabs?: ReactNode; fill?: boolean; children: ReactNode };

/** An object page (docs/10-ui.md#shell): header and tabs on white, then the tab. With `fill` the tab takes the
 *  rest of the viewport and scrolls inside itself (Build); otherwise the content scrolls under the header. */
export function ObjectPage({ header, tabs, fill = false, children }: Props) {
  return (
    <div className="flex min-h-dvh flex-col md:h-dvh md:min-h-0">
      <div className="shrink-0 border-b border-line bg-surface px-4 pt-3 md:px-7">
        {header}
        {tabs && <div className="mt-2">{tabs}</div>}
      </div>
      <div className={`min-h-0 flex-1 ${fill ? 'flex flex-col' : 'overflow-y-auto px-4 py-6 md:px-7'}`}>
        {children}
      </div>
    </div>
  );
}

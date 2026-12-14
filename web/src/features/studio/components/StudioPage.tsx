import { Outlet } from 'react-router-dom';

import { type Segment, SegmentedNav } from '../../../ui';

/** A studio's list page: serif title, the segmented switch between its areas, then the area. */
export function StudioPage({ title, segments }: { title: string; segments: Segment[] }) {
  return (
    <div className="mx-auto flex max-w-7xl flex-col gap-6 px-4 py-6 md:p-8">
      <div className="flex flex-wrap gap-3 items-center justify-between">
        <h1 className="font-serif text-[2.65rem] leading-none tracking-tight sm:text-6xl">{title}</h1>
        <SegmentedNav label={`${title} areas`} segments={segments} />
      </div>
      <Outlet />
    </div>
  );
}

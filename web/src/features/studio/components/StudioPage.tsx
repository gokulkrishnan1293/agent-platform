import { Outlet } from 'react-router-dom';

import { type Segment, SegmentedNav } from '../../../ui';

/** A studio's list page: serif title, the segmented switch between its areas, then the area. */
export function StudioPage({ title, segments }: { title: string; segments: Segment[] }) {
  return (
    <div className="mx-auto flex max-w-6xl flex-col gap-5 px-7 py-6">
      <div className="flex items-end justify-between">
        <h1 className="font-serif text-4xl">{title}</h1>
        <SegmentedNav label={`${title} areas`} segments={segments} />
      </div>
      <Outlet />
    </div>
  );
}

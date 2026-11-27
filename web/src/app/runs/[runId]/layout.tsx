import { Suspense } from "react";

import { ActiveSite } from "@/components/active-site";
import { getRun } from "@/lib/api";
import { getSites, siteLabel } from "@/lib/sites";

async function RunSite({ params }: { params: Promise<{ runId: string }> }) {
  const id = Number((await params).runId);
  if (!Number.isInteger(id) || id <= 0) {
    return null;
  }
  let siteId: string | null;
  try {
    const [run, sites] = await Promise.all([getRun(id), getSites()]);
    siteId = siteLabel(sites, run.sitemap_url).siteId;
  } catch {
    return null;
  }
  return <ActiveSite siteId={siteId} />;
}

export default function RunLayout({ children, params }: LayoutProps<"/runs/[runId]">) {
  return (
    <>
      <Suspense fallback={null}>
        <RunSite params={params} />
      </Suspense>
      {children}
    </>
  );
}

import type { Metadata } from "next";
import Link from "next/link";
import { connection } from "next/server";
import { Suspense } from "react";

import { SiteMark } from "@/components/marks";
import { MoreRuns, RunList } from "@/components/run-list";
import { getRecentRuns, getRunCount, readShown, runsPageSize, type RunSummary } from "@/lib/api";
import { getSites, type Site } from "@/lib/sites";

export const metadata: Metadata = { title: { absolute: "All runs · Content QA Agent" } };

async function RecentRuns({
  searchParams,
}: {
  searchParams: Promise<{ shown?: string | string[] }>;
}) {
  await connection();
  const shown = readShown((await searchParams).shown);
  let runs: RunSummary[];
  let total: number;
  let sites: Site[];

  try {
    [runs, total, sites] = await Promise.all([getRecentRuns(shown), getRunCount(), getSites()]);
  } catch {
    return (
      <p className="runs__empty">
        The API isn&apos;t reachable, so no runs can be shown. Start it and reload.
      </p>
    );
  }

  if (runs.length === 0) {
    return (
      <p className="runs__empty">No runs yet. Open a site from the menu and press Run new check.</p>
    );
  }

  return (
    <>
      <RunList runs={runs} sites={sites} />
      <MoreRuns shown={runs.length} total={total} href={`/?shown=${shown + runsPageSize}`} />
    </>
  );
}

async function SiteChips() {
  await connection();
  const sites = await getSites();
  return (
    <section className="site-chips" aria-label="Sites">
      <h2 className="site-chips__title">Sites</h2>
      <ul className="site-chips__list">
        {sites.map((site) => (
          <li key={site.id}>
            <Link className="site-chips__chip" href={`/sites/${site.id}`}>
              <SiteMark faviconUrl={site.faviconUrl} />
              {site.name}
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}

export default function RunsPage({ searchParams }: PageProps<"/">) {
  return (
    <div className="runs-page">
      <header className="page-header">
        <h1 className="page-header__title" id="runs-title">
          All runs
        </h1>
      </header>
      <Suspense fallback={null}>
        <SiteChips />
        <section className="runs" aria-labelledby="runs-title">
          <RecentRuns searchParams={searchParams} />
        </section>
      </Suspense>
    </div>
  );
}

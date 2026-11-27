import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { connection } from "next/server";
import { Suspense } from "react";

import { RunCheck } from "@/app/run-check";
import { IconExternal } from "@/components/icons";
import { SiteMark } from "@/components/marks";
import { MoreRuns, RunList } from "@/components/run-list";
import { getRecentRuns, getRunCount, readShown, runsPageSize, type RunSummary } from "@/lib/api";
import { getSites, type Site, siteById } from "@/lib/sites";

export const metadata: Metadata = { title: "Site" };

function SiteRunsHead() {
  return (
    <div className="runs__head">
      <h2 className="runs__title" id="site-runs-title">
        Runs
      </h2>
    </div>
  );
}

async function SiteRuns({ site, sites, shown }: { site: Site; sites: Site[]; shown: number }) {
  let runs: RunSummary[];
  let total: number;
  try {
    [runs, total] = await Promise.all([
      getRecentRuns(shown, site.sitemapUrl),
      getRunCount(site.sitemapUrl),
    ]);
  } catch {
    return (
      <>
        <SiteRunsHead />
        <p className="runs__empty">
          The API isn&apos;t reachable, so no runs can be shown. Start it and reload.
        </p>
      </>
    );
  }

  if (runs.length === 0) {
    return (
      <>
        <SiteRunsHead />
        <p className="runs__empty">No runs yet. Press Run new check to check this site.</p>
      </>
    );
  }

  return (
    <>
      <SiteRunsHead />
      <RunList runs={runs} sites={sites} withSite={false} />
      <MoreRuns
        shown={runs.length}
        total={total}
        href={`/sites/${site.id}?shown=${shown + runsPageSize}`}
      />
    </>
  );
}

async function SiteView({
  params,
  searchParams,
}: {
  params: Promise<{ siteId: string }>;
  searchParams: Promise<{ shown?: string | string[] }>;
}) {
  await connection();
  const { siteId } = await params;
  const shown = readShown((await searchParams).shown);
  const sites = await getSites();
  const site = siteById(sites, siteId);
  if (!site) {
    notFound();
  }

  return (
    <>
      <header className="run-header">
        <div className="run-header__text">
          <div className="run-header__title-row">
            <SiteMark faviconUrl={site.faviconUrl} size={28} className="run-header__mark" />
            <h1 className="run-header__title">{site.name}</h1>
          </div>
        </div>
        <div className="run-header__actions">
          <a
            className="button button--secondary run-header__action"
            href={site.siteUrl}
            target="_blank"
            rel="noopener noreferrer"
          >
            <IconExternal className="button__icon button__icon--muted" />
            <span className="run-header__label">Open site</span>
            <span className="run-header__short">Site</span>
          </a>
          <RunCheck siteId={site.id} />
        </div>
      </header>
      <section className="runs" aria-labelledby="site-runs-title">
        <SiteRuns site={site} sites={sites} shown={shown} />
      </section>
    </>
  );
}

export default function SitePage({ params, searchParams }: PageProps<"/sites/[siteId]">) {
  return (
    <div className="runs-page">
      <Suspense fallback={null}>
        <SiteView params={params} searchParams={searchParams} />
      </Suspense>
    </div>
  );
}

import type { Metadata } from "next";
import { connection } from "next/server";
import { Suspense } from "react";

import { DeleteSite } from "@/app/sites/manage/delete-site";
import { SiteDialog } from "@/app/sites/manage/site-dialog";
import { SiteMark } from "@/components/marks";
import { getSites } from "@/lib/sites";

export const metadata: Metadata = {
  title: "Manage websites",
};

async function SiteRows() {
  await connection();
  const sites = await getSites();

  if (sites.length === 0) {
    return <p className="site-manager__empty">No websites yet. Use Add website to add one.</p>;
  }

  return (
    <ul className="site-manager__list">
      {sites.map((site) => (
        <li className="site-manager__row" key={site.id}>
          <SiteMark faviconUrl={site.faviconUrl} />
          <div className="site-manager__info">
            <p className="site-manager__name">{site.name}</p>
            <p className="site-manager__url">{site.siteUrl}</p>
          </div>
          <SiteDialog site={{ id: site.savedId, name: site.name, siteUrl: site.siteUrl }} />
          <DeleteSite siteId={site.savedId} name={site.name} />
        </li>
      ))}
    </ul>
  );
}

export default function ManageSitesPage() {
  return (
    <div className="manage-sites-page">
      <header className="page-header">
        <h1 className="page-header__title">Manage websites</h1>
      </header>
      <section className="site-manager" aria-labelledby="your-sites-title">
        <div className="site-manager__head">
          <h2 className="site-manager__title" id="your-sites-title">
            Websites
          </h2>
          <SiteDialog />
        </div>
        <Suspense fallback={null}>
          <SiteRows />
        </Suspense>
      </section>
    </div>
  );
}

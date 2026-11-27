import { cache } from "react";

import { getSavedSites, type SavedSite } from "@/lib/api";

export type Site = {
  id: string;
  name: string;
  siteUrl: string;
  sitemapUrl: string;
  savedId: number;
  faviconUrl: string | null;
};

async function savedSitesOrNone(): Promise<SavedSite[]> {
  try {
    return await getSavedSites();
  } catch {
    return [];
  }
}

function urlKey(url: string): string {
  try {
    const parsed = new URL(url);
    return `${parsed.origin}${parsed.pathname}`;
  } catch {
    return url;
  }
}

export function hostOf(url: string): string {
  try {
    return new URL(url).host;
  } catch {
    return url;
  }
}

export const getSites = cache(async (): Promise<Site[]> =>
  (await savedSitesOrNone()).map((site) => ({
    id: String(site.id),
    name: site.name,
    siteUrl: site.site_url,
    sitemapUrl: site.sitemap_url,
    savedId: site.id,
    faviconUrl: site.favicon_url ?? null,
  })),
);

export function siteById(sites: Site[], id: unknown): Site | undefined {
  return sites.find((site) => site.id === id);
}

export function siteForSitemap(sites: Site[], sitemapUrl: string): Site | undefined {
  const key = urlKey(sitemapUrl);
  return sites.find((site) => urlKey(site.sitemapUrl) === key);
}

export function siteLabel(
  sites: Site[],
  sitemapUrl: string,
): { name: string; siteId: string | null; faviconUrl: string | null } {
  const site = siteForSitemap(sites, sitemapUrl);
  return site
    ? { name: site.name, siteId: site.id, faviconUrl: site.faviconUrl }
    : { name: hostOf(sitemapUrl), siteId: null, faviconUrl: null };
}

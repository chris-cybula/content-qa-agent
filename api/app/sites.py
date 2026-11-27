# Sites
# Websites added in the dashboard: a name, the site's address and its sitemap.
# A site is only saved once its sitemap can be read, so every saved site can be checked. Its favicon is looked up
# when it is added or saved, and once for older sites when the list is read.
# Changing the address moves the site's runs to the new sitemap. Deleting a site deletes its runs too;
# their Claude calls stay (unlinked) for the monthly budget.

from datetime import datetime
from urllib.parse import urljoin, urlsplit

import httpx
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.favicons import find_favicon
from app.runs import RunBusyError, is_busy, remove_runs
from app.sitemap import read_sitemap
from app.tables import Run, Site

MAX_NAME_LENGTH = 80


class SiteExistsError(Exception):
    pass


class SavedSite(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int

    name: str

    site_url: str

    sitemap_url: str

    page_count: int | None = None

    favicon_url: str | None = None

    created_at: datetime


def sitemap_url_for(url: str) -> str:
    parts = urlsplit(url)
    if parts.path.lower().endswith(".xml"):
        return url
    base = url if parts.path.endswith("/") else f"{url}/"
    return urljoin(base.split("?", 1)[0].split("#", 1)[0], "sitemap.xml")


def site_url_for(sitemap_url: str) -> str:
    return urljoin(sitemap_url, ".")


def default_name(site_url: str) -> str:
    return urlsplit(site_url).netloc


def saved_site(site: Site, page_count: int | None = None) -> SavedSite:
    saved = SavedSite.model_validate(site)
    saved.favicon_url = site.favicon_url or None
    saved.page_count = page_count
    return saved


async def list_sites(session: AsyncSession, client: httpx.AsyncClient) -> list[SavedSite]:
    rows = (await session.scalars(select(Site).order_by(Site.created_at, Site.id))).all()
    unchecked = [site for site in rows if site.favicon_url is None]
    for site in unchecked:
        site.favicon_url = await find_favicon(client, site.site_url)
    if unchecked:
        await session.commit()
    return [saved_site(site) for site in rows]


async def add_site(
    session: AsyncSession,
    client: httpx.AsyncClient,
    url: str,
    name: str | None,
    max_pages: int,
) -> SavedSite:
    sitemap_url = sitemap_url_for(url)
    existing = await session.scalar(select(Site).where(Site.sitemap_url == sitemap_url))
    if existing is not None:
        raise SiteExistsError(f"{existing.name} is already added with this sitemap.")

    pages = await read_sitemap(client, sitemap_url, max_pages)

    site_url = site_url_for(sitemap_url)
    clean_name = (name or "").strip()[:MAX_NAME_LENGTH] or default_name(site_url)
    favicon_url = await find_favicon(client, site_url)
    site = Site(
        name=clean_name, site_url=site_url, sitemap_url=sitemap_url, favicon_url=favicon_url
    )
    session.add(site)
    await session.commit()
    return saved_site(site, len(pages))


async def update_site(
    session: AsyncSession,
    client: httpx.AsyncClient,
    site_id: int,
    url: str,
    name: str | None,
    max_pages: int,
    busy_run_ids: set[int],
) -> SavedSite | None:
    site = await session.get(Site, site_id)
    if site is None:
        return None

    sitemap_url = sitemap_url_for(url)
    page_count = None
    if sitemap_url != site.sitemap_url:
        existing = await session.scalar(select(Site).where(Site.sitemap_url == sitemap_url))
        if existing is not None:
            raise SiteExistsError(f"{existing.name} is already added with this sitemap.")
        runs = (await session.scalars(select(Run).where(Run.sitemap_url == site.sitemap_url))).all()
        if any(is_busy(run) or run.id in busy_run_ids for run in runs):
            raise RunBusyError(
                f"{site.name} has a check in progress. Stop it, then change the address."
            )
        page_count = len(await read_sitemap(client, sitemap_url, max_pages))
        for run in runs:
            run.sitemap_url = sitemap_url
        site.sitemap_url = sitemap_url
        site.site_url = site_url_for(sitemap_url)

    site.name = (name or "").strip()[:MAX_NAME_LENGTH] or default_name(site.site_url)
    site.favicon_url = await find_favicon(client, site.site_url)
    await session.commit()
    return saved_site(site, page_count)


async def delete_site(session: AsyncSession, site_id: int, busy_run_ids: set[int]) -> bool:
    site = await session.get(Site, site_id)
    if site is None:
        return False
    runs = (await session.scalars(select(Run).where(Run.sitemap_url == site.sitemap_url))).all()
    if any(is_busy(run) or run.id in busy_run_ids for run in runs):
        raise RunBusyError(f"{site.name} has a check in progress. Stop it, then delete the site.")
    await remove_runs(session, [run.id for run in runs])
    await session.delete(site)
    await session.commit()
    return True

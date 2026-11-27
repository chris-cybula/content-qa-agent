# Site icons
# Finds a website's favicon: the icons its homepage links to, then /favicon.ico. Returns "" when it has none.

from urllib.parse import urljoin, urlsplit

import httpx
from bs4 import BeautifulSoup

from app.fetching import FetchError, fetch_limited
from app.pages import attribute_text

MAX_PAGE_BYTES = 2_000_000
MAX_ICON_BYTES = 1_000_000
ICON_TYPES = ("image/", "application/octet-stream")


def linked_icons(html: bytes, page_url: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")
    icons = []
    for link in soup.find_all("link", href=True):
        rel = (attribute_text(link, "rel") or "").lower().split()
        href = (attribute_text(link, "href") or "").strip()
        if "icon" in rel and href:
            icons.append(urljoin(page_url, href))
    return icons


async def is_icon(client: httpx.AsyncClient, url: str) -> bool:
    if urlsplit(url).scheme not in {"http", "https"}:
        return False
    try:
        result = await fetch_limited(client, url, MAX_ICON_BYTES)
    except FetchError:
        return False
    return (
        result.status_code < 400
        and bool(result.body)
        and result.content_type.lower().startswith(ICON_TYPES)
    )


async def find_favicon(client: httpx.AsyncClient, site_url: str) -> str:
    candidates = []
    try:
        page = await fetch_limited(client, site_url, MAX_PAGE_BYTES)
        if page.status_code < 400 and "html" in page.content_type.lower():
            candidates = linked_icons(page.body, page.url)
    except FetchError:
        pass
    candidates.append(urljoin(site_url, "/favicon.ico"))

    for url in dict.fromkeys(candidates):
        if await is_icon(client, url):
            return url
    return ""

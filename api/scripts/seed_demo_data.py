# Demo data seed
# Loads the app's one data set into a database with no runs yet: the demo sites and weeks of made-up runs, findings, reviews and Claude call costs from scripts/demo_history.py, in place of the sites the migrations add. The demo pages are crawled with the code checks (no Claude calls). It refuses once any run exists, so the data set is never replaced.

import argparse
import asyncio
import random
import string
import sys
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from urllib.parse import urljoin

import httpx
from alembic import command
from alembic.config import Config
from sqlalchemy import delete, func, select
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.checks import run_code_checks
from app.checks.finding import FindingData
from app.config import API_DIR, get_settings
from app.favicons import find_favicon
from app.findings import finding_row
from app.pages import PageData, fetch_pages
from app.runs import page_row
from app.sitemap import read_sitemap
from app.tables import ClaudeCall, Run, Site
from scripts.demo_history import SITES, Issue, RunPlan, SitePlan

AI_RULES = {"off-brand-tone", "weak-meta-description", "unclear-heading", "alt-mismatch"}

MODEL = "claude-haiku-5-5"

OVERLOADED = "Error code: 529 - {'type': 'error', 'error': {'type': 'overloaded_error', 'message': 'Overloaded'}}"


@dataclass
class Crawled:
    plan: SitePlan
    site_url: str
    sitemap_url: str
    favicon_url: str | None
    pages: list[PageData]
    findings: list[FindingData]


REQUEST_PREFIX = "req_011C"


def migrate() -> None:
    command.upgrade(Config(str(API_DIR / "alembic.ini")), "head")


async def has_runs(url: str) -> bool:
    engine = create_async_engine(url)
    async with engine.connect() as connection:
        count = await connection.scalar(select(func.count()).select_from(Run))
    await engine.dispose()
    return bool(count)


def home(path: str) -> str:
    return "" if path in ("", "index.html") else path


def relative(url: str, site_url: str) -> str:
    return home(url[len(site_url) :] if url.startswith(site_url) else url)


def utc(at: str) -> datetime:
    return datetime.fromisoformat(at).replace(tzinfo=UTC)


def request_id(rng: random.Random) -> str:
    return REQUEST_PREFIX + "".join(rng.choices(string.ascii_letters + string.digits, k=22))


async def crawl(client: httpx.AsyncClient, base: str, plan: SitePlan, max_pages: int) -> Crawled:
    site_url = urljoin(base, plan.path)
    sitemap_url = urljoin(site_url, "sitemap.xml")
    urls = await read_sitemap(client, sitemap_url, max_pages)
    pages = await fetch_pages(client, urls, 4)
    broken = [page.url for page in pages if page.error]
    if broken:
        sys.exit(
            f"Could not read {', '.join(broken)}. Is the demo site running (docker compose up -d)?"
        )
    findings = await run_code_checks(client, pages, 4)
    favicon_url = await find_favicon(client, site_url)
    return Crawled(plan, site_url, sitemap_url, favicon_url, pages, findings)


def issue_finding(issue: Issue, url: str) -> FindingData:
    return FindingData(
        page_url=url,
        rule=issue.rule,
        severity=issue.severity,
        element=issue.element,
        evidence=issue.evidence,
        suggested_fix=issue.fix,
    )


def run_pages(crawled: Crawled, index: int, run: RunPlan) -> list[PageData]:
    pages = []
    for page in crawled.pages:
        path = relative(page.url, crawled.site_url)
        if {home(key): value for key, value in crawled.plan.pages_from.items()}.get(
            path, 0
        ) > index:
            continue
        if path in run.failed_pages:
            error = run.failed_pages[path]
            pages.append(PageData(url=page.url, status_code=500, error=error))
        else:
            pages.append(page)
    return pages


def run_findings(
    crawled: Crawled, index: int, run: RunPlan, pages: list[PageData]
) -> list[tuple[FindingData, Issue | None]]:
    plan = crawled.plan
    readable = [page for page in pages if page.error is None]
    url_for = {relative(page.url, crawled.site_url): page.url for page in readable}
    ai_pages = set(url_for.values())
    if run.kind in ("ai-stopped", "ai-failed"):
        ai_pages = {page.url for page in readable[: run.stop_after]}
    if run.kind == "code":
        ai_pages = set()

    code_first = {(home(page), rule): first for (page, rule), first in plan.code_first.items()}
    chosen: list[tuple[FindingData, Issue | None]] = []
    for finding in crawled.findings:
        path = relative(finding.page_url, crawled.site_url)
        if path in url_for and code_first.get((path, finding.rule), 0) <= index:
            chosen.append((finding, None))

    for issue in [*plan.fixed, *plan.ai_now]:
        last = issue.last if issue.last is not None else len(plan.runs)
        url = url_for.get(home(issue.page))
        if url is None or not issue.first <= index <= last:
            continue
        if issue.rule in AI_RULES and url not in ai_pages:
            continue
        chosen.append((issue_finding(issue, url), issue))
    return chosen


def review_status(rng: random.Random, plan: SitePlan, issue: Issue | None, latest: bool) -> str:
    if issue is not None and issue.false_alarm:
        return "rejected" if rng.random() < max(plan.review_rate, 0.6) else "open"
    if rng.random() >= plan.review_rate:
        return "open"
    fixed_later = issue is not None and issue.last is not None
    if latest:
        return "approved" if rng.random() < 0.35 else "open"
    return "approved" if fixed_later or rng.random() < 0.7 else "open"


def claude_call(
    rng: random.Random, run_id: int, purpose: str, at: datetime, failed: bool = False
) -> ClaudeCall:
    if purpose == "agent":
        cost, inp, out, cache, ms = (
            rng.randint(330, 560),
            rng.randint(1700, 2900),
            rng.randint(180, 420),
            rng.randint(900, 1400),
            rng.randint(2100, 3600),
        )
    elif purpose == "vision-check":
        cost, inp, out, cache, ms = (
            rng.randint(130, 200),
            rng.randint(560, 700),
            rng.randint(90, 160),
            765,
            rng.randint(1300, 2200),
        )
    else:
        cost, inp, out, cache, ms = (
            rng.randint(120, 240),
            rng.randint(420, 680),
            rng.randint(110, 230),
            1586,
            rng.randint(1200, 2400),
        )
    if failed:
        return ClaudeCall(
            run_id=run_id,
            purpose=purpose,
            model=MODEL,
            status="failed",
            max_tokens=2048,
            reserved_microdollars=0,
            cost_microdollars=0,
            duration_ms=rng.randint(300, 900),
            request_id=request_id(rng),
            error=OVERLOADED,
            created_at=at,
            finished_at=at + timedelta(milliseconds=600),
        )
    return ClaudeCall(
        run_id=run_id,
        purpose=purpose,
        model=MODEL,
        status="answered",
        max_tokens=4096 if purpose == "agent" else 2048,
        reserved_microdollars=cost * 6,
        cost_microdollars=cost,
        input_tokens=inp,
        output_tokens=out,
        cache_read_tokens=cache,
        cache_write_tokens=0,
        duration_ms=ms,
        request_id=request_id(rng),
        created_at=at,
        finished_at=at + timedelta(milliseconds=ms),
    )


def ai_calls(
    rng: random.Random, run_id: int, run: RunPlan, pages: list[PageData], start: datetime
) -> list[ClaudeCall]:
    if run.kind in ("code", "failed"):
        return []
    readable = [page for page in pages if page.error is None]
    if run.kind in ("ai-stopped", "ai-failed"):
        readable = readable[: run.stop_after]
    calls = []
    at = start + timedelta(milliseconds=rng.randint(200, 600))
    for page in readable:
        purposes = ["page-check"] + ["vision-check" for image in page.images if image.alt]
        for purpose in purposes:
            call = claude_call(rng, run_id, purpose, at)
            calls.append(call)
            at = at + timedelta(milliseconds=(call.duration_ms or 0) + rng.randint(50, 250))
    if run.kind == "ai-failed":
        calls.append(claude_call(rng, run_id, "page-check", at, failed=True))
        at += timedelta(seconds=1)
    for _ in range(run.chats):
        at += timedelta(minutes=rng.randint(2, 9))
        for _ in range(rng.randint(2, 3)):
            call = claude_call(rng, run_id, "agent", at)
            calls.append(call)
            at = at + timedelta(milliseconds=(call.duration_ms or 0) + rng.randint(100, 300))
    return calls


async def save_site(session: AsyncSession, crawled: Crawled) -> None:
    plan = crawled.plan
    session.add(
        Site(
            name=plan.name,
            site_url=crawled.site_url,
            sitemap_url=crawled.sitemap_url,
            favicon_url=crawled.favicon_url or "",
            created_at=utc(plan.added),
        )
    )
    await session.flush()


async def save_run(session: AsyncSession, crawled: Crawled, index: int, rng: random.Random) -> str:
    plan = crawled.plan
    run = plan.runs[index]
    started = utc(run.at)

    if run.kind == "failed":
        session.add(
            Run(
                sitemap_url=crawled.sitemap_url,
                status="failed",
                error=run.error,
                started_at=started,
                finished_at=started + timedelta(milliseconds=rng.randint(180, 900)),
            )
        )
        await session.flush()
        return f"{plan.name} {run.at[:10]}: failed"

    pages = run_pages(crawled, index, run)
    finished = started + timedelta(milliseconds=rng.randint(550, 2100))
    ai_status = {"full": "finished", "code": None, "ai-stopped": "stopped", "ai-failed": "failed"}[
        run.kind
    ]
    row = Run(
        sitemap_url=crawled.sitemap_url,
        status="finished",
        started_at=started,
        finished_at=finished,
        page_count=len(pages),
        failed_count=sum(1 for page in pages if page.error),
        ai_status=ai_status,
    )
    session.add(row)
    await session.flush()

    page_rows = [page_row(row.id, position, page) for position, page in enumerate(pages)]
    for page in page_rows:
        page.fetched_at = started
    rows_by_url = {page.url: page for page in page_rows}

    latest = index == max(i for i, r in enumerate(plan.runs) if r.kind != "failed")
    chosen = run_findings(crawled, index, run, pages)
    for finding, issue in chosen:
        saved = finding_row(row.id, finding)
        saved.status = review_status(rng, plan, issue, latest)
        saved.created_at = finished
        rows_by_url[finding.page_url].findings.append(saved)
    session.add_all(page_rows)
    session.add_all(ai_calls(rng, row.id, run, pages, finished))
    await session.flush()
    return f"{plan.name} {run.at[:10]}: {run.kind}, {len(pages)} pages, {len(chosen)} findings"


async def seed(url: str, base: str) -> None:
    settings = get_settings()
    rng = random.Random(20261124)
    async with httpx.AsyncClient(
        timeout=settings.http_timeout_seconds, follow_redirects=True
    ) as client:
        crawled = [await crawl(client, base, plan, settings.max_pages) for plan in SITES]

    engine = create_async_engine(url)
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    async with sessions() as session:
        await session.execute(delete(Site))
        for site in crawled:
            await save_site(session, site)
        timeline = sorted(
            (
                (utc(run.at), site, index)
                for site in crawled
                for index, run in enumerate(site.plan.runs)
            ),
            key=lambda item: item[0],
        )
        for _, site, index in timeline:
            print(await save_run(session, site, index, rng))
        await session.commit()
    await engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Load the demo sites and their run history into a database with no runs."
    )
    parser.add_argument(
        "--site", default="http://localhost:8080/", help="Where the demo sites are served."
    )
    args = parser.parse_args()

    url = get_settings().database_url
    name = make_url(url).database
    migrate()
    if asyncio.run(has_runs(url)):
        sys.exit(f"{name} already has runs, so the demo data is not loaded again.")
    asyncio.run(seed(url, args.site))
    print(f"Done: {name} now holds the demo sites and their run history.")


if __name__ == "__main__":
    main()

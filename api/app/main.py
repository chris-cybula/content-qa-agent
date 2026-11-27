# API entry point
# FastAPI app and every endpoint: sites, crawl, runs (incl. deleting and stopping), pages, findings, AI checks, chat, reports, budget.
# Requests from other websites or other host names are refused before they reach an endpoint.

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

import httpx
from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, HttpUrl
from sqlalchemy import select, update
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.middleware.base import RequestResponseEndpoint

from app.agent import ChatRequest, ChatResponse, run_agent
from app.ai_checks import (
    ALL_AI_CHECKS,
    AiCheck,
    AiCheckResult,
    checks_in_flight,
    run_ai_checks,
)
from app.budget import MonthlyBudget, monthly_budget
from app.calls import RunCalls, list_run_calls
from app.checks import FindingData, run_code_checks
from app.claude import GuardedClaude, get_guarded_claude
from app.config import Settings, get_settings
from app.db import get_session
from app.findings import FindingStatus, SavedFinding, list_findings, set_finding_status
from app.http_client import get_http_client
from app.pages import PageData, fetch_pages
from app.report import Theme, findings_html, report_filename
from app.request_guard import refusal_reason
from app.runs import (
    PageSummary,
    RunBusyError,
    RunDetail,
    RunSummary,
    count_runs,
    delete_run,
    fail_run,
    finish_run,
    get_run_detail,
    get_sitemap_url,
    list_page_summaries,
    list_run_summaries,
    start_run,
)
from app.sitemap import SitemapError, read_sitemap
from app.sites import SavedSite, SiteExistsError, add_site, delete_site, list_sites, update_site
from app.tables import Run, Site
from app.tracing import shutdown_tracing


def show_app_logs() -> None:
    app_logger = logging.getLogger("app")
    if not app_logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(levelname)-9s %(message)s"))
        app_logger.addHandler(handler)
    app_logger.setLevel(logging.INFO)


show_app_logs()


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    yield
    shutdown_tracing()


app = FastAPI(title="Content QA Agent API", lifespan=lifespan)

logger = logging.getLogger(__name__)


@app.middleware("http")
async def refuse_other_websites(request: Request, call_next: RequestResponseEndpoint) -> Response:
    reason = refusal_reason(request.headers, get_settings().api_allowed_hosts)
    if reason is not None:
        logger.warning("Refused %s %s: %s", request.method, request.url.path, reason)
        return JSONResponse(status_code=403, content={"detail": reason})
    return await call_next(request)


@app.exception_handler(ConnectionRefusedError)
@app.exception_handler(OperationalError)
async def database_unreachable(_request: Request, _error: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=503,
        content={
            "detail": "The database isn't reachable. Is Postgres running? Try: docker compose up -d"
        },
    )


class HealthResponse(BaseModel):
    status: str


class CrawlRequest(BaseModel):
    sitemap_url: HttpUrl

    ai_checks: bool = False


class NewRun(BaseModel):
    run_id: int

    ai_checks: bool


class CrawlResponse(BaseModel):
    run_id: int

    sitemap_url: str

    count: int

    failed: int

    finding_count: int

    max_pages: int

    pages: list[PageData]

    findings: list[FindingData]


@app.get("/health")
async def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.get("/budget")
async def budget(
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> MonthlyBudget:
    return await monthly_budget(session, settings.claude_monthly_budget_usd)


class NewSite(BaseModel):
    url: HttpUrl

    name: str | None = None


@app.get("/sites")
async def sites(
    session: Annotated[AsyncSession, Depends(get_session)],
    client: Annotated[httpx.AsyncClient, Depends(get_http_client)],
) -> list[SavedSite]:
    return await list_sites(session, client)


@app.post("/sites", status_code=201)
async def new_site(
    body: NewSite,
    session: Annotated[AsyncSession, Depends(get_session)],
    client: Annotated[httpx.AsyncClient, Depends(get_http_client)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> SavedSite:
    try:
        return await add_site(session, client, str(body.url), body.name, settings.max_pages)
    except SiteExistsError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except SitemapError as error:
        raise HTTPException(
            status_code=422, detail=f"The sitemap couldn't be read: {error}"
        ) from error


@app.patch("/sites/{site_id}")
async def edit_site(
    site_id: int,
    body: NewSite,
    session: Annotated[AsyncSession, Depends(get_session)],
    client: Annotated[httpx.AsyncClient, Depends(get_http_client)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> SavedSite:
    try:
        updated = await update_site(
            session,
            client,
            site_id,
            str(body.url),
            body.name,
            settings.max_pages,
            set(checks_in_flight),
        )
    except (SiteExistsError, RunBusyError) as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except SitemapError as error:
        raise HTTPException(
            status_code=422, detail=f"The sitemap couldn't be read: {error}"
        ) from error
    if updated is None:
        raise HTTPException(status_code=404, detail=f"No site with id {site_id}")
    return updated


@app.delete("/sites/{site_id}", status_code=204)
async def remove_site(site_id: int, session: Annotated[AsyncSession, Depends(get_session)]) -> None:
    try:
        deleted = await delete_site(session, site_id, set(checks_in_flight))
    except RunBusyError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    if not deleted:
        raise HTTPException(status_code=404, detail=f"No site with id {site_id}")


@app.post("/crawl")
async def crawl(
    body: CrawlRequest,
    client: Annotated[httpx.AsyncClient, Depends(get_http_client)],
    settings: Annotated[Settings, Depends(get_settings)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> CrawlResponse:
    run = await start_run(session, str(body.sitemap_url), queues_ai_checks(body, settings))
    return await crawl_run(session, client, settings, run)


def queues_ai_checks(body: CrawlRequest, settings: Settings) -> bool:
    return body.ai_checks and settings.anthropic_key() is not None


@app.post("/runs")
async def new_run(
    body: CrawlRequest,
    settings: Annotated[Settings, Depends(get_settings)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> NewRun:
    ai_checks = queues_ai_checks(body, settings)
    run = await start_run(session, str(body.sitemap_url), ai_checks)
    return NewRun(run_id=run.id, ai_checks=ai_checks)


@app.post("/runs/{run_id}/crawl")
async def crawl_saved_run(
    run_id: int,
    client: Annotated[httpx.AsyncClient, Depends(get_http_client)],
    settings: Annotated[Settings, Depends(get_settings)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> CrawlResponse:
    run = await session.get(Run, run_id)
    if run is None:
        raise HTTPException(status_code=404, detail=f"No run with id {run_id}")
    if run.status != "running" or run.finished_at is not None:
        raise HTTPException(status_code=409, detail=f"Run {run_id} has already been crawled")
    return await crawl_run(session, client, settings, run)


async def crawl_run(
    session: AsyncSession, client: httpx.AsyncClient, settings: Settings, run: Run
) -> CrawlResponse:
    try:
        urls = await read_sitemap(client, run.sitemap_url, settings.max_pages)
    except SitemapError as error:
        await fail_run(session, run, str(error))
        raise HTTPException(status_code=502, detail=str(error)) from error

    pages = await fetch_pages(client, urls, settings.crawl_concurrency)

    findings = await run_code_checks(
        client, pages, settings.crawl_concurrency, settings.check_external_links
    )

    await finish_run(session, run, pages, findings)

    return CrawlResponse(
        run_id=run.id,
        sitemap_url=run.sitemap_url,
        count=run.page_count,
        failed=run.failed_count,
        finding_count=len(findings),
        max_pages=settings.max_pages,
        pages=pages,
        findings=findings,
    )


class RunCount(BaseModel):
    total: int


@app.get("/runs")
async def runs(
    session: Annotated[AsyncSession, Depends(get_session)],
    limit: Annotated[int, Query(ge=1, le=500)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
    sitemap_url: str | None = None,
    saved_sites: bool = False,
) -> list[RunSummary]:
    return await list_run_summaries(session, limit, offset, sitemap_url, saved_sites)


@app.get("/runs/count")
async def run_count(
    session: Annotated[AsyncSession, Depends(get_session)],
    sitemap_url: str | None = None,
    saved_sites: bool = False,
) -> RunCount:
    return RunCount(total=await count_runs(session, sitemap_url, saved_sites))


@app.get("/runs/{run_id}")
async def run_detail(
    run_id: int, session: Annotated[AsyncSession, Depends(get_session)]
) -> RunDetail:
    detail = await get_run_detail(session, run_id)
    if detail is None:
        raise HTTPException(status_code=404, detail=f"No run with id {run_id}")
    return detail


@app.delete("/runs/{run_id}", status_code=204)
async def remove_run(run_id: int, session: Annotated[AsyncSession, Depends(get_session)]) -> None:
    if run_id in checks_in_flight:
        raise HTTPException(status_code=409, detail=f"Run {run_id} is still stopping")
    try:
        deleted = await delete_run(session, run_id)
    except RunBusyError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    if not deleted:
        raise HTTPException(status_code=404, detail=f"No run with id {run_id}")


@app.post("/runs/{run_id}/ai-checks")
async def ai_checks(
    run_id: int,
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
    client: Annotated[httpx.AsyncClient, Depends(get_http_client)],
    claude: Annotated[GuardedClaude, Depends(get_guarded_claude)],
    checks: Annotated[
        tuple[AiCheck, ...], Query(description="Which AI checks to run; both when left out.")
    ] = ALL_AI_CHECKS,
) -> AiCheckResult:
    sitemap_url = await get_sitemap_url(session, run_id)
    if sitemap_url is None:
        raise HTTPException(status_code=404, detail=f"No run with id {run_id}")

    try:
        brand_guide = settings.read_brand_guide(sitemap_url)
    except OSError as error:
        setting = "BRAND_GUIDES" if settings.site_brand_guide(sitemap_url) else "BRAND_GUIDE_FILE"
        raise HTTPException(status_code=500, detail=f"Can't read {setting}: {error}") from error

    result = await run_ai_checks(session, claude, client, run_id, brand_guide, checks)
    if result is None:
        raise HTTPException(status_code=404, detail=f"No run with id {run_id}")
    return result


@app.post("/runs/{run_id}/stop", status_code=204)
async def stop_run(run_id: int, session: Annotated[AsyncSession, Depends(get_session)]) -> None:
    run = await session.get(Run, run_id)
    if run is None:
        raise HTTPException(status_code=404, detail=f"No run with id {run_id}")
    stopped = await session.execute(
        update(Run)
        .where(Run.id == run_id, Run.ai_status.in_(("queued", "running")))
        .values(ai_status="stopped")
        .returning(Run.id)
    )
    if stopped.scalar_one_or_none() is None:
        raise HTTPException(status_code=409, detail=f"Run {run_id} has no AI checks left to stop")
    await session.commit()


@app.get("/runs/{run_id}/calls")
async def run_calls(
    run_id: int, session: Annotated[AsyncSession, Depends(get_session)]
) -> RunCalls:
    calls = await list_run_calls(session, run_id)
    if calls is None:
        raise HTTPException(status_code=404, detail=f"No run with id {run_id}")
    return calls


@app.get("/runs/{run_id}/findings")
async def run_findings(
    run_id: int,
    session: Annotated[AsyncSession, Depends(get_session)],
    page_id: int | None = None,
    status: FindingStatus | None = None,
) -> list[SavedFinding]:
    findings = await list_findings(session, run_id, page_id, status)
    if findings is None:
        raise HTTPException(status_code=404, detail=f"No run with id {run_id}")
    return findings


@app.get("/runs/{run_id}/pages")
async def run_pages(
    run_id: int, session: Annotated[AsyncSession, Depends(get_session)]
) -> list[PageSummary]:
    pages = await list_page_summaries(session, run_id)
    if pages is None:
        raise HTTPException(status_code=404, detail=f"No run with id {run_id}")
    return pages


class ReviewRequest(BaseModel):
    status: FindingStatus


@app.patch("/findings/{finding_id}")
async def review_finding(
    finding_id: int,
    body: ReviewRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> SavedFinding:
    finding = await set_finding_status(session, finding_id, body.status)
    if finding is None:
        raise HTTPException(status_code=404, detail=f"No finding with id {finding_id}")
    return finding


@app.post("/runs/{run_id}/chat")
async def chat(
    run_id: int,
    body: ChatRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
    claude: Annotated[GuardedClaude, Depends(get_guarded_claude)],
) -> ChatResponse:
    result = await run_agent(session, claude, run_id, body.messages)
    if result is None:
        raise HTTPException(status_code=404, detail=f"No run with id {run_id}")
    return result


@app.get("/runs/{run_id}/report")
async def run_report(
    run_id: int,
    session: Annotated[AsyncSession, Depends(get_session)],
    include_rejected: bool = False,
    theme: Theme | None = None,
) -> Response:
    detail = await get_run_detail(session, run_id)
    findings = await list_findings(session, run_id)
    if detail is None or findings is None:
        raise HTTPException(status_code=404, detail=f"No run with id {run_id}")
    site = await session.scalar(select(Site).where(Site.sitemap_url == detail.sitemap_url))

    headers = {"Content-Disposition": f'attachment; filename="{report_filename(detail)}"'}
    return Response(
        findings_html(
            detail,
            findings,
            include_rejected,
            theme,
            site.name if site else None,
            site.favicon_url if site else None,
        ),
        media_type="text/html; charset=utf-8",
        headers=headers,
    )

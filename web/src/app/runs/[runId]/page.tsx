import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Suspense } from "react";

import { Disclosure } from "@/components/disclosure";
import {
  IconArrowLeft,
  IconCode,
  IconDownload,
  IconExternal,
  IconFilter,
  IconSparkle,
} from "@/components/icons";
import { SiteMark } from "@/components/marks";
import { MoreLink } from "@/components/more-link";
import {
  aiChecksBusy,
  type Finding,
  getBudget,
  getFindings,
  getRun,
  getRunCalls,
  getRunPages,
  NotFoundError,
  type PageSummary,
  runFailed,
  type RunSummary,
  type Severity,
} from "@/lib/api";
import { getSites, hostOf, type Site, siteForSitemap } from "@/lib/sites";
import {
  formatCost,
  formatCount,
  formatDate,
  formatDuration,
  plural,
  reportFilename,
  runDurationMs,
  sitePath,
} from "@/lib/format";
import { type RunFilters, readFilters, runHref, type SearchQuery } from "@/lib/run-filters";
import { categories, categoryNames, ruleCategory, ruleImportance, ruleSource } from "@/lib/rules";

import { DeleteRun } from "./delete-run";
import { FindingCard } from "./finding-card";
import { FindingSelects } from "./finding-selects";
import { RunWait } from "./run-wait";

export const metadata: Metadata = { title: "Run" };

const pageSize = 10;

const severityOrder: Record<Severity, number> = { high: 0, medium: 1, low: 2 };

type FilterItem = {
  key: string;
  label: string;
  suffix?: string;
  count?: number;
  icon?: "code" | "ai";
  href: string;
  active: boolean;
};

function siteUrlOf(sitemapUrl: string, site: Site | undefined): string {
  if (site) {
    return site.siteUrl;
  }
  try {
    return `${new URL(sitemapUrl).origin}/`;
  } catch {
    return sitemapUrl;
  }
}

function RunHeader({
  run,
  name,
  site,
  busy,
  fromAll,
}: {
  run: RunSummary;
  name: string;
  site: Site | undefined;
  busy: boolean;
  fromAll: boolean;
}) {
  return (
    <header className="run-header">
      <div className="run-header__text">
        <div className="run-header__title-row">
          <SiteMark faviconUrl={site?.faviconUrl ?? null} size={28} className="run-header__mark" />
          <h1 className="run-header__title">{name}</h1>
        </div>
        <p className="run-header__meta">{formatDate(run.started_at)}</p>
      </div>
      {!busy && <RunActions run={run} site={site} fromAll={fromAll} />}
    </header>
  );
}

function RunActions({
  run,
  site,
  fromAll,
}: {
  run: RunSummary;
  site: Site | undefined;
  fromAll: boolean;
}) {
  const deleteRun = (
    <DeleteRun
      runId={run.id}
      siteId={fromAll ? null : (site?.id ?? null)}
      startedAt={formatDate(run.started_at)}
    />
  );

  if (runFailed(run)) {
    return <div className="run-header__actions">{deleteRun}</div>;
  }

  return (
    <div className="run-header__actions">
      <a
        className="button button--secondary run-header__action"
        href={siteUrlOf(run.sitemap_url, site)}
        target="_blank"
        rel="noopener noreferrer"
        aria-label="Open the site in a new tab"
      >
        <IconExternal className="button__icon button__icon--muted" />
        <span className="run-header__label">Open site</span>
        <span className="run-header__short">Site</span>
      </a>
      <Link
        className="button button--secondary run-header__action"
        href={fromAll ? `/runs/${run.id}/chat?from=all` : `/runs/${run.id}/chat`}
        aria-label="Chat about this run"
      >
        <IconSparkle className="button__icon button__icon--ai" />
        <span className="run-header__label">Chat about this run</span>
        <span className="run-header__short">Chat</span>
      </Link>
      <a
        className="button button--secondary run-header__action"
        href={`/runs/${run.id}/report?download=1`}
        download={reportFilename(run.started_at)}
        aria-label="Download the HTML report"
      >
        <IconDownload className="button__icon button__icon--muted" />
        <span className="run-header__label">Download report</span>
        <span className="run-header__short">Save</span>
      </a>
      {deleteRun}
    </div>
  );
}

function RunStats({ run, findings }: { run: RunSummary; findings: Finding[] }) {
  const approved = findings.filter((finding) => finding.status === "approved").length;
  const rejected = findings.filter((finding) => finding.status === "rejected").length;

  return (
    <dl className="run-stats">
      <div className="stat-card">
        <dt className="stat-card__label">Pages</dt>
        <dd className="stat-card__value">{run.page_count}</dd>
        <dd className="stat-card__detail">{run.failed_count} failed</dd>
      </div>
      <div className="stat-card">
        <dt className="stat-card__label">
          <span className="stat-card__dot stat-card__dot--open" aria-hidden="true" />
          Open
        </dt>
        <dd className="stat-card__value">{run.open_count}</dd>
        <dd className="stat-card__detail">of {plural(run.finding_count, "finding")}</dd>
      </div>
      <div className="stat-card">
        <dt className="stat-card__label">
          <span className="stat-card__dot stat-card__dot--approved" aria-hidden="true" />
          Approved
        </dt>
        <dd className="stat-card__value">{approved}</dd>
        <dd className="stat-card__detail">{approved === 1 ? "real problem" : "real problems"}</dd>
      </div>
      <div className="stat-card">
        <dt className="stat-card__label">
          <span className="stat-card__dot stat-card__dot--rejected" aria-hidden="true" />
          Rejected
        </dt>
        <dd className="stat-card__value">{rejected}</dd>
        <dd className="stat-card__detail">{rejected === 1 ? "false alarm" : "false alarms"}</dd>
      </div>
      <div className="stat-card">
        <dt className="stat-card__label">AI cost</dt>
        <dd className="stat-card__value">{formatCost(run.cost_usd)}</dd>
        <dd className="stat-card__detail">{plural(run.claude_calls, "AI call")}</dd>
      </div>
      <div className="stat-card">
        <dt className="stat-card__label">Duration</dt>
        <dd className="stat-card__value">{formatDuration(runDurationMs(run))}</dd>
        <dd className="stat-card__detail">
          {run.ai_duration_ms > 0 ? `AI ${formatDuration(run.ai_duration_ms)}` : "No AI time"}
        </dd>
      </div>
    </dl>
  );
}

function FilterGroup({
  label,
  items,
  className,
}: {
  label: string;
  items: FilterItem[];
  className: string;
}) {
  return (
    <nav className={`filter-group ${className}`} aria-label={label}>
      {items.map((item) => (
        <Link
          className={`filter-group__item${item.active ? " filter-group__item--active" : ""}`}
          key={item.key}
          href={item.href}
          scroll={false}
          aria-current={item.active ? "true" : undefined}
        >
          {item.icon === "code" && <IconCode size={14} className="filter-group__icon" />}
          {item.icon === "ai" && <IconSparkle size={14} className="filter-group__icon" />}
          <span className="filter-group__label">
            {item.label}
            {item.suffix && <span className="filter-group__suffix">{item.suffix}</span>}
          </span>
          {item.count !== undefined && (
            <span className="filter-group__count" title={String(item.count)}>
              {formatCount(item.count)}
            </span>
          )}
        </Link>
      ))}
    </nav>
  );
}

type Skip = "status" | "source" | null;

function matches(finding: Finding, filters: RunFilters, skip: Skip): boolean {
  if (skip !== "status" && filters.status !== "all" && finding.status !== filters.status) {
    return false;
  }
  if (
    skip !== "source" &&
    filters.source !== "all" &&
    ruleSource(finding.rule) !== filters.source
  ) {
    return false;
  }
  if (filters.group && ruleCategory(finding.rule) !== filters.group) {
    return false;
  }
  return filters.pageId === undefined || finding.page_id === filters.pageId;
}

function FindingsSection({
  runId,
  sitemapUrl,
  findings,
  pages,
  filters,
}: {
  runId: number;
  sitemapUrl: string;
  findings: Finding[];
  pages: PageSummary[];
  filters: RunFilters;
}) {
  const byStatus = findings.filter((finding) => matches(finding, filters, "status"));
  const bySource = findings.filter((finding) => matches(finding, filters, "source"));
  const shown = findings
    .filter((finding) => matches(finding, filters, null))
    .sort(
      (a, b) =>
        ruleImportance(a.rule) - ruleImportance(b.rule) ||
        severityOrder[a.severity] - severityOrder[b.severity],
    );
  const visible = filters.showAll ? shown : shown.slice(0, pageSize);
  const hidden = shown.length - visible.length;
  const openCount = byStatus.filter((finding) => finding.status === "open").length;
  const href = (change: Partial<RunFilters>) =>
    runHref(runId, { ...filters, showAll: false, ...change });

  const statusItems: FilterItem[] = (["open", "approved", "rejected", "all"] as const).map(
    (status) => ({
      key: status,
      label: status === "all" ? "All" : status[0].toUpperCase() + status.slice(1),
      count:
        status === "all"
          ? byStatus.length
          : byStatus.filter((finding) => finding.status === status).length,
      href: href({ status }),
      active: filters.status === status,
    }),
  );
  const sourceItems: FilterItem[] = [
    {
      key: "all",
      label: "All",
      suffix: " sources",
      href: href({ source: "all" }),
      active: filters.source === "all",
    },
    ...(["code", "ai"] as const).map((source) => ({
      key: source,
      label: source === "ai" ? "AI" : "Code",
      icon: source,
      count: bySource.filter((finding) => ruleSource(finding.rule) === source).length,
      href: href({ source }),
      active: filters.source === source,
    })),
  ];
  const groups = categories
    .filter((category) => findings.some((finding) => ruleCategory(finding.rule) === category))
    .map((category) => ({ id: category, name: categoryNames[category] }));
  const statusWord = filters.status === "all" ? "" : ` ${filters.status}`;

  return (
    <section className="findings" id="findings" aria-labelledby="findings-title">
      <div className="findings__head">
        <div className="findings__heading">
          <h2 className="findings__title" id="findings-title">
            Findings
          </h2>
          <span className="findings__count">
            {openCount} open of {byStatus.length}
          </span>
        </div>
      </div>
      <div className="findings__filters">
        <span className="findings__filters-label" aria-hidden="true">
          Source
        </span>
        <FilterGroup label="Source" items={sourceItems} className="findings__source" />
        <Disclosure
          className="findings__more-filters"
          buttonClassName="findings__more-button"
          panelClassName="findings__more-panel"
          label={
            <>
              <IconFilter size={12} />
              Group, page
            </>
          }
        >
          <FindingSelects
            runId={runId}
            filters={filters}
            groups={groups}
            pages={pages.map((page) => ({ id: page.id, path: sitePath(page.url, sitemapUrl) }))}
          />
        </Disclosure>
        <FilterGroup label="Review status" items={statusItems} className="findings__status" />
      </div>
      {visible.length === 0 ? (
        <p className="findings__empty">
          {findings.length === 0 ? "No findings in this run." : "No findings match these filters. "}
          {findings.length > 0 && (
            <Link
              className="findings__reset"
              href={runHref(runId, { status: "all", source: "all", fromAll: filters.fromAll })}
              scroll={false}
            >
              Show every finding
            </Link>
          )}
        </p>
      ) : (
        <div className="findings__list">
          {visible.map((finding) => (
            <FindingCard finding={finding} sitemapUrl={sitemapUrl} key={finding.id} />
          ))}
        </div>
      )}
      {hidden > 0 && (
        <MoreLink href={runHref(runId, { ...filters, showAll: true })}>
          Show {hidden} more{statusWord} {hidden === 1 ? "finding" : "findings"}
        </MoreLink>
      )}
    </section>
  );
}

async function RunView({
  params,
  searchParams,
}: {
  params: Promise<{ runId: string }>;
  searchParams: Promise<SearchQuery>;
}) {
  const { runId } = await params;
  const id = Number(runId);
  if (!Number.isInteger(id) || id <= 0) {
    notFound();
  }
  const filters = readFilters(await searchParams);

  let run: RunSummary;
  let pages: PageSummary[];
  let findings: Finding[];
  try {
    [run, pages, findings] = await Promise.all([getRun(id), getRunPages(id), getFindings(id)]);
  } catch (error) {
    if (error instanceof NotFoundError) {
      notFound();
    }
    throw error;
  }

  const site = siteForSitemap(await getSites(), run.sitemap_url);
  const name = site?.name ?? hostOf(run.sitemap_url);

  const fromAll = filters.fromAll === true;
  const backToSite = site !== undefined && !fromAll;
  const crawling = run.status === "running";
  const aiBusy = aiChecksBusy(run);
  const backLink = (
    <Link className="back-link" href={backToSite ? `/sites/${site.id}` : "/"}>
      <IconArrowLeft size={14} />
      {backToSite ? "Runs" : "All runs"}
    </Link>
  );

  if (crawling || aiBusy) {
    const budget = await getBudget().catch(() => null);
    return (
      <>
        {backLink}
        <RunHeader run={run} name={name} site={site} busy fromAll={fromAll} />
        <RunWait
          runId={run.id}
          stoppedHref={backToSite ? `/sites/${site.id}` : "/"}
          crawling={crawling}
          canStop={run.ai_status === "queued" || run.ai_status === "running"}
          calls={run.claude_calls}
          claudeMs={run.ai_duration_ms}
          costUsd={run.cost_usd}
          budget={budget}
        />
      </>
    );
  }

  const failure = runFailed(run) ? await failureMessage(run) : null;

  return (
    <>
      {backLink}
      <RunHeader run={run} name={name} site={site} busy={false} fromAll={fromAll} />
      {failure !== null ? (
        <p className="run-alert" role="status">
          {failure}
        </p>
      ) : (
        <>
          <RunStats run={run} findings={findings} />
          <FindingsSection
            runId={id}
            sitemapUrl={run.sitemap_url}
            findings={findings}
            pages={pages}
            filters={filters}
          />
        </>
      )}
    </>
  );
}

async function failureMessage(run: RunSummary): Promise<string> {
  if (run.status === "failed") {
    return `The crawl failed: ${run.error ?? "the API gave no reason."}`;
  }
  if (run.ai_status === "stopped") {
    return "The run was stopped before the AI checks finished.";
  }
  const { calls } = await getRunCalls(run.id).catch(() => ({ calls: [] }));
  const failedCall = calls.findLast((call) => call.error);
  return `The AI checks failed: ${failedCall?.error ?? "the API gave no reason."}`;
}

export default function RunPage({ params, searchParams }: PageProps<"/runs/[runId]">) {
  return (
    <div className="run-page">
      <Suspense fallback={null}>
        <RunView params={params} searchParams={searchParams} />
      </Suspense>
    </div>
  );
}

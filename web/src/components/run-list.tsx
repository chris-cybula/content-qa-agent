import Link from "next/link";

import { RunStatusBadge } from "@/components/badge";
import { IconChevronRight } from "@/components/icons";
import { SiteMark } from "@/components/marks";
import { MoreLink } from "@/components/more-link";
import { RefreshWhileBusy } from "@/components/refresh-while-busy";
import { aiChecksBusy, type RunSummary, runsPageSize } from "@/lib/api";
import { type Site, siteLabel } from "@/lib/sites";
import { formatCost, formatDate, formatDuration, runDurationMs } from "@/lib/format";

type RunView = {
  run: RunSummary;
  name: string;
  faviconUrl: string | null;
  meta: string | null;
  withSite: boolean;
  duration: string;
};

function runView(run: RunSummary, withSite: boolean, sites: Site[]): RunView {
  const { name, faviconUrl } = siteLabel(sites, run.sitemap_url);
  const date = formatDate(run.started_at);
  return {
    run,
    name: withSite ? name : date,
    faviconUrl,
    meta: withSite ? date : null,
    withSite,
    duration: formatDuration(runDurationMs(run)),
  };
}

function runHref(run: RunSummary, withSite: boolean): string {
  return withSite ? `/runs/${run.id}?from=all` : `/runs/${run.id}`;
}

function FindingsCount({ run }: { run: RunSummary }) {
  if (run.status === "failed" && run.finding_count === 0) {
    return <span className="runs-table__muted">—</span>;
  }
  return (
    <span
      className={`runs-table__findings${run.open_count === 0 ? " runs-table__findings--none" : ""}`}
    >
      <span className="runs-table__open">{run.open_count} open</span>
      <span className="runs-table__total">/ {run.finding_count}</span>
    </span>
  );
}

function RunsTable({ views, withSite }: { views: RunView[]; withSite: boolean }) {
  return (
    <div className="runs-table">
      <table className="runs-table__table">
        <thead>
          <tr className="runs-table__head">
            <th
              className={`runs-table__heading runs-table__heading--${withSite ? "site" : "first-date"}`}
              scope="col"
            >
              {withSite ? "Site" : "Started"}
            </th>
            {withSite && (
              <th className="runs-table__heading runs-table__heading--started" scope="col">
                Started
              </th>
            )}
            <th className="runs-table__heading runs-table__heading--status" scope="col">
              Status
            </th>
            <th className="runs-table__heading runs-table__heading--pages" scope="col">
              Pages
            </th>
            <th className="runs-table__heading runs-table__heading--findings" scope="col">
              Findings
            </th>
            <th className="runs-table__heading runs-table__heading--cost" scope="col">
              AI cost
            </th>
            <th className="runs-table__heading runs-table__heading--duration" scope="col">
              Duration
            </th>
            <th className="runs-table__heading runs-table__heading--go" scope="col">
              <span className="visually-hidden">Open</span>
            </th>
          </tr>
        </thead>
        <tbody>
          {views.map(({ run, name, faviconUrl, duration }) => (
            <tr className="runs-table__row runs-table__row--link" key={run.id}>
              <td className="runs-table__cell runs-table__cell--site">
                <span className="runs-table__site">
                  {withSite && <SiteMark faviconUrl={faviconUrl} />}
                  <span className="runs-table__names">
                    <Link
                      className="runs-table__name runs-table__link"
                      href={runHref(run, withSite)}
                    >
                      {name}
                    </Link>
                  </span>
                </span>
              </td>
              {withSite && (
                <td className="runs-table__cell runs-table__cell--date">
                  {formatDate(run.started_at)}
                </td>
              )}
              <td className="runs-table__cell">
                <RunStatusBadge run={run} />
              </td>
              <td className="runs-table__cell runs-table__cell--number">{run.page_count}</td>
              <td className="runs-table__cell runs-table__cell--number">
                <FindingsCount run={run} />
              </td>
              <td className="runs-table__cell runs-table__cell--number">
                {formatCost(run.cost_usd)}
              </td>
              <td
                className={`runs-table__cell runs-table__cell--number${run.status === "running" ? " runs-table__cell--running" : ""}`}
              >
                {duration}
              </td>
              <td className="runs-table__cell runs-table__cell--go">
                <IconChevronRight className="runs-table__chevron" />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function RunCard({ view }: { view: RunView }) {
  const { run, name, faviconUrl, meta, withSite, duration } = view;
  return (
    <Link className="run-card run-card--link" href={runHref(run, withSite)}>
      <span className="run-card__top">
        {withSite && <SiteMark faviconUrl={faviconUrl} />}
        <span className="run-card__name">{name}</span>
        <RunStatusBadge run={run} />
      </span>
      {meta && <span className="run-card__meta">{meta}</span>}
      <span className="run-card__stats">
        <span className="run-card__stat">
          <span className="run-card__label">Pages</span>
          <span className="run-card__value">{run.page_count}</span>
        </span>
        <span className={`run-card__stat${run.open_count === 0 ? " run-card__stat--muted" : ""}`}>
          <span className="run-card__label">Open</span>
          <span className="run-card__value">
            {run.open_count} / {run.finding_count}
          </span>
        </span>
        <span className="run-card__stat">
          <span className="run-card__label">AI cost</span>
          <span className="run-card__value">{formatCost(run.cost_usd)}</span>
        </span>
        <span className="run-card__stat">
          <span className="run-card__label">Time</span>
          <span className="run-card__value">{duration}</span>
        </span>
      </span>
    </Link>
  );
}

function RunCards({ views }: { views: RunView[] }) {
  return (
    <ul className="run-cards">
      {views.map((view) => (
        <li key={view.run.id}>
          <RunCard view={view} />
        </li>
      ))}
    </ul>
  );
}

export function MoreRuns({ shown, total, href }: { shown: number; total: number; href: string }) {
  const left = total - shown;
  if (left <= 0) {
    return null;
  }
  const next = Math.min(left, runsPageSize);
  return (
    <MoreLink href={href}>
      Show {next} more {next === 1 ? "run" : "runs"}
    </MoreLink>
  );
}

export function RunList({
  runs,
  sites,
  withSite = true,
}: {
  runs: RunSummary[];
  sites: Site[];
  withSite?: boolean;
}) {
  const views = runs.map((run) => runView(run, withSite, sites));
  const busy = runs.some((run) => run.status === "running" || aiChecksBusy(run));
  return (
    <>
      <RefreshWhileBusy busy={busy} />
      <RunsTable views={views} withSite={withSite} />
      <RunCards views={views} />
    </>
  );
}

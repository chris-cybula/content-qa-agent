import type { RunSummary } from "@/lib/api";

const dateFormat = new Intl.DateTimeFormat("en-GB", {
  day: "numeric",
  month: "short",
  year: "numeric",
  hour: "2-digit",
  minute: "2-digit",
  timeZone: "Europe/London",
});

const monthFormat = new Intl.DateTimeFormat("en-GB", { month: "long", timeZone: "UTC" });

const dayMonthFormat = new Intl.DateTimeFormat("en-GB", {
  day: "numeric",
  month: "short",
  timeZone: "UTC",
});

export function formatDate(iso: string): string {
  return dateFormat.format(new Date(iso));
}

const filenameDateFormat = new Intl.DateTimeFormat("en-GB", {
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
  timeZone: "Europe/London",
});

export function reportFilename(iso: string): string {
  const part = Object.fromEntries(
    filenameDateFormat.formatToParts(new Date(iso)).map(({ type, value }) => [type, value]),
  );
  return `report-${part.year}-${part.month}-${part.day}.html`;
}

export function formatMonthName(month: string): string {
  const [year, monthNumber] = month.split("-").map(Number);
  return monthFormat.format(new Date(Date.UTC(year, monthNumber - 1, 1)));
}

export function formatDayMonth(isoDate: string): string {
  return dayMonthFormat.format(new Date(`${isoDate}T00:00:00Z`));
}

export function formatCost(usd: string | number): string {
  const value = Number(usd);
  if (value === 0) {
    return "$0";
  }
  return `$${value.toFixed(4)}`;
}

export function formatUsd(value: number): string {
  return `$${value.toFixed(2)}`;
}

export function formatUsdShort(value: number): string {
  return Number.isInteger(value) ? `$${value}` : formatUsd(value);
}

export function formatDuration(ms: number): string {
  if (ms <= 0) {
    return "—";
  }
  const seconds = ms / 1000;
  if (seconds < 60) {
    return `${seconds.toFixed(1)} s`;
  }
  const minutes = Math.floor(seconds / 60);
  return `${minutes} min ${Math.round(seconds % 60)} s`;
}

function crawlMs(run: RunSummary): number {
  const end = run.finished_at === null ? Date.now() : new Date(run.finished_at).getTime();
  return Math.max(0, end - new Date(run.started_at).getTime());
}

export function runDurationMs(run: RunSummary): number {
  return crawlMs(run) + run.ai_duration_ms;
}

export function formatCount(count: number): string {
  return count > 99 ? "99+" : String(count);
}

export function plural(count: number, word: string, pluralWord = `${word}s`): string {
  return `${count} ${count === 1 ? word : pluralWord}`;
}

export function siteElement(element: string, sitemapUrl: string): string {
  const root = new URL(".", sitemapUrl).pathname;
  const fromRoot = root === "/" ? element : element.replaceAll(` ${root}`, " /");
  return fromRoot
    .replace(/ (\/[^\s"?#]*\.html)/g, (_, path: string) => ` ${withoutHtml(path)}`)
    .replace(/ \/(?=\s|$)/g, " Homepage");
}

export function sitePath(url: string, sitemapUrl: string): string {
  const path = shortUrl(url);
  const root = new URL(".", sitemapUrl).pathname;
  const fromRoot = withoutHtml(path.startsWith(root) ? `/${path.slice(root.length)}` : path);
  return fromRoot === "/" ? "Homepage" : fromRoot;
}

function withoutHtml(path: string): string {
  const trimmed = path.replace(/(\/index)?\.html(?=[?#]|$)/, "");
  return trimmed === "" || trimmed.startsWith("?") ? `/${trimmed}` : trimmed;
}

function shortUrl(url: string): string {
  const parsed = new URL(url);
  return `${parsed.pathname}${parsed.search}`;
}

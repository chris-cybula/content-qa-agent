import type { FindingStatus } from "@/lib/api";
import { type FindingSource, isRuleCategory, type RuleCategory } from "@/lib/rules";

type StatusFilter = FindingStatus | "all";

type SourceFilter = FindingSource | "all";

export type RunFilters = {
  status: StatusFilter;
  source: SourceFilter;
  group?: RuleCategory;
  pageId?: number;
  showAll?: boolean;
  fromAll?: boolean;
};

export type SearchQuery = Record<string, string | string[] | undefined>;

const statusFilters: StatusFilter[] = ["open", "approved", "rejected", "all"];

const sourceFilters: SourceFilter[] = ["all", "code", "ai"];

function firstValue(value: string | string[] | undefined): string | undefined {
  return Array.isArray(value) ? value[0] : value;
}

export function readFilters(query: SearchQuery): RunFilters {
  const status = firstValue(query.status);
  const source = firstValue(query.source);
  const group = firstValue(query.group);
  const page = Number(firstValue(query.page));
  return {
    status: statusFilters.find((filter) => filter === status) ?? "open",
    source: sourceFilters.find((filter) => filter === source) ?? "all",
    group: isRuleCategory(group) ? group : undefined,
    pageId: Number.isInteger(page) && page > 0 ? page : undefined,
    showAll: firstValue(query.show) === "all",
    fromAll: firstValue(query.from) === "all",
  };
}

export function runHref(runId: number, filters: RunFilters): string {
  const query = new URLSearchParams();
  if (filters.status !== "open") {
    query.set("status", filters.status);
  }
  if (filters.source !== "all") {
    query.set("source", filters.source);
  }
  if (filters.group) {
    query.set("group", filters.group);
  }
  if (filters.pageId !== undefined) {
    query.set("page", String(filters.pageId));
  }
  if (filters.showAll) {
    query.set("show", "all");
  }
  if (filters.fromAll) {
    query.set("from", "all");
  }
  return query.size > 0 ? `/runs/${runId}?${query}` : `/runs/${runId}`;
}

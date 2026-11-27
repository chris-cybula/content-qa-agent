import { cache } from "react";

export const apiUrl = process.env.API_URL ?? "http://127.0.0.1:8000";

export type FindingStatus = "open" | "approved" | "rejected";

const findingStatuses: FindingStatus[] = ["open", "approved", "rejected"];

export type Severity = "high" | "medium" | "low";

type AiStatus = "queued" | "running" | "finished" | "stopped" | "failed";

export function aiChecksBusy(run: Pick<RunSummary, "status" | "ai_status">): boolean {
  return run.status === "finished" && (run.ai_status === "queued" || run.ai_status === "running");
}

export function runFailed(run: Pick<RunSummary, "status" | "ai_status">): boolean {
  return run.status === "failed" || run.ai_status === "stopped" || run.ai_status === "failed";
}

export type RunSummary = {
  id: number;
  sitemap_url: string;
  status: string;
  error: string | null;
  started_at: string;
  finished_at: string | null;
  page_count: number;
  failed_count: number;
  ai_status: AiStatus | null;
  finding_count: number;
  open_count: number;
  claude_calls: number;
  cost_usd: string;
  ai_duration_ms: number;
};

export type PageSummary = {
  id: number;
  url: string;
  status_code: number | null;
  error: string | null;
  title: string | null;
  word_count: number;
  finding_count: number;
  open_count: number;
};

export type Finding = {
  id: number;
  page_id: number;
  page_url: string;
  rule: string;
  severity: Severity;
  element: string;
  evidence: string;
  suggested_fix: string;
  status: FindingStatus;
};

type ProposalStatus = "pending" | "approved" | "rejected";

export type Proposal = {
  id: number;
  run_id: number;
  finding_id: number;
  page_id: number;
  page_url: string;
  rule: string;
  element: string;
  evidence: string;
  suggested_fix: string;
  new_text: string;
  reason: string;
  status: ProposalStatus;
  created_at: string;
};

export type ChatMessage = {
  role: "user" | "assistant";
  text: string;
};

export type ChatReply = {
  run_id: number;
  answer: string;
  stopped: string | null;
  rounds: number;
  tools_used: string[];
  proposals: Proposal[];
};

export type Budget = {
  month: string;
  spent_usd: string;
  limit_usd: string;
  resets_on: string;
};

type CallRecord = {
  id: number;
  purpose: string;
  status: string;
  cost_usd: string;
  duration_ms: number | null;
  error: string | null;
  created_at: string;
};

type RunCalls = {
  run_id: number;
  calls: CallRecord[];
};

export type NewRun = {
  run_id: number;
  ai_checks: boolean;
};

export type SavedSite = {
  id: number;
  name: string;
  site_url: string;
  sitemap_url: string;
  page_count: number | null;
  favicon_url: string | null;
  created_at: string;
};

export class NotFoundError extends Error {}

export class ApiError extends Error {}

function detailText(body: unknown): string | null {
  if (typeof body !== "object" || body === null || !("detail" in body)) {
    return null;
  }
  const { detail } = body;
  if (typeof detail === "string") {
    return detail;
  }
  if (Array.isArray(detail)) {
    const messages = detail
      .map((item: unknown) =>
        typeof item === "object" && item !== null && "msg" in item ? String(item.msg) : "",
      )
      .filter(Boolean);
    return messages.length > 0 ? messages.join("; ") : null;
  }
  return null;
}

async function errorDetail(response: Response): Promise<string> {
  const body: unknown = await response.json().catch(() => null);
  return detailText(body) ?? `The API answered ${response.status}.`;
}

async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(`${apiUrl}${path}`, { cache: "no-store" });

  if (response.status === 404) {
    throw new NotFoundError(path);
  }
  if (!response.ok) {
    throw new Error(`API answered ${response.status} for ${path}`);
  }
  return response.json();
}

export async function isApiOnline(): Promise<boolean> {
  try {
    const response = await fetch(`${apiUrl}/health`, { cache: "no-store" });
    return response.ok;
  } catch {
    return false;
  }
}

export const runsPageSize = 50;

function runsQuery(params: Record<string, string | number | undefined>): string {
  const query = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined) {
      query.set(key, String(value));
    }
  }
  const text = query.toString();
  return text ? `?${text}` : "";
}

function runsFor(sitemapUrl: string | undefined): Record<string, string | undefined> {
  return sitemapUrl ? { sitemap_url: sitemapUrl } : { saved_sites: "true" };
}

export const getRunCount = cache(
  async (sitemapUrl?: string): Promise<number> =>
    (await getJson<{ total: number }>(`/runs/count${runsQuery(runsFor(sitemapUrl))}`)).total,
);

export async function getRecentRuns(shown: number, sitemapUrl?: string): Promise<RunSummary[]> {
  const pages = Math.ceil(shown / runsPageSize);
  const batches = await Promise.all(
    Array.from({ length: pages }, (_, page) =>
      getJson<RunSummary[]>(
        `/runs${runsQuery({ limit: runsPageSize, offset: page * runsPageSize, ...runsFor(sitemapUrl) })}`,
      ),
    ),
  );
  return batches.flat();
}

export function readShown(value: string | string[] | undefined): number {
  const shown = Number(Array.isArray(value) ? value[0] : value);
  return Number.isInteger(shown) && shown > runsPageSize
    ? Math.ceil(shown / runsPageSize) * runsPageSize
    : runsPageSize;
}

export const getBudget = cache((): Promise<Budget> => getJson("/budget"));

export function getRun(runId: number): Promise<RunSummary> {
  return getJson(`/runs/${runId}`);
}

export function getRunPages(runId: number): Promise<PageSummary[]> {
  return getJson(`/runs/${runId}/pages`);
}

export function getFindings(runId: number): Promise<Finding[]> {
  return getJson(`/runs/${runId}/findings`);
}

export function getRunCalls(runId: number): Promise<RunCalls> {
  return getJson(`/runs/${runId}/calls`);
}

export async function createRun(sitemapUrl: string, aiChecks: boolean): Promise<NewRun> {
  const response = await fetch(`${apiUrl}/runs`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ sitemap_url: sitemapUrl, ai_checks: aiChecks }),
    cache: "no-store",
  });

  if (!response.ok) {
    throw new ApiError(await errorDetail(response));
  }
  return response.json();
}

export const getSavedSites = cache((): Promise<SavedSite[]> => getJson("/sites"));

export async function addSavedSite(url: string, name: string): Promise<SavedSite> {
  const response = await fetch(`${apiUrl}/sites`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ url, name: name || null }),
    cache: "no-store",
  });

  if (!response.ok) {
    throw new ApiError(await errorDetail(response));
  }
  return response.json();
}

export async function updateSavedSite(
  siteId: number,
  url: string,
  name: string,
): Promise<SavedSite> {
  const response = await fetch(`${apiUrl}/sites/${siteId}`, {
    method: "PATCH",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ url, name: name || null }),
    cache: "no-store",
  });

  if (!response.ok) {
    throw new ApiError(await errorDetail(response));
  }
  return response.json();
}

export async function deleteSavedSite(siteId: number): Promise<void> {
  const response = await fetch(`${apiUrl}/sites/${siteId}`, {
    method: "DELETE",
    cache: "no-store",
  });

  if (!response.ok && response.status !== 404) {
    throw new ApiError(await errorDetail(response));
  }
}

export async function deleteRun(runId: number): Promise<void> {
  const response = await fetch(`${apiUrl}/runs/${runId}`, { method: "DELETE", cache: "no-store" });

  if (!response.ok && response.status !== 404) {
    throw new ApiError(await errorDetail(response));
  }
}

export async function stopRun(runId: number): Promise<void> {
  const response = await fetch(`${apiUrl}/runs/${runId}/stop`, {
    method: "POST",
    cache: "no-store",
  });

  if (!response.ok && response.status !== 409) {
    throw new ApiError(await errorDetail(response));
  }
}

export async function setFindingStatus(findingId: number, status: FindingStatus): Promise<void> {
  const response = await fetch(`${apiUrl}/findings/${findingId}`, {
    method: "PATCH",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ status }),
  });

  if (!response.ok) {
    throw new Error(`API answered ${response.status} when reviewing finding ${findingId}`);
  }
}

export function isFindingStatus(value: unknown): value is FindingStatus {
  return typeof value === "string" && findingStatuses.includes(value as FindingStatus);
}

export async function sendChat(runId: number, messages: ChatMessage[]): Promise<ChatReply> {
  const response = await fetch(`${apiUrl}/runs/${runId}/chat`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ messages }),
    cache: "no-store",
  });

  if (response.status === 404) {
    throw new NotFoundError(`/runs/${runId}/chat`);
  }
  if (!response.ok) {
    throw new ApiError(await errorDetail(response));
  }
  return response.json();
}

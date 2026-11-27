import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Suspense } from "react";

import { IconArrowLeft } from "@/components/icons";
import { SiteMark } from "@/components/marks";
import {
  type Budget,
  getBudget,
  getRun,
  getRunCalls,
  NotFoundError,
  type RunSummary,
} from "@/lib/api";
import { startChat } from "@/lib/chat";
import { readFilters, type SearchQuery } from "@/lib/run-filters";
import { getSites, siteLabel } from "@/lib/sites";
import { formatDate, plural } from "@/lib/format";

import { ChatBox } from "./chat-box";

export const metadata: Metadata = { title: "Chat" };

async function callsSoFar(runId: number): Promise<number> {
  try {
    const { calls } = await getRunCalls(runId);
    return calls.reduce((highest, call) => Math.max(highest, call.id), 0);
  } catch {
    return 0;
  }
}

async function budgetOrNull(): Promise<Budget | null> {
  try {
    return await getBudget();
  } catch {
    return null;
  }
}

async function ChatView({
  params,
  searchParams,
}: {
  params: Promise<{ runId: string }>;
  searchParams: Promise<SearchQuery>;
}) {
  const { runId } = await params;
  const { fromAll } = readFilters(await searchParams);
  const id = Number(runId);
  if (!Number.isInteger(id) || id <= 0) {
    notFound();
  }

  let run: RunSummary;
  try {
    run = await getRun(id);
  } catch (error) {
    if (error instanceof NotFoundError) {
      notFound();
    }
    throw error;
  }
  const [callsBefore, budget] = await Promise.all([callsSoFar(id), budgetOrNull()]);
  const { name, faviconUrl } = siteLabel(await getSites(), run.sitemap_url);

  return (
    <>
      <Link className="back-link" href={fromAll ? `/runs/${run.id}?from=all` : `/runs/${run.id}`}>
        <IconArrowLeft size={14} />
        Back to run
      </Link>
      <header className="chat-header">
        <p className="chat-header__site">
          <SiteMark faviconUrl={faviconUrl} size={20} />
          {name}
        </p>
        <h1 className="chat-header__title">Chat about this run</h1>
        <p className="chat-header__meta">
          {formatDate(run.started_at)} · {run.open_count} open of{" "}
          {plural(run.finding_count, "finding")}
        </p>
      </header>
      <ChatBox
        runId={run.id}
        initialState={startChat(callsBefore, budget)}
        sitemapUrl={run.sitemap_url}
      />
    </>
  );
}

export default function ChatPage({ params, searchParams }: PageProps<"/runs/[runId]/chat">) {
  return (
    <div className="chat-page">
      <Suspense fallback={null}>
        <ChatView params={params} searchParams={searchParams} />
      </Suspense>
    </div>
  );
}

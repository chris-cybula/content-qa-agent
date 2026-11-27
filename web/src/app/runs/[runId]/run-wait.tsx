"use client";

import { useRouter } from "next/navigation";
import { useActionState, useEffect } from "react";
import { useFormStatus } from "react-dom";

import { requestStop } from "@/app/actions";
import { IconLoader } from "@/components/icons";
import type { Budget } from "@/lib/api";
import { formatCost, formatDuration, formatUsd, plural } from "@/lib/format";

const refreshMs = 3000;

function progressText(crawling: boolean, calls: number, claudeMs: number, costUsd: string): string {
  if (crawling) {
    return "Reading the site's pages…";
  }
  if (calls === 0) {
    return "AI is starting…";
  }
  return `AI is checking · ${plural(calls, "call")} so far · ${formatCost(costUsd)} · ${formatDuration(claudeMs)}`;
}

function StopButton() {
  const { pending } = useFormStatus();

  return (
    <button className="run-wait__stop" type="submit" disabled={pending}>
      {pending ? "Stopping…" : "Stop run"}
    </button>
  );
}

function StopForm({ runId, stoppedHref }: { runId: number; stoppedHref: string }) {
  const [state, formAction] = useActionState(requestStop, { error: null });

  return (
    <form className="run-wait__form" action={formAction}>
      <input type="hidden" name="runId" value={runId} />
      <input type="hidden" name="stoppedHref" value={stoppedHref} />
      {state.error && (
        <p className="run-wait__error" role="alert">
          {state.error}
        </p>
      )}
      <StopButton />
    </form>
  );
}

export function RunWait({
  runId,
  stoppedHref,
  crawling,
  canStop,
  calls,
  claudeMs,
  costUsd,
  budget,
}: {
  runId: number;
  stoppedHref: string;
  crawling: boolean;
  canStop: boolean;
  calls: number;
  claudeMs: number;
  costUsd: string;
  budget: Budget | null;
}) {
  const router = useRouter();

  useEffect(() => {
    const timer = window.setInterval(() => router.refresh(), refreshMs);
    return () => window.clearInterval(timer);
  }, [router]);

  return (
    <section className="run-wait" aria-labelledby="run-wait-title">
      <span className="run-wait__icon" aria-hidden="true">
        <IconLoader size={20} className="run-wait__spinner" />
      </span>
      <h2 className="run-wait__title" id="run-wait-title">
        Run in progress
      </h2>
      <p className="run-wait__progress" role="status" aria-live="polite">
        {progressText(crawling, calls, claudeMs, costUsd)}
      </p>
      <div className="run-wait__footer">
        {budget && (
          <p className="run-wait__budget">
            Limit {formatUsd(Number(budget.spent_usd))} / {formatUsd(Number(budget.limit_usd))} a
            month
          </p>
        )}
        {canStop && <StopForm runId={runId} stoppedHref={stoppedHref} />}
      </div>
    </section>
  );
}

import type { ReactNode } from "react";

import { IconAlert, IconCheck, IconCode, IconLoader, IconSparkle, IconX } from "@/components/icons";
import { aiChecksBusy, type FindingStatus, runFailed, type RunSummary } from "@/lib/api";
import { categoryNames, type FindingSource, type RuleCategory } from "@/lib/rules";

type BadgeKind =
  | RuleCategory
  | FindingSource
  | "low"
  | "running"
  | "complete"
  | "failed"
  | "open"
  | "approved"
  | "rejected";

function BadgeIcon({ kind }: { kind: BadgeKind }) {
  switch (kind) {
    case "code":
      return <IconCode size={12} className="badge__icon" />;
    case "ai":
      return <IconSparkle size={12} className="badge__icon" />;
    case "running":
      return <IconLoader size={12} className="badge__icon badge__icon--spin" />;
    case "complete":
    case "approved":
      return <IconCheck size={12} className="badge__icon" />;
    case "failed":
      return <IconAlert size={12} className="badge__icon" />;
    case "rejected":
      return <IconX size={12} className="badge__icon" />;
    default:
      return <span className={`badge__dot badge__dot--${kind}`} aria-hidden="true" />;
  }
}

function Badge({ kind, children }: { kind: BadgeKind; children: ReactNode }) {
  return (
    <span className={`badge badge--${kind}`}>
      <BadgeIcon kind={kind} />
      {children}
    </span>
  );
}

export function CategoryBadge({ category }: { category: RuleCategory }) {
  return <Badge kind={category}>{categoryNames[category]}</Badge>;
}

export function SourceBadge({ source }: { source: FindingSource }) {
  return <Badge kind={source}>{source === "ai" ? "AI" : "Code"}</Badge>;
}

export function RunStatusBadge({ run }: { run: Pick<RunSummary, "status" | "ai_status"> }) {
  if (runFailed(run)) {
    return <Badge kind="failed">Failed</Badge>;
  }
  if (run.status === "running" || aiChecksBusy(run)) {
    return <Badge kind="running">In progress</Badge>;
  }
  if (run.status === "finished") {
    return <Badge kind="complete">Complete</Badge>;
  }
  return <Badge kind="low">{run.status}</Badge>;
}

const reviewLabels: Record<FindingStatus, string> = {
  open: "Open",
  approved: "Approved",
  rejected: "Rejected",
};

export function ReviewBadge({ status }: { status: FindingStatus }) {
  return <Badge kind={status}>{reviewLabels[status]}</Badge>;
}

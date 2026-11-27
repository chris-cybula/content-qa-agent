import { reviewFinding } from "@/app/actions";
import { CategoryBadge, ReviewBadge, SourceBadge } from "@/components/badge";
import { IconCheck, IconExternal, IconX } from "@/components/icons";
import type { Finding } from "@/lib/api";
import { siteElement, sitePath } from "@/lib/format";
import { ruleCategory, ruleName, ruleSource } from "@/lib/rules";

function OpenFooter() {
  return (
    <div className="finding-card__actions">
      <button
        className="button button--approve button--small"
        type="submit"
        name="status"
        value="approved"
      >
        <IconCheck className="button__icon" />
        Approve
      </button>
      <button
        className="button button--reject button--small"
        type="submit"
        name="status"
        value="rejected"
      >
        <IconX className="button__icon" />
        Reject
      </button>
    </div>
  );
}

function ReviewedFooter({ finding }: { finding: Finding }) {
  return (
    <>
      <p className="finding-card__review">
        <ReviewBadge status={finding.status} />
      </p>
      <button
        className="button button--ghost button--small"
        type="submit"
        name="status"
        value="open"
      >
        Undo review
      </button>
    </>
  );
}

export function FindingCard({ finding, sitemapUrl }: { finding: Finding; sitemapUrl: string }) {
  const category = ruleCategory(finding.rule);
  return (
    <article className={`finding-card finding-card--${finding.status}`}>
      <header className="finding-card__header">
        {category && <CategoryBadge category={category} />}
        <h3 className="finding-card__rule">{ruleName(finding.rule)}</h3>
        <SourceBadge source={ruleSource(finding.rule)} />
      </header>
      <p className="finding-card__meta">
        <a
          className="finding-card__page"
          href={finding.page_url}
          target="_blank"
          rel="noopener noreferrer"
        >
          <IconExternal size={14} className="finding-card__meta-icon" />
          {sitePath(finding.page_url, sitemapUrl)}
        </a>
        <span className="finding-card__element">{siteElement(finding.element, sitemapUrl)}</span>
      </p>
      <div className="finding-card__evidence">
        <p className="finding-card__overline">Evidence</p>
        <p className="finding-card__evidence-text">{finding.evidence}</p>
      </div>
      <div className="finding-card__bottom">
        <div className="finding-card__fix">
          <p className="finding-card__overline">Suggested fix</p>
          <p className="finding-card__fix-text">{finding.suggested_fix}</p>
        </div>
        <form className="finding-card__footer" action={reviewFinding}>
          <input type="hidden" name="findingId" value={finding.id} />
          {finding.status === "open" ? <OpenFooter /> : <ReviewedFooter finding={finding} />}
        </form>
      </div>
    </article>
  );
}

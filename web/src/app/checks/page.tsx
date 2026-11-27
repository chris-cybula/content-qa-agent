import type { Metadata } from "next";

import { CategoryBadge, SourceBadge } from "@/components/badge";
import {
  categories,
  importance,
  type RuleCategory,
  ruleCategory,
  ruleName,
  ruleSource,
} from "@/lib/rules";

export const metadata: Metadata = {
  title: "What it checks",
};

const groupSummaries: Record<RuleCategory, string> = {
  images: "Whether every image has alt text that tells screen-reader users what it shows.",
  headings: "Whether the headings give the page a clear outline that readers can scan.",
  meta: "Whether each page has a meta description, the snippet search results show under the title.",
  links: "Whether links work and say where they go.",
  tone: "Whether the wording follows the site's brand guide.",
  layout:
    "Whether the text leaves the layout as designed, with no stray gaps, for example from the CMS editor.",
};

const ruleDetails: Record<string, string> = {
  "broken-link": "A link leads to a page that doesn't load, such as 404 Not Found.",
  "empty-link-text": "A link has no text or label, so screen readers can't say where it goes.",
  "missing-alt": "An image has no alt attribute, so screen readers can't describe it.",
  "alt-mismatch":
    "The AI looks at the image and reports alt text that says something the image doesn't show.",
  "missing-h1": "The page has no main heading.",
  "off-brand-tone":
    "The AI reads the page and reports wording that breaks the brand guide, such as shouting capitals, piled-up exclamation marks or fake urgency.",
  "missing-meta-description":
    "The page has no meta description, so search engines write their own snippet.",
  "alt-is-filename":
    'The alt text is a file name such as "IMG_0042.png", which tells readers nothing.',
  "heading-order": "A heading skips a level, such as an h1 followed straight by an h3.",
  "multiple-h1": "The page has more than one main heading.",
  "empty-lines":
    "Empty paragraphs or line breaks left at the start or end of a text block add gaps the design didn't plan.",
  "vague-link-text":
    'Link text such as "click here" or "read more" that doesn\'t say where it goes.',
  "unclear-heading":
    "The AI reports headings that name no topic, so they could sit above any section of any page.",
  "weak-meta-description":
    "The AI reports a meta description so vague that a searcher can't tell what the page offers.",
  "meta-too-short": "The meta description is under 50 characters.",
  "meta-too-long": "The meta description is over 160 characters, so search results cut it off.",
};

const groupsByImportance = [...categories].sort(
  (a, b) =>
    importance.findIndex((rule) => ruleCategory(rule) === a) -
    importance.findIndex((rule) => ruleCategory(rule) === b),
);

function CheckGroup({ category }: { category: RuleCategory }) {
  const rules = importance.filter((rule) => ruleCategory(rule) === category);
  return (
    <section className="check-group" aria-labelledby={`group-${category}`}>
      <div className="check-group__head">
        <h2 className="check-group__title" id={`group-${category}`}>
          <CategoryBadge category={category} />
        </h2>
        <p className="check-group__summary">{groupSummaries[category]}</p>
      </div>
      <ul className="check-group__rules">
        {rules.map((rule) => (
          <li className="check-group__rule" key={rule}>
            <p className="check-group__rule-head">
              <span className="check-group__rule-name">{ruleName(rule)}</span>
              <SourceBadge source={ruleSource(rule)} />
            </p>
            <p className="check-group__rule-text">{ruleDetails[rule]}</p>
          </li>
        ))}
      </ul>
    </section>
  );
}

export default function ChecksPage() {
  return (
    <div className="checks-page">
      <header className="page-header">
        <h1 className="page-header__title">What it checks</h1>
      </header>
      {groupsByImportance.map((category) => (
        <CheckGroup category={category} key={category} />
      ))}
    </div>
  );
}

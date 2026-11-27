export type FindingSource = "code" | "ai";

export type RuleCategory = "images" | "headings" | "meta" | "links" | "tone" | "layout";

const ruleNames: Record<string, string> = {
  "missing-alt": "Missing alt text",
  "alt-is-filename": "Alt text is a file name",
  "heading-order": "Heading order",
  "multiple-h1": "Multiple H1",
  "missing-h1": "Missing H1",
  "missing-meta-description": "Meta description missing",
  "meta-too-short": "Meta description too short",
  "meta-too-long": "Meta description too long",
  "vague-link-text": "Vague link text",
  "empty-link-text": "Empty link text",
  "broken-link": "Broken link",
  "off-brand-tone": "Off-brand tone",
  "weak-meta-description": "Weak meta description",
  "unclear-heading": "Unclear heading",
  "alt-mismatch": "Alt text doesn't match image",
  "empty-lines": "Empty lines",
};

const aiRules = new Set([
  "off-brand-tone",
  "weak-meta-description",
  "unclear-heading",
  "alt-mismatch",
]);

const ruleCategories: Record<string, RuleCategory> = {
  "missing-alt": "images",
  "alt-is-filename": "images",
  "alt-mismatch": "images",
  "heading-order": "headings",
  "multiple-h1": "headings",
  "missing-h1": "headings",
  "unclear-heading": "headings",
  "missing-meta-description": "meta",
  "meta-too-short": "meta",
  "meta-too-long": "meta",
  "weak-meta-description": "meta",
  "vague-link-text": "links",
  "empty-link-text": "links",
  "broken-link": "links",
  "off-brand-tone": "tone",
  "empty-lines": "layout",
};

export const categories: RuleCategory[] = ["images", "headings", "meta", "links", "tone", "layout"];

export function isRuleCategory(value: string | undefined): value is RuleCategory {
  return categories.some((category) => category === value);
}

export const categoryNames: Record<RuleCategory, string> = {
  images: "Images",
  headings: "Headings",
  meta: "Meta description",
  links: "Links",
  tone: "Brand tone",
  layout: "Layout",
};

export function ruleCategory(rule: string): RuleCategory | null {
  return ruleCategories[rule] ?? null;
}

export function ruleName(rule: string): string {
  return ruleNames[rule] ?? rule;
}

export const importance = [
  "broken-link",
  "empty-link-text",
  "missing-alt",
  "alt-mismatch",
  "missing-h1",
  "off-brand-tone",
  "missing-meta-description",
  "alt-is-filename",
  "heading-order",
  "multiple-h1",
  "empty-lines",
  "vague-link-text",
  "unclear-heading",
  "weak-meta-description",
  "meta-too-short",
  "meta-too-long",
];

export function ruleImportance(rule: string): number {
  const rank = importance.indexOf(rule);
  return rank === -1 ? importance.length : rank;
}

export function ruleSource(rule: string): FindingSource {
  return aiRules.has(rule) ? "ai" : "code";
}

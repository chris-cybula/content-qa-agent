"use client";

import { useRouter } from "next/navigation";

import { IconChevronDown } from "@/components/icons";
import { isRuleCategory, type RuleCategory } from "@/lib/rules";
import { type RunFilters, runHref } from "@/lib/run-filters";

export function FindingSelects({
  runId,
  filters,
  groups,
  pages,
}: {
  runId: number;
  filters: RunFilters;
  groups: { id: RuleCategory; name: string }[];
  pages: { id: number; path: string }[];
}) {
  const router = useRouter();

  function show(next: RunFilters) {
    router.push(runHref(runId, { ...next, showAll: false }), { scroll: false });
  }

  return (
    <div className="finding-selects">
      <label className="select finding-selects__rule">
        <span className="visually-hidden">Group</span>
        <select
          className="select__control"
          key={filters.group ?? ""}
          defaultValue={filters.group ?? ""}
          onChange={(event) => {
            const group = event.target.value;
            show({ ...filters, group: isRuleCategory(group) ? group : undefined });
          }}
        >
          <option value="">All groups</option>
          {groups.map((group) => (
            <option key={group.id} value={group.id}>
              {group.name}
            </option>
          ))}
        </select>
        <IconChevronDown className="select__chevron" />
      </label>
      <label className="select finding-selects__page">
        <span className="visually-hidden">Page</span>
        <select
          className="select__control"
          key={filters.pageId ?? ""}
          defaultValue={filters.pageId ?? ""}
          onChange={(event) =>
            show({ ...filters, pageId: Number(event.target.value) || undefined })
          }
        >
          <option value="">All pages</option>
          {pages.map((page) => (
            <option key={page.id} value={page.id}>
              {page.path}
            </option>
          ))}
        </select>
        <IconChevronDown className="select__chevron" />
      </label>
    </div>
  );
}

"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";

import { useActiveSite } from "@/components/active-site";

function isActive(pathname: string, sections: string[]): boolean {
  return sections.some((section) =>
    section === "/" ? pathname === "/" : pathname === section || pathname.startsWith(`${section}/`),
  );
}

export function NavLink({
  href,
  sections,
  siteId,
  block = "nav-list",
  children,
}: {
  href: string;
  sections: string[];
  siteId?: string;
  block?: "nav-list" | "site-list";
  children: ReactNode;
}) {
  const activeSite = useActiveSite();
  const active =
    isActive(usePathname(), sections) || (siteId !== undefined && siteId === activeSite);

  return (
    <Link
      className={active ? `${block}__item ${block}__item--active` : `${block}__item`}
      href={href}
      aria-current={active ? "page" : undefined}
      data-close-menu
    >
      {children}
    </Link>
  );
}

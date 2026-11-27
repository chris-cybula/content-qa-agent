"use client";

import Link, { useLinkStatus } from "next/link";
import type { ReactNode } from "react";

import { IconLoader } from "@/components/icons";

function MoreLabel({ children }: { children: ReactNode }) {
  const { pending } = useLinkStatus();
  return (
    <>
      {pending && <IconLoader size={14} className="button__icon button__icon--spin" />}
      <span className={pending ? "visually-hidden" : undefined}>{children}</span>
    </>
  );
}

export function MoreLink({ href, children }: { href: string; children: ReactNode }) {
  return (
    <Link className="button button--secondary button--block" href={href} scroll={false}>
      <MoreLabel>{children}</MoreLabel>
    </Link>
  );
}

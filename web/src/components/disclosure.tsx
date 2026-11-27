"use client";

import type { ReactNode } from "react";
import { useId, useState } from "react";

export function Disclosure({
  className,
  buttonClassName,
  panelClassName,
  label,
  children,
}: {
  className: string;
  buttonClassName: string;
  panelClassName: string;
  label: ReactNode;
  children: ReactNode;
}) {
  const [open, setOpen] = useState(false);
  const panelId = useId();

  return (
    <div className={className} data-state={open ? "open" : "closed"}>
      <button
        className={buttonClassName}
        type="button"
        aria-expanded={open}
        aria-controls={panelId}
        onClick={() => setOpen(!open)}
      >
        {label}
      </button>
      <div className={panelClassName} id={panelId}>
        {children}
      </div>
    </div>
  );
}

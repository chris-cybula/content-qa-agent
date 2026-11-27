"use client";

import type { MouseEvent, ReactNode } from "react";
import { useEffect, useId, useState } from "react";

import { IconMenu, IconX } from "@/components/icons";

export function MobileMenu({ children }: { children: ReactNode }) {
  const [open, setOpen] = useState(false);
  const panelId = useId();

  useEffect(() => {
    if (!open) {
      return;
    }
    function closeOnEscape(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setOpen(false);
      }
    }
    document.addEventListener("keydown", closeOnEscape);
    return () => document.removeEventListener("keydown", closeOnEscape);
  }, [open]);

  function closeAfterLink(event: MouseEvent<HTMLDivElement>) {
    if (event.target instanceof Element && event.target.closest("[data-close-menu]")) {
      setOpen(false);
    }
  }

  return (
    <div className="mobile-menu" data-state={open ? "open" : "closed"}>
      <button
        className="mobile-menu__button"
        type="button"
        aria-expanded={open}
        aria-controls={panelId}
        aria-label={open ? "Close menu" : "Open menu"}
        onClick={() => setOpen(!open)}
      >
        {open ? <IconX size={16} /> : <IconMenu size={16} />}
      </button>
      <div className="mobile-menu__panel" id={panelId} onClick={closeAfterLink}>
        {children}
      </div>
    </div>
  );
}

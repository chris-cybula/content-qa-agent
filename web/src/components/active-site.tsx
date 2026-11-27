"use client";

import { createContext, type ReactNode, useContext, useEffect, useState } from "react";

type ActiveSiteState = {
  siteId: string | null;
  setSiteId: (siteId: string | null) => void;
};

const ActiveSiteContext = createContext<ActiveSiteState>({ siteId: null, setSiteId: () => {} });

export function ActiveSiteProvider({ children }: { children: ReactNode }) {
  const [siteId, setSiteId] = useState<string | null>(null);
  return <ActiveSiteContext value={{ siteId, setSiteId }}>{children}</ActiveSiteContext>;
}

export function ActiveSite({ siteId }: { siteId: string | null }) {
  const { setSiteId } = useContext(ActiveSiteContext);

  useEffect(() => {
    setSiteId(siteId);
    return () => setSiteId(null);
  }, [siteId, setSiteId]);

  return null;
}

export function useActiveSite(): string | null {
  return useContext(ActiveSiteContext).siteId;
}

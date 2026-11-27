"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";

const refreshMs = 3000;

export function RefreshWhileBusy({ busy }: { busy: boolean }) {
  const router = useRouter();

  useEffect(() => {
    if (!busy) {
      return;
    }
    const timer = window.setInterval(() => router.refresh(), refreshMs);
    return () => window.clearInterval(timer);
  }, [busy, router]);

  return null;
}

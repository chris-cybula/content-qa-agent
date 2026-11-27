import type { Metadata } from "next";
import { cookies } from "next/headers";
import { Suspense } from "react";

import { ThemePicker } from "@/components/theme-controls";
import { themeCookie, toTheme } from "@/lib/theme";

export const metadata: Metadata = {
  title: "Settings",
};

async function Appearance() {
  const theme = toTheme((await cookies()).get(themeCookie)?.value);
  return <ThemePicker initialTheme={theme} />;
}

export default function SettingsPage() {
  return (
    <div className="settings-page">
      <header className="page-header">
        <h1 className="page-header__title">Settings</h1>
      </header>
      <section className="settings-section" aria-labelledby="appearance-title">
        <h2 className="settings-section__title" id="appearance-title">
          Appearance
        </h2>
        <Suspense fallback={null}>
          <Appearance />
        </Suspense>
      </section>
    </div>
  );
}

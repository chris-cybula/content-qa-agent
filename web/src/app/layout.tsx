import type { Metadata } from "next";
import { Fraunces, IBM_Plex_Mono, IBM_Plex_Sans } from "next/font/google";
import { cookies } from "next/headers";

import { ActiveSiteProvider } from "@/components/active-site";
import { Sidebar, TopBar } from "@/components/app-shell";
import { themeCookie, toTheme } from "@/lib/theme";
import "@/styles/main.scss";

export const instant = false;

const plexSans = IBM_Plex_Sans({
  weight: ["400", "500", "600"],
  subsets: ["latin"],
  variable: "--font-plex-sans",
});

const plexMono = IBM_Plex_Mono({
  weight: ["400", "500"],
  subsets: ["latin"],
  variable: "--font-plex-mono",
});

const fraunces = Fraunces({
  weight: "600",
  subsets: ["latin"],
  variable: "--font-fraunces",
});

export const metadata: Metadata = {
  title: { default: "Content QA Agent", template: "%s · Content QA Agent" },
  description: "Review website content quality with AI",
};

export default async function RootLayout({ children }: LayoutProps<"/">) {
  const theme = toTheme((await cookies()).get(themeCookie)?.value);

  return (
    <html
      lang="en-GB"
      data-theme={theme}
      className={`${plexSans.variable} ${plexMono.variable} ${fraunces.variable}`}
      suppressHydrationWarning
    >
      <body className="app">
        <ActiveSiteProvider>
          <Sidebar />
          <div className="app__column">
            <TopBar />
            <main className="app__main">
              <div className="app__content">{children}</div>
            </main>
          </div>
        </ActiveSiteProvider>
      </body>
    </html>
  );
}

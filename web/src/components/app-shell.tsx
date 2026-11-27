import Link from "next/link";
import { connection } from "next/server";
import { Suspense } from "react";

import { IconGlobe, IconInfo, IconList, IconSettings } from "@/components/icons";
import { LogoMark, SiteMark } from "@/components/marks";
import { MobileMenu } from "@/components/mobile-menu";
import { NavLink } from "@/components/nav-link";
import { type Budget, getBudget, isApiOnline } from "@/lib/api";
import { formatDayMonth, formatMonthName, formatUsd, formatUsdShort } from "@/lib/format";
import { getSites, type Site } from "@/lib/sites";

async function loadBudget(): Promise<Budget | null> {
  await connection();
  try {
    return await getBudget();
  } catch {
    return null;
  }
}

function NavList() {
  return (
    <nav className="nav-list" aria-label="Main">
      <NavLink href="/" sections={["/"]}>
        <IconList />
        <span className="nav-list__label">All runs</span>
      </NavLink>
      <NavLink href="/sites/manage" sections={["/sites/manage"]}>
        <IconGlobe />
        <span className="nav-list__label">Manage websites</span>
      </NavLink>
      <NavLink href="/checks" sections={["/checks"]}>
        <IconInfo />
        <span className="nav-list__label">What it checks</span>
      </NavLink>
      <NavLink href="/settings" sections={["/settings"]}>
        <IconSettings />
        <span className="nav-list__label">Settings</span>
      </NavLink>
    </nav>
  );
}

function SiteList({ sites }: { sites: Site[] }) {
  return (
    <section className="site-list" aria-label="Sites">
      <ul className="site-list__items">
        {sites.map((site) => (
          <li className="site-list__row" key={site.id}>
            <NavLink
              block="site-list"
              href={`/sites/${site.id}`}
              sections={[`/sites/${site.id}`]}
              siteId={site.id}
            >
              <SiteMark faviconUrl={site.faviconUrl} />
              <span className="site-list__name">{site.name}</span>
            </NavLink>
          </li>
        ))}
      </ul>
    </section>
  );
}

async function BudgetCard() {
  const budget = await loadBudget();

  if (budget === null) {
    return (
      <section className="budget-card" aria-label="AI budget">
        <p className="budget-card__head">
          <span className="budget-card__title">AI budget</span>
        </p>
        <p className="budget-card__note">The API didn&apos;t send this month&apos;s budget.</p>
      </section>
    );
  }

  const spent = Number(budget.spent_usd);
  const limit = Number(budget.limit_usd);
  const share = limit > 0 ? Math.min(100, (spent / limit) * 100) : 100;

  return (
    <section className="budget-card" aria-label="AI budget">
      <p className="budget-card__head">
        <span className="budget-card__title">AI budget</span>
        <span className="budget-card__month">{formatMonthName(budget.month)}</span>
      </p>
      <p className="budget-card__value">
        <span className="budget-card__spent">{formatUsd(spent)}</span>
        <span className="budget-card__limit">of {formatUsd(limit)}</span>
      </p>
      <div className="budget-card__track" aria-hidden="true">
        <div className="budget-card__fill" style={{ width: `${share}%` }} />
      </div>
      <p className="budget-card__note">
        Resets on {formatDayMonth(budget.resets_on)}. AI calls stop at the limit.
      </p>
    </section>
  );
}

async function BudgetPill() {
  const budget = await loadBudget();
  if (budget === null) {
    return null;
  }
  return (
    <p className="budget-pill" aria-label="AI budget used this month">
      <span className="budget-pill__spent">{formatUsd(Number(budget.spent_usd))}</span>
      <span className="budget-pill__limit">/ {formatUsdShort(Number(budget.limit_usd))}</span>
    </p>
  );
}

async function ApiStatus() {
  await connection();
  const online = await isApiOnline();
  return (
    <p className="api-status">
      <span
        className={`api-status__dot api-status__dot--${online ? "online" : "offline"}`}
        aria-hidden="true"
      />
      {online ? "API online" : "API offline"}
    </p>
  );
}

function SidebarFooter() {
  return (
    <div className="app-footer">
      <Suspense fallback={<p className="api-status">Checking the API…</p>}>
        <ApiStatus />
      </Suspense>
    </div>
  );
}

async function Sites() {
  await connection();
  return <SiteList sites={await getSites()} />;
}

function SitesWithFallback() {
  return (
    <Suspense fallback={null}>
      <Sites />
    </Suspense>
  );
}

export function Sidebar() {
  return (
    <aside className="sidebar">
      <Link className="sidebar__brand" href="/">
        <LogoMark />
        <span className="sidebar__name">Content QA Agent</span>
      </Link>
      <NavList />
      <SitesWithFallback />
      <div className="sidebar__spacer" />
      <Suspense fallback={null}>
        <BudgetCard />
      </Suspense>
      <SidebarFooter />
    </aside>
  );
}

export function TopBar() {
  return (
    <header className="top-bar">
      <Link className="top-bar__brand" href="/">
        <LogoMark size={24} />
        <span className="top-bar__name">Content QA</span>
      </Link>
      <Suspense fallback={null}>
        <BudgetPill />
      </Suspense>
      <MobileMenu>
        <NavList />
        <SitesWithFallback />
        <Suspense fallback={null}>
          <BudgetCard />
        </Suspense>
        <SidebarFooter />
      </MobileMenu>
    </header>
  );
}

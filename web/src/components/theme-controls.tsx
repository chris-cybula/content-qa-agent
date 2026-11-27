"use client";

import { useSyncExternalStore } from "react";

import { IconCheck, IconMoon, IconSun } from "@/components/icons";
import { type Theme, themeCookie } from "@/lib/theme";

const listeners = new Set<() => void>();

function subscribe(listener: () => void): () => void {
  listeners.add(listener);
  return () => {
    listeners.delete(listener);
  };
}

function currentTheme(): Theme {
  return document.documentElement.dataset.theme === "light" ? "light" : "dark";
}

function applyTheme(theme: Theme): void {
  document.documentElement.dataset.theme = theme;
  document.cookie = `${themeCookie}=${theme}; path=/; max-age=31536000; samesite=lax`;
  listeners.forEach((listener) => listener());
}

const options: { value: Theme; label: string }[] = [
  { value: "dark", label: "Dark" },
  { value: "light", label: "Light" },
];

function ThemePreview({ theme }: { theme: Theme }) {
  return (
    <span className={`theme-picker__preview theme-picker__preview--${theme}`} aria-hidden="true">
      <span className="theme-picker__preview-side">
        <span className="theme-picker__preview-dot" />
        <span className="theme-picker__preview-bar" />
        <span className="theme-picker__preview-bar theme-picker__preview-bar--short" />
      </span>
      <span className="theme-picker__preview-main">
        <span className="theme-picker__preview-title" />
        <span className="theme-picker__preview-card">
          <span className="theme-picker__preview-bar" />
          <span className="theme-picker__preview-bar theme-picker__preview-bar--short" />
        </span>
        <span className="theme-picker__preview-button" />
      </span>
    </span>
  );
}

export function ThemePicker({ initialTheme }: { initialTheme: Theme }) {
  const theme = useSyncExternalStore(subscribe, currentTheme, () => initialTheme);

  return (
    <div className="theme-picker" role="radiogroup" aria-label="Colour theme">
      {options.map(({ value, label }) => {
        const active = theme === value;
        return (
          <button
            key={value}
            className={`theme-picker__option${active ? " theme-picker__option--active" : ""}`}
            type="button"
            role="radio"
            aria-checked={active}
            onClick={() => applyTheme(value)}
          >
            <ThemePreview theme={value} />
            <span className="theme-picker__label">
              {value === "dark" ? (
                <IconMoon size={14} className="theme-picker__icon" />
              ) : (
                <IconSun size={14} className="theme-picker__icon" />
              )}
              {label}
            </span>
            {active && (
              <span className="theme-picker__check" aria-hidden="true">
                <IconCheck size={12} />
              </span>
            )}
          </button>
        );
      })}
    </div>
  );
}

export type Theme = "dark" | "light";

export const themeCookie = "theme";

export function toTheme(value: string | undefined): Theme {
  return value === "light" ? "light" : "dark";
}

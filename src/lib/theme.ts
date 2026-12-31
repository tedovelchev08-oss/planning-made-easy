import { useLayoutEffect, useSyncExternalStore } from "react";
import { useMediaQuery } from "./hooks";

/**
 * Light, dark, or whatever the device says. Kept on this device, so each of the
 * two has their own; light until someone chooses otherwise. Only the planner
 * turns dark (src/theme.css). public/theme.js applies the same rule before the
 * first paint: change both together.
 */
export type Theme = "light" | "dark" | "auto";
export const THEMES: Theme[] = ["light", "dark", "auto"];
export const THEME_KEY = "twofold.theme";

const isTheme = (v: unknown): v is Theme => THEMES.includes(v as Theme);

function read(): Theme {
  try {
    const v = localStorage.getItem(THEME_KEY);
    return isTheme(v) ? v : "light";
  } catch { return "light"; }
}

const listeners = new Set<() => void>();
/** the choice for this visit, when the browser won't keep it */
let unsaved: Theme | null = null;

export function setTheme(next: Theme) {
  unsaved = null;
  try { localStorage.setItem(THEME_KEY, next); } catch { unsaved = next; }
  listeners.forEach((tell) => tell());
}

function subscribe(tell: () => void) {
  listeners.add(tell);
  window.addEventListener("storage", tell); // changed in another tab
  return () => { listeners.delete(tell); window.removeEventListener("storage", tell); };
}

export const useTheme = () => useSyncExternalStore(subscribe, () => unsaved ?? read(), () => "light" as Theme);

export const isPlannerPath = (path: string) => /^\/(planner|demo)(\/|$)/.test(path);

/** Puts the look on the page, and takes it off again when the planner is left. */
export function useApplyTheme(path: string) {
  const theme = useTheme();
  const deviceDark = useMediaQuery("(prefers-color-scheme: dark)");
  const dark = isPlannerPath(path) && (theme === "dark" || (theme === "auto" && deviceDark));
  useLayoutEffect(() => {
    const root = document.documentElement;
    if (dark) root.dataset.theme = "dark";
    else delete root.dataset.theme;
  }, [dark]);
}

// @vitest-environment jsdom
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { act, renderHook } from "@testing-library/react";
import { readFileSync } from "node:fs";
import startup from "../../public/theme.js?raw";
import { THEME_KEY, isPlannerPath, setTheme, useApplyTheme, useTheme } from "./theme";

// Vitest hands stylesheets over empty, so this one is read from the disk
const css = readFileSync("src/theme.css", "utf8");
const root = document.documentElement;
let deviceDark = false;

beforeEach(() => {
  localStorage.clear();
  delete root.dataset.theme;
  deviceDark = false;
  vi.stubGlobal("matchMedia", (q: string) => ({ matches: q.includes("dark") && deviceDark, addEventListener() {}, removeEventListener() {} }));
});
afterEach(() => vi.unstubAllGlobals());

describe("the planner's look", () => {
  it("is light until someone chooses, whatever the device says", () => {
    deviceDark = true;
    renderHook(() => useApplyTheme("/planner"));
    expect(root.dataset.theme).toBeUndefined();
  });

  it("turns dark in the planner only, and is remembered", () => {
    const page = renderHook(({ path }) => { useApplyTheme(path); return useTheme(); }, { initialProps: { path: "/planner/guests" } });
    act(() => setTheme("dark"));
    expect(root.dataset.theme).toBe("dark");
    expect(localStorage.getItem(THEME_KEY)).toBe("dark");
    for (const path of ["/", "/invite", "/sign-in", "/cookies"]) {
      page.rerender({ path });
      expect(root.dataset.theme, path).toBeUndefined();
    }
  });

  it("follows the device on automatic", () => {
    localStorage.setItem(THEME_KEY, "auto");
    renderHook(() => useApplyTheme("/demo"));
    expect(root.dataset.theme).toBeUndefined();
    deviceDark = true;
    renderHook(() => useApplyTheme("/demo"));
    expect(root.dataset.theme).toBe("dark");
  });

  it("starts up by the same rule, before the first paint", () => {
    for (const path of ["/planner", "/planner/seating", "/demo", "/", "/invite", "/plannerish"])
      for (const want of ["light", "dark", "auto", null])
        for (const device of [true, false]) {
          delete root.dataset.theme;
          deviceDark = device;
          if (want) localStorage.setItem(THEME_KEY, want); else localStorage.removeItem(THEME_KEY);
          new Function("location", "matchMedia", startup)({ pathname: path }, window.matchMedia);
          const dark = isPlannerPath(path) && (want === "dark" || (want === "auto" && device));
          expect(root.dataset.theme, `${path} ${want} ${device}`).toBe(dark ? "dark" : undefined);
        }
  });
});

describe("black silk can be read", () => {
  const block = css.slice(css.indexOf('html[data-theme="dark"] {'), css.indexOf('html[data-theme="dark"] body'));
  const hex = (name: string) => {
    const m = block.match(new RegExp(`--${name}: (#[0-9a-f]{6});`));
    if (!m) throw new Error(`no dark --${name}`);
    return m[1];
  };
  const light = (h: string) => {
    const [r, g, b] = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  };
  const contrast = (a: string, b: string) => {
    const [x, y] = [light(hex(a)), light(hex(b))].sort((p, q) => q - p);
    return (x + 0.05) / (y + 0.05);
  };
  it.each([
    ["pl-ink", "pl-card"], ["pl-ink-2", "pl-card"], ["pl-ink-2", "pl-paper"], ["pl-bronze", "pl-card"], ["color-ink-mute", "color-cream"],
    ["color-ink-mute", "color-lit"], ["color-blush-deep", "color-blush-soft"], ["color-sage-deep", "color-sage-soft"], ["color-lav-deep", "color-lav-soft"],
    ["color-gold-deep", "color-gold-soft"], ["color-on-act", "color-act"], ["color-cream", "color-act"], ["color-count", "color-act"], ["color-no", "pl-card"],
    ["color-yes", "pl-card"], ["color-patch-ink", "color-patch"], ["color-on-seat", "color-seat"], ["pl-ink", "color-field"],
  ])("%s on %s", (words, ground) => expect(contrast(words, ground)).toBeGreaterThanOrEqual(4.5));
});

describe("no colour is written by hand in the planner", () => {
  const files = import.meta.glob(["../components/dashboard/*.tsx", "../components/{ui,Checkout,Onboarding,CookieNotice}.tsx", "!**/*.test.tsx"], { query: "?raw", import: "default", eager: true }) as Record<string, string>;
  // these always lie on something black, or are the couple's own colours
  const FINE = /InviteArt|LivePreview|ShareCard|InviteGuide/;
  // gold is gold in both; black veils and shadows too
  const SAME = /shadow-\[[^\]]*\]|#c9a86a|#d8b97c|#0f0e0d|\[rgb\((201_168_106|15_14_13|0_0_0)[^\]]*\]/g;
  it.each(Object.entries(files).filter(([f]) => !FINE.test(f)))("%s", (_file, src) => {
    const found = src.replace(SAME, "").match(/(?:bg|text|border|ring|fill|stroke|accent|caret|decoration)-\[(?:#[0-9a-fA-F]{3,8}|rgb)[^\]]*\]/g) ?? [];
    // a toast is black in both; a guest too many sits on a red seat in both
    expect(found.filter((c) => !["text-[#e3cfa5]", "bg-[#7c2f22]", "text-[#f6e3dc]"].includes(c))).toEqual([]);
  });
});

import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { afterAll, vi } from "vitest";

/** Runs a studio design's real page, with its own script and _shared/kit.js, for the design tests. */
const ROOT = resolve(__dirname, "../../public/designs");
const KIT = readFileSync(resolve(ROOT, "_shared/kit.js"), "utf8");

export const couple = {
  partner1: "Ana", partner2: "Boris", date: "2027-06-12", time: "16:00",
  venueName: "Villa Lago", venueAddress: "Via Regina 40, Lake Como",
  dressCode: "Black tie", rsvpDeadline: "2027-05-01",
  story1: "We met at a jazz bar in Sofia.", story2: "",
  heroPhoto: "", gallery: [] as { photo: string; caption?: string }[], faq: [],
  schedule: [
    { time: "16:00", title: "Ceremony", venue: "The chapel" },
    { time: "17:30", title: "Drinks", venue: "The terrace", photo: "https://x.supabase.co/m.jpg" },
    { time: "19:00", title: "Dinner", venue: "" },
  ],
};

export const $ = <E extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as E;
export const texts = (sel: string) => [...document.querySelectorAll(sel)].map((e) => e.textContent!.replace(/\s+/g, " ").trim());
const tick = () => new Promise((r) => setTimeout(r, 0));

/** what the page before this one listens for on the window: without this a scroll in one test wakes the pages of earlier ones */
let heard: Parameters<typeof window.addEventListener>[] = [];
const listen = window.addEventListener.bind(window);
function quietOldPages() {
  heard.forEach(([type, fn, how]) => window.removeEventListener(type, fn, how));
  heard = [];
  window.addEventListener = ((...a: Parameters<typeof window.addEventListener>) => { heard.push(a); listen(...a); }) as typeof window.addEventListener;
}

/** The pages' own timers (a film's end, a slow fade) outlive the last test of a file: on a slow
    machine one fired after the document was gone and failed the whole run. They stop with the file. */
const running = new Set<ReturnType<typeof setTimeout>>();
const real = { setTimeout: globalThis.setTimeout, setInterval: globalThis.setInterval };
for (const name of ["setTimeout", "setInterval"] as const) {
  const start = real[name] as unknown as (...a: unknown[]) => ReturnType<typeof setTimeout>;
  globalThis[name] = ((...a: unknown[]) => { const id = start(...a); running.add(id); return id; }) as never;
}
afterAll(() => { Object.assign(globalThis, real); running.forEach((id) => clearTimeout(id)); running.clear(); });

/** resolves to the spy on window.lumaAfterRender */
export async function renderDesign(id: string, script: string, data: Record<string, unknown>) {
  quietOldPages();
  const html = readFileSync(resolve(ROOT, id, "index.html"), "utf8");
  document.documentElement.innerHTML = html.replace(/^<!DOCTYPE html>/i, "").replace(/<script[\s\S]*?<\/script>/g, "");
  vi.spyOn(HTMLMediaElement.prototype, "play").mockImplementation(() => Promise.reject(new Error("no film in a test")));
  vi.spyOn(HTMLMediaElement.prototype, "pause").mockImplementation(() => {});
  window.scrollTo = vi.fn() as unknown as typeof window.scrollTo;
  Element.prototype.scrollIntoView = vi.fn();
  const w = window as unknown as Record<string, unknown>, after = vi.fn();
  w.lumaBoot = Promise.resolve(data);
  w.lumaAfterRender = after;
  new Function(KIT)();
  if (html.includes("_shared/gate.js")) new Function(readFileSync(resolve(ROOT, "_shared/gate.js"), "utf8"))();
  new Function(readFileSync(resolve(ROOT, id, script), "utf8"))();
  await tick();
  return after;
}

/** answers the reply form's POST; body() is what was sent */
export function sends(answer: { ok: boolean; json: () => Promise<unknown> } = { ok: true, json: async () => ({}) }) {
  const post = vi.fn(async (_url: string, _init: RequestInit) => answer);
  vi.stubGlobal("fetch", post);
  return {
    submit: async () => { $("rsvp-form").dispatchEvent(new Event("submit", { cancelable: true, bubbles: true })); await tick(); await tick(); },
    body: () => new URLSearchParams(String(post.mock.calls[0][1].body)),
  };
}

import { describe, it, expect, vi, afterEach } from "vitest";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { STUDIO_DESIGNS } from "../../api/_lib/studioDesigns";

/**
 * Wax & Silk, Golden Hour and Atelier: written for Twofold from scratch, so
 * each script prints the couple's details itself and has its own reply form.
 */
const DESIGNS = [
  { id: "wax-and-silk", js: "luma-wax.js", opened: "opened", closed: "sealed", open: "#seal" },
  { id: "golden-hour", js: "luma-hour.js", opened: null, closed: null, open: null },
  { id: "atelier", js: "luma-atelier.js", opened: "written", closed: "wrapped", open: "#lift" },
] as const;

const couple = {
  partner1: "Ana", partner2: "Boris", date: "2027-06-12", time: "17:00",
  venueName: "Villa Lago", venueAddress: "Via Regina 40, 22016 Lenno", dressCode: "Summer formal", dressCodeNote: "", rsvpDeadline: "1 May 2027",
  story1: "We met at a jazz bar in Sofia.", story2: "", storyHeadline: "", heroPhoto: "", gallery: [], faq: [],
  schedule: [{ time: "17:00", title: "The ceremony", venue: "The loggia" }, { time: "7:30 pm", title: "Dinner", venue: "" }],
  sunsetTime: "20:31",
};

const SHARED_KEYS = ["partner1", "partner2", "venueName", "venueAddress", "dressCode", "dressCodeNote", "story1", "story2"];

afterEach(() => { vi.unstubAllGlobals(); window.history.replaceState(null, "", "/"); });

describe.each(DESIGNS)("public/designs/$id", (d) => {
  const dir = resolve(__dirname, `../../public/designs/${d.id}`);
  const HTML = readFileSync(resolve(dir, "index.html"), "utf8");
  const JS = readFileSync(resolve(dir, d.js), "utf8");
  const design = STUDIO_DESIGNS.find((x) => x.id === d.id)!;

  async function render(data: Record<string, unknown>) {
    document.documentElement.innerHTML = HTML.replace(/^<!DOCTYPE html>/i, "").replace(/<script[\s\S]*?<\/script>/g, "");
    const body = /<body class="([^"]*)"/.exec(HTML);
    document.body.className = body ? body[1] : "";
    const w = window as unknown as Record<string, unknown>;
    w.lumaBoot = Promise.resolve(data);
    w.lumaAfterRender = vi.fn();
    new Function(JS)();
    await new Promise((r) => setTimeout(r, 0));
    return w.lumaAfterRender as ReturnType<typeof vi.fn>;
  }
  const text = (sel: string) => (document.querySelector(sel)?.textContent ?? "").replace(/\s+/g, " ").trim();

  it("is in the catalogue with its own wording", () => {
    expect(design).toBeTruthy();
    expect(design.tracks).toEqual([]);
  });

  it("prints the couple's names, day and order of the day, then hands over to the bridge", async () => {
    const after = await render(couple);
    expect(after).toHaveBeenCalledOnce();
    expect(document.title).toBe("Ana & Boris · 12 June 2027");
    expect(text("h1")).toBe("Ana&Boris");
    expect(text("#bigDate")).toBe("12 June 2027");
    expect([...document.querySelectorAll("#order li time")].map((t) => t.textContent)).toEqual(["17:00", "19:30"]);
    expect(text("#rsvp-deadline-text")).toBe("Please reply by 1 May 2027");
  });

  it("takes away what the couple left empty", async () => {
    await render({ ...couple, schedule: [], story1: "" });
    for (const id of ["story", "schedule", "gallery", "faq"]) expect(document.getElementById(id)!.classList.contains("luma-empty")).toBe(true);
  });

  it("marks only words the planner knows how to save", async () => {
    await render(couple);
    const own = (design.extras?.texts ?? []).map((t) => t.key);
    const keys = [...document.querySelectorAll("[data-edit]")].map((e) => e.getAttribute("data-edit")!);
    expect(keys.length).toBeGreaterThan(8);
    for (const k of keys) expect([...SHARED_KEYS, ...own]).toContain(k);
    // nothing editable sits inside the reply form or a button
    expect(document.querySelectorAll("form [data-edit], button [data-edit]")).toHaveLength(0);
  });

  it("sends the reply as the bridge expects, and confirms only when it was accepted", async () => {
    await render(couple);
    const fetch = vi.fn().mockResolvedValueOnce({ ok: false }).mockResolvedValueOnce({ ok: true });
    vi.stubGlobal("fetch", fetch);
    const form = document.getElementById("rsvp-form") as HTMLFormElement;
    (form.querySelector('[name="guest_names"]') as HTMLInputElement).value = "Clara";
    form.dispatchEvent(new Event("submit", { cancelable: true }));
    await new Promise((r) => setTimeout(r, 0));
    const [url, init] = fetch.mock.calls[0];
    expect(url).toBe("/");
    expect(init.body).toMatch(/^form-name=rsvp&guest_names=Clara&attending=yes&guest_count=2/);
    expect(form.hidden).toBe(false);
    form.dispatchEvent(new Event("submit", { cancelable: true }));
    await new Promise((r) => setTimeout(r, 0));
    expect(form.hidden).toBe(true);
    expect(document.getElementById("rsvp-confirmed")!.hidden).toBe(false);
    expect(text("#sentTo")).toBe("Your answer is with Ana and Boris.");
  });

  it("asks for a name before sending", async () => {
    await render(couple);
    const fetch = vi.fn();
    vi.stubGlobal("fetch", fetch);
    document.getElementById("rsvp-form")!.dispatchEvent(new Event("submit", { cancelable: true }));
    expect(fetch).not.toHaveBeenCalled();
    expect(text("#rsvp-error")).toBe("Please write your name.");
  });

  if (d.open) {
    it("opens straight onto the card in the planner's preview, through its skip control", async () => {
      window.history.replaceState(null, "", "/?preview=1&quiet=1");
      await render(couple);
      expect(document.body.classList.contains(d.closed!)).toBe(true);
      const skip = document.querySelector("[data-skip-intro]") as HTMLButtonElement;
      expect(skip).toBe(document.querySelector(d.open!));
      skip.click();
      expect(document.body.classList.contains(d.closed!)).toBe(false);
      expect(document.body.classList.contains(d.opened!)).toBe(true);
    });
  }
});

describe("Golden Hour's sunset line", () => {
  const dir = resolve(__dirname, "../../public/designs/golden-hour");
  const HTML = readFileSync(resolve(dir, "index.html"), "utf8");
  const JS = readFileSync(resolve(dir, "luma-hour.js"), "utf8");
  async function render(data: Record<string, unknown>) {
    document.documentElement.innerHTML = HTML.replace(/^<!DOCTYPE html>/i, "").replace(/<script[\s\S]*?<\/script>/g, "");
    const w = window as unknown as Record<string, unknown>;
    w.lumaBoot = Promise.resolve(data);
    w.lumaAfterRender = vi.fn();
    new Function(JS)();
    await new Promise((r) => setTimeout(r, 0));
  }

  it("names the town and the couple's time", async () => {
    await render(couple);
    expect(document.getElementById("sunsetLine")!.textContent!.replace(/\s+/g, " ").trim()).toBe("Sunset over Lenno · 20:31");
    expect(document.getElementById("sunsetLine")!.hidden).toBe(false);
  });

  it("stays away until the couple gives the time", async () => {
    await render({ ...couple, sunsetTime: "" });
    expect(document.getElementById("sunsetLine")!.hidden).toBe(true);
  });
});

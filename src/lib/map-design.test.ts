import { afterEach, describe, it, expect, vi } from "vitest";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

/**
 * The Crossing (Map) on Twofold: crossing.js writes the couple onto the chart
 * and runs the reply, on the real page (public/designs/map/index.html).
 */
const dir = resolve(__dirname, "../../public/designs/map");
const HTML = readFileSync(resolve(dir, "index.html"), "utf8");
const JS = readFileSync(resolve(dir, "crossing.js"), "utf8");

const couple = {
  partner1: "Ana", partner2: "Boris", date: "2027-06-12", time: "16:00",
  venueName: "Villa Lago", venueAddress: "Via Regina 40, Lake Como",
  dressCode: "Black tie", rsvpDeadline: "2027-05-01",
  story1: "We met at a jazz bar in Sofia.", story2: "",
  heroPhoto: "", gallery: [], faq: [],
  schedule: [
    { time: "16:00", title: "Ceremony", venue: "The chapel" },
    { time: "17:30", title: "Drinks", venue: "The terrace", photo: "https://x.supabase.co/m.jpg" },
    { time: "19:00", title: "Dinner", venue: "" },
  ],
};

const $ = <E extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as E;
const tick = () => new Promise((r) => setTimeout(r, 0));

async function render(data: Record<string, unknown>) {
  document.documentElement.innerHTML = HTML.replace(/^<!DOCTYPE html>/i, "").replace(/<script[\s\S]*?<\/script>/g, "");
  vi.spyOn(HTMLMediaElement.prototype, "play").mockImplementation(() => Promise.reject(new Error("no film in a test")));
  vi.spyOn(HTMLMediaElement.prototype, "pause").mockImplementation(() => {});
  window.scrollTo = vi.fn() as unknown as typeof window.scrollTo;
  Element.prototype.scrollIntoView = vi.fn();
  const w = window as unknown as Record<string, unknown>;
  w.lumaBoot = Promise.resolve(data);
  w.lumaAfterRender = vi.fn();
  new Function(JS)();
  await tick();
  return w.lumaAfterRender as ReturnType<typeof vi.fn>;
}
const texts = (sel: string) => [...document.querySelectorAll(sel)].map((e) => e.textContent!.replace(/\s+/g, " ").trim());

afterEach(() => { vi.restoreAllMocks(); vi.unstubAllGlobals(); });

describe("The Crossing on Twofold (crossing.js)", () => {
  it("writes the couple on the chart, and the day under the glass", async () => {
    const after = await render(couple);
    expect(texts(".nm")).toEqual(["Ana & Boris"]);
    expect($("when").textContent).toBe("June 12, 2027");
    expect([$("dWeek").textContent, $("dNum").textContent, $("dMonth").textContent]).toEqual(["Saturday", "12", "June 2027"]);
    expect($("dVenue").textContent).toBe("Villa Lago");
    expect($("rsvpBy").textContent).toBe("Kindly reply by May 1, 2027");
    expect(after).toHaveBeenCalledWith(couple);
  });

  it("one waypoint per moment, with the couple's photo where there is one", async () => {
    await render(couple);
    const stops = [...document.querySelectorAll("#tlItems li")];
    expect(stops).toHaveLength(3);
    expect(stops[1].querySelector("img")?.getAttribute("src")).toBe("https://x.supabase.co/m.jpg");
    expect(stops[0].querySelector("img")).toBeNull();
    expect(stops[2].querySelector("small")).toBeNull(); // no venue, no empty line
  });

  it("names both ends of the passage only when the couple gave a start", async () => {
    await render(couple);
    expect(texts(".passage")).toEqual(["Villa Lago"]);
    await render({ ...couple, fromPlace: "Milan" });
    expect(texts(".passage")).toEqual(["Milan to Villa Lago"]);
  });

  it("hides what the couple left empty", async () => {
    await render({ ...couple, story1: "", schedule: [] });
    for (const id of ["beginning", "schedule", "gallery"]) expect($(id).classList.contains("luma-empty")).toBe(true);
    expect($("couple").hidden).toBe(true);
  });

  it("won't send a letter nobody has sealed, then sends exactly what was chosen", async () => {
    await render(couple);
    const fetched = vi.fn(() => Promise.resolve({ ok: true } as Response));
    vi.stubGlobal("fetch", fetched);
    const send = async () => { $("rsvp-form").dispatchEvent(new Event("submit", { cancelable: true, bubbles: true })); await tick(); };
    $<HTMLInputElement>("rsvpName").value = "Mila";
    await send();
    expect(fetched).not.toHaveBeenCalled();
    expect($("rsvp-error").textContent).toMatch(/seal/);

    (document.querySelectorAll("#scale button")[1] as HTMLElement).click();
    const other = document.querySelector<HTMLInputElement>("#others input")!;
    other.value = "Ivan";
    other.dispatchEvent(new Event("input"));
    $("letter").click();
    await send();
    const sent = new URLSearchParams((fetched.mock.calls as unknown as [string, RequestInit][])[0][1].body as string);
    expect([sent.get("guest_names"), sent.get("attending"), sent.get("guest_count"), sent.get("plusone_name")]).toEqual(["Mila", "yes", "2", "Ivan"]);
    expect($("gone").hidden).toBe(false);
    expect($("rsvp-form").hidden).toBe(true);
  });

  it("staying ashore is a no, and a failed send says so and lets them try again", async () => {
    await render(couple);
    vi.stubGlobal("fetch", vi.fn(() => Promise.resolve({ ok: false, json: async () => ({ error: "Replies are closed." }) } as Response)));
    $<HTMLInputElement>("rsvpName").value = "Mila";
    $("ashore").click();
    expect(document.querySelector<HTMLInputElement>('[name="attending"][value="no"]')!.checked).toBe(true);
    $("rsvp-form").dispatchEvent(new Event("submit", { cancelable: true, bubbles: true }));
    await tick(); await tick();
    expect($("rsvp-error").textContent).toBe("Replies are closed.");
    expect($("gone").hidden).toBe(true);
    expect($<HTMLButtonElement>("rsvpSubmit").disabled).toBe(false);
  });
});

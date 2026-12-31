import { afterEach, describe, it, expect, vi } from "vitest";
import { $, couple, renderDesign, sends, texts } from "../test/studioPage";

/** The Tide on Twofold: the real page, its own script and the shared plumbing (_shared/kit.js) */
const render = (over: Record<string, unknown> = {}) => {
  // jsdom draws nothing: what is written in the sand stays as letters, as in a browser without canvas
  vi.stubGlobal("Neon", { word: () => null, draw: () => {} });
  vi.stubGlobal("Sand", { write: () => {}, feet: () => {}, reveal: () => {} });
  return renderDesign("tide", "luma-tide.js", { ...couple, ...over });
};
const feet = () => [...document.querySelectorAll<HTMLButtonElement>("#feet button")];

afterEach(() => { vi.restoreAllMocks(); vi.unstubAllGlobals(); });

describe("The Tide", () => {
  it("writes the names and the day in the sand", async () => {
    await render({ cardLine: "We met on a beach." });
    expect(texts("#names .nm")).toEqual(["Ana", "Boris"]);
    expect(texts("#heroDate")).toEqual(["June 12, 2027"]);
    expect(texts("#cardAbove, #cardLine")).toEqual(["Together with their families", "We met on a beach."]);
    expect($("dayVenue").textContent).toBe("Villa Lago");
    expect(document.body.classList.contains("typing")).toBe(true); // readable without its furrows
    expect(document.body.textContent).not.toMatch(/Ines|Mateo|Ibiza/);
  });

  it("leaves a line of foam for every moment, and drops what the couple didn't write", async () => {
    await render();
    expect(texts("#scheduleHeading")).toEqual(["From 16:00, as the tide comes in"]);
    expect(texts("#tlItems strong")).toEqual(["Ceremony", "Drinks", "Dinner"]);
    expect(texts("#tlItems .when")).toEqual(["16:00", "17:30", "19:00"]);
    await render({ schedule: [], story1: "" });
    for (const id of ["schedule", "story", "gallery"]) expect($(id).classList.contains("luma-empty")).toBe(true);
  });

  it("a yes: the name stays, with footprints for everyone who comes", async () => {
    await render();
    const { submit, body } = sends();
    $<HTMLInputElement>("rsvpName").value = "Mila";
    await submit();
    expect($("rsvp-error").textContent).toBe("Choose first: leave your name there, or let the sea take it.");
    $("stay").click(); feet()[1].click();
    expect(feet().filter((f) => f.classList.contains("on"))).toHaveLength(2);
    const guest = document.querySelector<HTMLInputElement>("#others input")!;
    guest.value = "Ivan"; guest.dispatchEvent(new Event("input", { bubbles: true }));
    await submit();
    expect(Object.fromEntries(body())).toMatchObject({ attending: "yes", guest_count: "2", plusone_name: "Ivan" });
  });

  it("a no: the sea takes it", async () => {
    await render();
    const { submit, body } = sends();
    $<HTMLInputElement>("rsvpName").value = "Mila";
    $("wane").click();
    expect($("wane").getAttribute("aria-pressed")).toBe("true");
    await submit();
    expect(body().get("attending")).toBe("no");
    expect($("rsvp-form").classList.contains("sent")).toBe(true);
  });
});

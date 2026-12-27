import { afterEach, describe, it, expect, vi } from "vitest";
import { $, couple, renderDesign, sends, texts } from "../test/studioPage";

/** Palm Springs on Twofold: the real page, its own script and the shared plumbing (_shared/kit.js) */
const render = (over: Record<string, unknown> = {}) => {
  // jsdom draws nothing: the names stay as glowing letters, as they do in a browser without canvas
  vi.stubGlobal("Neon", { word: () => null, draw: () => {} });
  return renderDesign("palm-springs", "luma-springs.js", { ...couple, ...over });
};
const keys = () => [...document.querySelectorAll<HTMLButtonElement>("#keys button")];

afterEach(() => { vi.restoreAllMocks(); vi.unstubAllGlobals(); });

describe("Palm Springs", () => {
  it("hangs the names, the day and the place", async () => {
    await render();
    expect(texts("#sign .nm")).toEqual(["Ana", "Boris"]);
    expect(texts("#board")).toEqual(["June 12, 2027"]);
    expect(texts(".letters p")).toEqual(["Saturday", "12", "June 2027"]);
    expect($("dayVenue").textContent).toBe("Villa Lago");
    expect(document.body.classList.contains("typing")).toBe(true); // readable without its tubes
  });

  it("has a door for every moment, and what's behind it is there to be read", async () => {
    await render();
    expect(texts("#tlItems .room strong")).toEqual(["Ceremony", "Drinks", "Dinner"]);
    expect(texts("#tlItems .door b")).toEqual(["16:00", "17:30", "19:00"]);
    expect(document.querySelectorAll("#tlItems .door[aria-hidden=true]")).toHaveLength(3);
    await render({ schedule: [], story1: "" });
    for (const id of ["schedule", "story", "gallery"]) expect($(id).classList.contains("luma-empty")).toBe(true);
  });

  it("gives one key to each guest, and takes one back", async () => {
    await render();
    const { submit, body } = sends();
    $<HTMLInputElement>("rsvpName").value = "Mila";
    await submit();
    expect($("rsvp-error").textContent).toBe("Take a key first, or light the NO.");
    keys()[1].click(); keys()[4].click(); keys()[5].click(); keys()[1].click();
    expect(keys().map((k) => k.getAttribute("aria-pressed"))).toEqual(["false", "false", "false", "false", "true", "true"]);
    const guest = document.querySelector<HTMLInputElement>("#others input")!;
    guest.value = "Ivan"; guest.dispatchEvent(new Event("input", { bubbles: true }));
    expect(texts("#hand span")).toEqual(["Mila", "Ivan"]);
    await submit();
    expect(Object.fromEntries(body())).toMatchObject({ attending: "yes", guest_count: "2", plusone_name: "Ivan" });
    expect($("goneSay").textContent).toBe("You’re checked in. See you by the pool.");
  });

  it("putting the last key back is no answer; lighting the NO is one", async () => {
    await render();
    const { submit, body } = sends();
    $<HTMLInputElement>("rsvpName").value = "Mila";
    keys()[0].click(); keys()[0].click();
    expect($("rsvp-form").classList.contains("undecided")).toBe(true);
    $("vacancy").click();
    expect($("vacancy").getAttribute("aria-pressed")).toBe("true");
    await submit();
    expect(body().get("attending")).toBe("no");
  });
});

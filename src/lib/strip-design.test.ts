import { afterEach, describe, it, expect, vi } from "vitest";
import { $, couple, renderDesign, sends, texts } from "../test/studioPage";

/** Palm Springs on Twofold: the real page, its own script and the shared plumbing (_shared/kit.js) */
const render = (over: Record<string, unknown> = {}) => {
  // jsdom draws nothing: the names stay as glowing letters, as they do in a browser without canvas
  vi.stubGlobal("Neon", { word: () => null, draw: () => {} });
  return renderDesign("palm-springs", "luma-springs.js", { ...couple, ...over });
};
const seats = () => [...document.querySelectorAll<HTMLButtonElement>("#seats button")];

afterEach(() => { vi.restoreAllMocks(); vi.unstubAllGlobals(); });

describe("Palm Springs", () => {
  it("hangs the names on the arch, and the day over the bay", async () => {
    await render();
    expect(texts("#sign .nm")).toEqual(["Ana", "Boris"]);
    expect(texts("#board")).toEqual(["June 12, 2027"]);
    expect(texts(".when p")).toEqual(["Saturday", "12", "June 2027"]);
    expect($("dayVenue").textContent).toBe("Villa Lago");
    expect(document.body.classList.contains("typing")).toBe(true); // readable without its tubes
  });

  it("has a hotel with a sign for every moment of the day", async () => {
    await render();
    expect(texts("#tlItems .bill strong")).toEqual(["Ceremony", "Drinks", "Dinner"]);
    expect(texts("#tlItems .bill b")).toEqual(["16:00", "17:30", "19:00"]);
    expect(document.querySelectorAll("#tlItems .snap")).toHaveLength(1);
    await render({ schedule: [], story1: "" });
    for (const id of ["schedule", "story", "gallery"]) expect($(id).classList.contains("luma-empty")).toBe(true);
  });

  it("gives a seat to each guest, and one can get out again", async () => {
    await render();
    const { submit, body } = sends();
    $<HTMLInputElement>("rsvpName").value = "Mila Petrova";
    await submit();
    expect($("rsvp-error").textContent).toBe("Tap a seat first, or let us drive on without you.");
    seats()[1].click(); seats()[4].click(); seats()[5].click(); seats()[1].click();
    expect(seats().map((k) => k.getAttribute("aria-pressed"))).toEqual(["false", "false", "false", "false", "true", "true"]);
    const guest = document.querySelector<HTMLInputElement>("#others input")!;
    guest.value = "Ivan"; guest.dispatchEvent(new Event("input", { bubbles: true }));
    expect(texts("#seats .taken span")).toEqual(["Mila", "Ivan"]);
    await submit();
    expect(Object.fromEntries(body())).toMatchObject({ attending: "yes", guest_count: "2", plusone_name: "Ivan" });
    expect($("goneSay").textContent).toBe("You’re in. See you on the strip.");
  });

  it("an empty car is no answer; letting it drive on is one", async () => {
    await render();
    const { submit, body } = sends();
    $<HTMLInputElement>("rsvpName").value = "Mila";
    seats()[0].click(); seats()[0].click();
    expect($("rsvp-form").classList.contains("undecided")).toBe(true);
    $("without").click();
    expect($("without").getAttribute("aria-pressed")).toBe("true");
    await submit();
    expect(body().get("attending")).toBe("no");
  });
});

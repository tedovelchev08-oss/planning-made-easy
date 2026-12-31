import { afterEach, describe, it, expect, vi } from "vitest";
import { $, couple, renderDesign, sends, texts } from "../test/studioPage";

/** Amalfi on Twofold: the real page, its own script and the shared plumbing (_shared/kit.js) */
const render = (over: Record<string, unknown> = {}) => renderDesign("amalfi", "luma-lemons.js", { ...couple, ...over });

afterEach(() => { vi.restoreAllMocks(); vi.unstubAllGlobals(); });

describe("Amalfi", () => {
  it("paints the names on the plate and prints the day on the label", async () => {
    await render();
    expect(texts("#names .nm")).toEqual(["Ana", "Boris"]);
    expect(texts("#endNames span")).toEqual(["Ana", "Boris"]);
    expect(texts("#label .wk, #label .dy, #label .mo")).toEqual(["Saturday", "12", "June 2027"]);
    expect(texts("#dayVenue, #dayAddr")).toEqual(["Villa Lago", "Via Regina 40, Lake Como"]);
  });

  it("puts their photograph on the tiles, or painted tiles without one", async () => {
    await render({ heroPhoto: "", storyPhoto: "" });
    expect($("couple").getAttribute("src")).toBe("assets/tiles.webp");
    expect($("mural").classList.contains("drawn")).toBe(true);
  });

  it("writes the hours as a menu, and leaves out what the couple didn't write", async () => {
    await render();
    expect(texts("#tlItems strong")).toEqual(["Ceremony", "Drinks", "Dinner"]);
    await render({ schedule: [], story1: "", story2: "", heroPhoto: "", storyPhoto: "" });
    for (const id of ["schedule", "gallery", "story"]) expect($(id).classList.contains("luma-empty")).toBe(true);
  });

  it("turns a tile for each guest, with their name on it", async () => {
    await render();
    const { submit, body } = sends();
    $<HTMLInputElement>("rsvpName").value = "Mila Petrova";
    await submit();
    expect($("rsvp-error").textContent).toBe("Turn a tile first, or tell us you can’t come.");
    const tile = (n: number) => document.querySelectorAll<HTMLButtonElement>(".azulejo")[n - 1];
    tile(4).click(); tile(1).click(); tile(2).click(); tile(2).click(); tile(6).click();
    const guest = document.querySelector<HTMLInputElement>("#others input")!;
    guest.value = "Ivan"; guest.dispatchEvent(new Event("input", { bubbles: true }));
    expect([...document.querySelectorAll(".azulejo.turned .name")].map((s) => s.textContent)).toEqual(["Ivan", "Mila", ""]);
    await submit();
    expect(Object.fromEntries(body())).toMatchObject({ guest_names: "Mila Petrova", attending: "yes", guest_count: "3", plusone_name: "Ivan" });
    expect($("goneSay").textContent).toBe("You’re part of the wall now. Come hungry.");
  });

  it("a no gets a lemon", async () => {
    await render();
    const { submit, body } = sends();
    $<HTMLInputElement>("rsvpName").value = "Mila";
    $("cant").click();
    expect(texts("#say, #sendSay")).toEqual(["Then take a lemon, with our love", "Send our regrets"]);
    await submit();
    expect(body().get("attending")).toBe("no");
  });
});

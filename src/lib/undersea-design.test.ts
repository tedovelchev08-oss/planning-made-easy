import { afterEach, describe, it, expect, vi } from "vitest";
import { $, couple, renderDesign, sends, texts } from "../test/studioPage";

/** Under the Surface on Twofold: the real page, its own script and the shared plumbing (_shared/kit.js) */
const render = (over: Record<string, unknown> = {}) => renderDesign("undersea", "luma-undersea.js", { ...couple, ...over });
const shell = (n: number) => document.querySelectorAll<HTMLButtonElement>("#shells button")[n - 1];
const pearls = () => [...document.querySelectorAll<HTMLElement>("#shells .open")].map((b) => b.textContent);

afterEach(() => { vi.restoreAllMocks(); vi.unstubAllGlobals(); });

describe("Under the Surface", () => {
  it("keeps the names and the day as real words behind the light and the fish", async () => {
    await render();
    expect(texts("#names")).toEqual(["Ana&Boris"]);
    expect(texts(".week, #dayNumber, .month")).toEqual(["Saturday", "12", "June 2027"]);
    expect(texts("#dayVenue, #dayAddr")).toEqual(["Villa Lago", "Via Regina 40, Lake Como"]);
  });

  it("goes down through their hours, and leaves out what the couple didn't write", async () => {
    await render();
    expect(texts("#tlItems strong")).toEqual(["Ceremony", "Drinks", "Dinner"]);
    await render({ schedule: [], story1: "", rsvpEmailText: "" });
    for (const id of ["schedule", "gallery", "story"]) expect($(id).classList.contains("luma-empty")).toBe(true);
    expect($("ask").hidden).toBe(true);
  });

  it("opens a shell with a pearl for each guest, and shuts them all for a no", async () => {
    await render();
    expect(document.querySelectorAll("#shells button")).toHaveLength(6);
    ($("rsvpName") as HTMLInputElement).value = "Mila Petrova";
    $("rsvpName").dispatchEvent(new Event("input", { bubbles: true }));
    shell(2).click(); shell(4).click();
    expect(($("rsvp-guest-count") as HTMLSelectElement).value).toBe("2");
    expect(pearls()).toHaveLength(2);
    expect(pearls()[0]).toBe("Mila");
    shell(4).click();
    expect(($("rsvp-guest-count") as HTMLSelectElement).value).toBe("1");
    $("stay").click();
    expect(pearls()).toEqual([]);
    expect(new FormData($("rsvp-form") as HTMLFormElement).get("attending")).toBe("no");
  });
});

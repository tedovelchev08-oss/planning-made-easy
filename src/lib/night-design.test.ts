import { afterEach, beforeEach, describe, it, expect, vi } from "vitest";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { $, couple, renderDesign, sends, texts } from "../test/studioPage";

/** Celestial on Twofold: the real page, its computed sky (sky.js) and the shared plumbing (_shared/kit.js) */
type Night = { lst: number; age: number; frame: number; lit: number; phase: string; shower: string };
type Sky = { night(iso: string): Night };
const SKY = readFileSync(resolve(__dirname, "../../public/designs/celestial/sky.js"), "utf8");
const sky = () => (window as unknown as { Sky: Sky }).Sky;
const render = (over: Record<string, unknown> = {}) => renderDesign("celestial", "luma-night.js", { ...couple, ...over });

beforeEach(() => { vi.spyOn(HTMLCanvasElement.prototype, "getContext").mockReturnValue(null); new Function(SKY)(); });
afterEach(() => { vi.restoreAllMocks(); vi.unstubAllGlobals(); });

describe("Celestial's sky", () => {
  it("knows the moon of a given night", () => {
    // new moon 2 August 2027 (a total solar eclipse), full moon 17 August 2027
    expect(sky().night("2027-08-02")).toMatchObject({ phase: "New Moon" });
    expect(sky().night("2027-08-17")).toMatchObject({ phase: "Full Moon" });
    expect(sky().night("2027-08-17").lit).toBeGreaterThan(97);
    expect(sky().night("2027-06-12")).toMatchObject({ phase: "First Quarter" });
  });

  it("names a meteor shower only on its nights", () => {
    expect(sky().night("2027-08-12").shower).toBe("the Perseids");
    expect(sky().night("2027-06-12").shower).toBe("");
  });

  it("turns with the year: the same hour, half a year later, shows the other half of the sky", () => {
    const apart = Math.abs(sky().night("2027-06-12").lst - sky().night("2027-12-12").lst);
    expect(Math.min(apart, 24 - apart)).toBeGreaterThan(11.5);
  });
});

describe("Celestial", () => {
  it("hangs the names in the sky and draws that night's chart", async () => {
    await render();
    expect(texts("#light .nm")).toEqual(["Ana", "Boris"]);
    expect(texts("#light p")).toEqual(["June 12, 2027"]);
    expect(texts("#phaseName")).toEqual(["First Quarter"]);
    expect(document.querySelectorAll("#chart .star").length).toBeGreaterThan(50);
    expect($("dayVenue").textContent).toBe("Villa Lago");
  });

  it("says how far the sky has turned by each moment, past midnight too", async () => {
    await render({ schedule: [{ time: "16:00", title: "Ceremony" }, { time: "19:00", title: "Dinner" }, { time: "00:30", title: "Last dance" }] });
    expect(texts("#tlItems strong")).toEqual(["Ceremony", "Dinner", "Last dance"]);
    expect(texts("#tlItems em")).toEqual(["the sky has turned 45°", "the sky has turned 128°"]);
    await render({ schedule: [], story1: "" });
    for (const id of ["schedule", "story", "gallery"]) expect($(id).classList.contains("luma-empty")).toBe(true);
  });

  it("brings a star into focus for each guest", async () => {
    await render();
    const { submit, body } = sends();
    $<HTMLInputElement>("rsvpName").value = "Mila";
    await submit();
    expect($("rsvp-error").textContent).toBe("Bring your star into focus first, or tell us you can’t make it.");
    $("clear").click(); $("more").click();
    expect($("manySay").textContent).toBe("2 stars, one for each of you");
    const guest = document.querySelector<HTMLInputElement>("#others input")!;
    guest.value = "Ivan"; guest.dispatchEvent(new Event("input", { bubbles: true }));
    expect(texts("#labels span")).toEqual(["Mila", "Ivan"]);
    await submit();
    expect(Object.fromEntries(body())).toMatchObject({ attending: "yes", guest_count: "2", plusone_name: "Ivan" });
    expect($("goneSay").textContent).toBe("Your star is in our sky now. See you under it.");
  });

  it("a no brings the clouds over", async () => {
    await render();
    const { submit, body } = sends();
    $<HTMLInputElement>("rsvpName").value = "Mila";
    $("clouded").click();
    expect(texts("#say, #sendSay")).toEqual(["Clouds have come over", "Let us know"]);
    await submit();
    expect(body().get("attending")).toBe("no");
  });
});

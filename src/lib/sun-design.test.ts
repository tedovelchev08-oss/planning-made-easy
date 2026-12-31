import { afterEach, describe, it, expect, vi } from "vitest";
import { $, couple, renderDesign, sends, texts } from "../test/studioPage";

/** Palm Shadow on Twofold: the real page, its own script and the shared plumbing (_shared/kit.js) */
const render = (over: Record<string, unknown> = {}) => renderDesign("palm-shadow", "luma-shadow.js", { ...couple, cardAbove: "Together with their families", ...over });
const panes = () => [...document.querySelectorAll<HTMLButtonElement>("#panes button")];

afterEach(() => { vi.restoreAllMocks(); vi.unstubAllGlobals(); });

describe("Palm Shadow", () => {
  it("casts the names and prints the day", async () => {
    const after = await render();
    expect(texts("#cast .nm")).toEqual(["Ana", "Boris"]);
    expect(texts("#castNight .nm")).toEqual(["Ana", "Boris"]);
    expect(texts("#cast .when")).toEqual(["June 12, 2027"]);
    expect(texts(".round p")).toEqual(["Saturday", "12", "June 2027"]);
    expect($("dayVenue").textContent).toBe("Villa Lago");
    expect(texts(".by")).toEqual(["Kindly reply by May 1, 2027"]);
    expect(after).toHaveBeenCalledTimes(1);
  });

  it("marks the sundial from the first moment to the last", async () => {
    await render();
    expect(texts("#marks b")).toEqual(["16:00", "17:30", "19:00"]);
    expect([...document.querySelectorAll("#tlItems li")].map((li) => li.getAttribute("data-a"))).toEqual(["55", "0", "-55"]);
    expect(document.querySelectorAll("#tlItems img")).toHaveLength(1);
  });

  it("leaves out what the couple didn't write", async () => {
    await render({ story1: "", schedule: [] });
    for (const id of ["story", "schedule", "gallery"]) expect($(id).classList.contains("luma-empty")).toBe(true);
    expect($("couple").hidden).toBe(true);
  });

  it("waits for the shutters, then sends one pane for each guest", async () => {
    await render();
    const { submit, body } = sends();
    $<HTMLInputElement>("rsvpName").value = "Mila";
    await submit();
    expect($("rsvp-error").textContent).toBe("Open the shutters first, or stay in the shade.");
    $("cord").click();
    panes()[2].click();
    const guest = document.querySelector<HTMLInputElement>("#others input")!;
    guest.value = "Ivan"; guest.dispatchEvent(new Event("input", { bubbles: true }));
    expect(panes().map((b) => b.textContent)).toEqual(["Mila", "Ivan", "…", "+", "+", "+"]);
    await submit();
    expect(Object.fromEntries(body())).toMatchObject({ guest_names: "Mila", attending: "yes", guest_count: "3", plusone_name: "Ivan" });
    expect($("goneSay").textContent).toBe("Your light is on. See you there.");
  });

  it("says no from the shade, and never claims a reply that didn't arrive", async () => {
    await render();
    const { submit, body } = sends({ ok: false, json: async () => ({ error: "Lots of answers just now." }) });
    $<HTMLInputElement>("rsvpName").value = "Mila";
    $("stay").click();
    await submit();
    expect(body().get("attending")).toBe("no");
    expect($("rsvp-error").textContent).toBe("Lots of answers just now.");
    expect($("gone").hidden).toBe(true);
    expect($<HTMLInputElement>("rsvpName").disabled).toBe(false);
  });
});

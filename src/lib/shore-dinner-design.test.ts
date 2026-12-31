import { afterEach, describe, it, expect, vi } from "vitest";
import { $, couple, renderDesign, sends, texts } from "../test/studioPage";

/** Dinner on the Shore on Twofold: the real page, its own script and the shared plumbing (_shared/kit.js) */
const render = (over: Record<string, unknown> = {}) => renderDesign("shore-dinner", "luma-dinner.js", { ...couple, ...over });
const seat = (n: number) => document.querySelectorAll<HTMLButtonElement>("#seats button")[n - 1];
const places = () => [...document.querySelectorAll<HTMLElement>("#names6 .lit")].map((p) => p.textContent);

afterEach(() => { vi.restoreAllMocks(); vi.unstubAllGlobals(); });

describe("Dinner on the Shore", () => {
  it("keeps the names on the cloth and the day on the menu as real words", async () => {
    await render();
    expect(texts("#names")).toEqual(["Ana&Boris"]);
    expect(texts("#menuDate b, #dayVenue, #dayAddr, #rowTime, #rowDress")).toEqual(["12", "Villa Lago", "Via Regina 40, Lake Como", "16:00", "Black tie"]);
  });

  it("burns down through their hours, and leaves out what the couple didn't write", async () => {
    await render();
    expect(texts("#tlItems strong")).toEqual(["Ceremony", "Drinks", "Dinner"]);
    await render({ schedule: [], story1: "", rsvpEmailText: "" });
    for (const id of ["schedule", "gallery", "story"]) expect($(id).classList.contains("luma-empty")).toBe(true);
    expect($("ask").hidden).toBe(true);
  });

  it("lights a place for each guest and sends who is coming", async () => {
    await render();
    const { submit, body } = sends();
    $<HTMLInputElement>("rsvpName").value = "Mila Petrova";
    await submit();
    expect($("rsvp-error").textContent).toBe("Take a seat first, or tell us you can’t come.");
    seat(5).click(); seat(4).click();
    const guest = document.querySelector<HTMLInputElement>("#others input")!;
    guest.value = "Ivan Petrov"; guest.dispatchEvent(new Event("input", { bubbles: true }));
    expect(places()).toEqual(["Ivan", "Mila"]);
    await submit();
    expect(Object.fromEntries(body())).toMatchObject({ guest_names: "Mila Petrova", attending: "yes", guest_count: "2", plusone_name: "Ivan Petrov" });
    expect($("goneSay").textContent).toBe("Your candle is lit. See you at the table.");
  });

  it("standing up again takes the yes back, and a no puts the candles out", async () => {
    await render();
    seat(3).click(); seat(3).click();
    expect($("rsvp-form").classList.contains("undecided")).toBe(true);
    seat(1).click(); $("stay").click();
    expect(places()).toEqual([]);
    expect(texts("#say, #sendSay")).toEqual(["We’ll raise a glass to you", "Send our regrets"]);
  });
});

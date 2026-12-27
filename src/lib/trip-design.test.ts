import { afterEach, describe, it, expect, vi } from "vitest";
import { $, couple, renderDesign, sends, texts } from "../test/studioPage";

/** Riviera on Twofold: the real page, its own script and the shared plumbing (_shared/kit.js) */
const render = (over: Record<string, unknown> = {}) => renderDesign("riviera", "luma-trip.js", { ...couple, ...over });
const labels = () => [...document.querySelectorAll<HTMLElement>("#pile .label")].filter((l) => !l.hidden).map((l) => l.textContent);

afterEach(() => { vi.restoreAllMocks(); vi.unstubAllGlobals(); });

describe("Riviera", () => {
  it("prints the names on the poster and the day on the ticket", async () => {
    await render({ heroPlace: "Lake Como" });
    expect(texts("#names")).toEqual(["Ana & Boris"]);
    expect(texts(".big b, .big i")).toEqual(["12", "Saturday", "June"]);
    expect(texts("#dayVenue, #dayAddr")).toEqual(["Villa Lago", "Via Regina 40, Lake Como"]);
    expect($("heroPlace").textContent).toBe("Lake Como");
  });

  it("writes the postcard for them until they write their own", async () => {
    await render();
    expect($("greeting").textContent).toBe("Dear you,");
    expect($("note").textContent).toBe("We’re getting married on June 12, 2027, at Villa Lago. Come and celebrate with us by the sea.");
    await render({ postcardGreeting: "Ciao!", postcardNote: "Bring a hat." });
    expect(texts("#greeting, #note")).toEqual(["Ciao!", "Bring a hat."]);
    $("turnover").click();
    expect($("card").classList.contains("over")).toBe(true);
  });

  it("stamps every stop, and leaves out what the couple didn't write", async () => {
    await render();
    expect(texts("#tlItems strong")).toEqual(["Ceremony", "Drinks", "Dinner"]);
    await render({ schedule: [], story1: "", rsvpEmailText: "" });
    for (const id of ["schedule", "gallery", "letter"]) expect($(id).classList.contains("luma-empty")).toBe(true);
    expect($("ask").hidden).toBe(true);
  });

  it("offers music only when the couple chose some", async () => {
    await render({ music: { enabled: false, track: "gnossienne" } });
    expect($("music-toggle-btn").hidden).toBe(true);
    await render({ music: { enabled: true, track: "couple", coupleUrl: "https://x.supabase.co/song.mp3" } });
    expect($("music-toggle-btn").hidden).toBe(false);
    expect($("bg-music-audio").getAttribute("src")).toBe("https://x.supabase.co/song.mp3");
  });

  it("packs a case for each guest and checks them in", async () => {
    await render();
    const { submit, body } = sends();
    $<HTMLInputElement>("rsvpName").value = "Mila";
    await submit();
    expect($("rsvp-error").textContent).toBe("Pack a case first, or tell us you can’t come.");
    $("pack").click(); $("more").click(); $("more").click();
    const guest = document.querySelector<HTMLInputElement>("#others input")!;
    guest.value = "Ivan"; guest.dispatchEvent(new Event("input", { bubbles: true }));
    expect(document.querySelectorAll("#pile .case")).toHaveLength(3);
    expect(labels()).toEqual(["Mila", "Ivan"]);
    await submit();
    expect(Object.fromEntries(body())).toMatchObject({ guest_names: "Mila", attending: "yes", guest_count: "3", plusone_name: "Ivan" });
    expect($("goneSay").textContent).toBe("Checked in, all the way. See you there.");
  });

  it("a no gets a postcard", async () => {
    await render();
    const { submit, body } = sends();
    $<HTMLInputElement>("rsvpName").value = "Mila";
    $("stay").click();
    expect(texts("#say, #sendSay")).toEqual(["We’ll send you a postcard", "Send our regrets"]);
    await submit();
    expect(body().get("attending")).toBe("no");
  });
});

import { afterEach, describe, it, expect, vi } from "vitest";
import { $, couple, renderDesign, sends, texts } from "../test/studioPage";

/** Riviera on Twofold: the real page, its own script and the shared plumbing (_shared/kit.js) */
const render = (over: Record<string, unknown> = {}) => renderDesign("riviera", "luma-trip.js", { ...couple, ...over });
const tag = (n: number) => document.querySelectorAll<HTMLButtonElement>("#tags button")[n - 1];
const tied = () => [...document.querySelectorAll<HTMLElement>("#tags .tied")].map((l) => l.textContent);

afterEach(() => { vi.restoreAllMocks(); vi.unstubAllGlobals(); });

describe("Riviera", () => {
  it("prints the names on the poster and the day in the lifebuoy", async () => {
    await render({ heroPlace: "Lake Como" });
    expect(texts("#names")).toEqual(["Ana & Boris"]);
    expect(texts(".date b, .date i")).toEqual(["Saturday", "12", "June 2027"]);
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

  it("moors at every hour, and leaves out what the couple didn't write", async () => {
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

  it("ties on a label for each guest, named as they are typed", async () => {
    await render();
    const { submit, body } = sends();
    $<HTMLInputElement>("rsvpName").value = "Mila Petrova";
    await submit();
    expect($("rsvp-error").textContent).toBe("Tie on a label first, or tell us you can’t come.");
    tag(1).click(); tag(3).click(); tag(2).click();
    const guest = document.querySelector<HTMLInputElement>("#others input")!;
    guest.value = "Ivan Petrov"; guest.dispatchEvent(new Event("input", { bubbles: true }));
    expect(tied()).toEqual(["Mila", "", "Ivan"]);
    tag(2).click();
    expect(tied()).toEqual(["Mila", "Ivan"]);
    await submit();
    expect(Object.fromEntries(body())).toMatchObject({ guest_names: "Mila Petrova", attending: "yes", guest_count: "2", plusone_name: "Ivan Petrov" });
    expect($("goneSay").textContent).toBe("Your place aboard is kept. See you there.");
  });

  it("untying the last label takes the yes back", async () => {
    await render();
    tag(2).click(); tag(2).click();
    expect(tied()).toEqual([]);
    expect($("rsvp-form").classList.contains("undecided")).toBe(true);
  });

  it("a no gets a postcard", async () => {
    await render();
    const { submit, body } = sends();
    $<HTMLInputElement>("rsvpName").value = "Mila";
    $("stay").click();
    expect(texts("#say, #sendSay")).toEqual(["We’ll write from the sea", "Send our regrets"]);
    await submit();
    expect(body().get("attending")).toBe("no");
  });
});

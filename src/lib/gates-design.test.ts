import { afterEach, describe, it, expect, vi } from "vitest";
import { $, couple, renderDesign, sends, texts } from "../test/studioPage";

/** Starlight, Sunrise, Paradise and Passage on Twofold: the real pages, their own scripts, _shared/kit.js and _shared/gate.js */
const GATES = [["starlight", ".star", "Send it up"], ["sunrise", ".bird", "Send it"], ["paradise", ".bud", "Send it on the wind"], ["passage", ".seat", "Cast off"], ["wildflower", ".stem", "Send the bunch"], ["rosewater", ".pull", "Let it float"], ["aegean", ".bell", "Ring it out"], ["jackpot", ".coin", "Pull the lever"]] as const;
const render = (id: string, over: Record<string, unknown> = {}) => renderDesign(id, `luma-${id}.js`, { ...couple, ...over });
const value = (id: string) => ($(id) as HTMLInputElement).value;
const type = (e: HTMLInputElement, v: string) => { e.value = v; e.dispatchEvent(new Event("input", { bubbles: true })); };

afterEach(() => { vi.restoreAllMocks(); vi.unstubAllGlobals(); });

describe.each(GATES)("%s", (id, thing, send) => {
  const one = (n: number) => document.querySelectorAll<HTMLButtonElement>(`#rsvp ${thing}`)[n - 1];
  const open = () => [...document.querySelectorAll(`#rsvp ${thing}[aria-pressed="true"]`)].map((b) => b.textContent);

  it("puts their names over the gate, and their day and hours below it", async () => {
    await render(id);
    expect(texts("#names")).toEqual(["Ana&Boris"]);
    expect(texts(".week, #dayNumber, .month").join(" ")).toMatch(/^Saturday 12 June/);
    expect(texts("#dayVenue, #dayAddr")).toEqual(["Villa Lago", "Via Regina 40, Lake Como"]);
    expect(texts("#tlItems strong")).toEqual(["Ceremony", "Drinks", "Dinner"]);
    expect(texts("#tlItems b")).toEqual(["16:00", "17:30", "19:00"]);
    expect(document.querySelectorAll("#tlItems .stood, #tlItems .afloat, #tlItems .hung")).toHaveLength(1);
  });

  it("leaves out what the couple didn't write", async () => {
    await render(id, { schedule: [], story1: "", rsvpEmailText: "", date: "" });
    for (const s of ["schedule", "gallery", "story"]) expect($(s).classList.contains("luma-empty")).toBe(true);
    expect($("ask").hidden).toBe(true);
    expect(document.body.classList.contains("no-date")).toBe(true);
  });

  it("is answered by touching one for each guest, and sends who is coming", async () => {
    await render(id);
    const post = sends();
    expect(document.querySelectorAll(`#rsvp ${thing}`)).toHaveLength(6);
    type($("rsvpName") as HTMLInputElement, "Mila Petrova");
    await post.submit();
    expect($("rsvp-error").textContent).toMatch(/first, or tell us/);
    one(2).click(); one(5).click();
    type(document.querySelector<HTMLInputElement>("#others input")!, "Ivan Petrov");
    expect(open()).toEqual(expect.arrayContaining(["Mila", "Ivan"]));
    expect(texts("#sendSay")).toEqual([send]);
    await post.submit();
    expect(post.body().get("attending")).toBe("yes");
    expect(post.body().get("guest_count")).toBe("2");
    expect(post.body().get("plusone_name")).toBe("Ivan Petrov");
  });

  it("lifts the corner object out of the way of words, and brings it back", async () => {
    await render(id);
    const { Gate: gate, Kit: kit } = window as unknown as { Gate: { busy: () => boolean }; Kit: { sections: () => unknown[] } };
    kit.sections = () => [[$("story"), "Our story"]];   // nothing has a height here, so the page would find none
    vi.spyOn($("closing"), "getBoundingClientRect").mockReturnValue({ top: 5000 } as DOMRect);
    vi.spyOn(document.querySelector("#guide > :not(#guideSay)")!, "getBoundingClientRect").mockReturnValue({ width: 90, height: 90, left: 290, right: 380, top: 0, bottom: 90 } as DOMRect);
    const scroll = async () => { window.dispatchEvent(new Event("scroll")); await new Promise((r) => setTimeout(r, 400)); };
    const top = $("top").classList;
    gate.busy = () => true; await scroll();
    expect(top.contains("shown")).toBe(true); expect(top.contains("aside")).toBe(true);
    gate.busy = () => false; await scroll();
    expect(top.contains("aside")).toBe(false);
  });

  it("takes one back, and all of them for a no", async () => {
    await render(id);
    one(1).click(); one(3).click(); one(3).click();
    expect(value("rsvp-guest-count")).toBe("1");
    $("stay").click();
    expect(open()).toEqual([]);
    expect(new FormData($("rsvp-form") as HTMLFormElement).get("attending")).toBe("no");
  });
});

describe("Sunrise's sky", () => {
  it("reads the couple's hours however they wrote them", async () => {
    await render("sunrise", { schedule: [{ time: "4:00 PM", title: "Ceremony", venue: "" }, { time: "late", title: "Dancing", venue: "" }, { time: "", title: "Home", venue: "" }] });
    expect(texts("#tlItems strong")).toEqual(["Ceremony", "Dancing", "Home"]);
    expect(document.documentElement.style.getPropertyValue("--a")).toMatch(/^\d+ \d+ \d+$/);
  });
});

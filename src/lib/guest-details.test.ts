import { describe, it, expect } from "vitest";
import { goodToKnowOf, menuOf, parseDetails, questionsOf, toggleDrink, webLink } from "../../api/_lib/guestDetails";
import { replyTotals, withAllergies } from "./replyDetails";
import type { RsvpEntry } from "./data";

describe("the couple's extra questions", () => {
  it("are null when none is switched on", () => {
    expect(questionsOf(undefined)).toBeNull();
    expect(questionsOf({ drinks: false })).toBeNull();
    expect(questionsOf({ transfer: true })).toEqual({ drinks: false, transfer: true, allergies: false });
  });

  it("nothing alcoholic and the other drinks rule each other out", () => {
    expect(toggleDrink(["red", "beer"], "none")).toEqual(["none"]);
    expect(toggleDrink(["none"], "red")).toEqual(["red"]);
    expect(toggleDrink(["red", "beer"], "red")).toEqual(["beer"]);
  });

  it("only known answers are accepted", () => {
    expect(parseDetails(null)).toBeNull();
    expect(parseDetails({})).toBeNull();
    expect(parseDetails({ drinks: ["red", "red"], seats: 0, allergies: " nuts ", extra: 1 })).toEqual({ drinks: ["red"], seats: 0, allergies: "nuts" });
    for (const bad of [[], "x", { drinks: ["absinthe"] }, { drinks: "red" }, { seats: 13 }, { seats: -1 }, { seats: 1.5 }, { allergies: "x".repeat(201) }]) {
      expect(parseDetails(bad), JSON.stringify(bad)).toBeUndefined();
    }
  });
});

describe("the couple's menu", () => {
  it("drops blanks and repeats, and keeps eight dishes of sixty letters", () => {
    expect(menuOf(undefined)).toEqual([]);
    expect(menuOf("lamb")).toEqual([]);
    expect(menuOf([" Lamb ", "", "lamb", null, "Sea bass"])).toEqual(["Lamb", "Sea bass"]);
    expect(menuOf(Array.from({ length: 12 }, (_, i) => `${i}`.repeat(70)))).toHaveLength(8);
    expect(menuOf(["x".repeat(70)])[0]).toHaveLength(60);
  });
});

describe("good to know", () => {
  it("keeps web links only, as people type them", () => {
    expect(webLink("hotel-lago.it")).toBe("https://hotel-lago.it/");
    expect(webLink("https://hotel-lago.it/rooms")).toBe("https://hotel-lago.it/rooms");
    for (const bad of ["", "javascript:alert(1)", "data:text/html,x", "the one by the lake", "mailto:a@b.c"]) expect(webLink(bad), bad).toBe("");
  });

  it("drops what's empty, and is null when nothing is left", () => {
    expect(goodToKnowOf({ stays: [{ name: " ", note: "x" }], travel: "  " })).toBeNull();
    expect(goodToKnowOf({ stays: [{ name: "Belvedere", url: "javascript:alert(1)" }], gifts: "None" }))
      .toEqual({ stays: [{ name: "Belvedere", note: "", url: "" }], travel: "", children: "", gifts: "None" });
  });
});

describe("what the replies add up to", () => {
  const reply = (name: string, at: number, p: Partial<RsvpEntry>): RsvpEntry =>
    ({ id: `${name}${at}`, name, at, answer: "yes", meal: null, note: "", source: "link", synced: false, ...p }) as RsvpEntry;

  it("counts each guest's latest answer once, and nobody who declined", () => {
    expect(replyTotals([
      reply("Priya", 1, { details: { drinks: ["beer"], seats: 4 } }),
      reply("priya ", 2, { details: { drinks: ["red", "white"], seats: 2 } }),
      reply("Tom", 3, { details: { drinks: ["red"], seats: 0, allergies: "nuts" } }),
      reply("Ivan", 4, { details: { seats: 3 } }),
      reply("Ivan", 5, { answer: "no" }),
    ])).toEqual({
      drinks: [{ drink: "white", replies: 1 }, { drink: "red", replies: 2 }],
      seats: 2, allergies: [{ name: "Tom", text: "nuts" }],
    });
  });

  it("is null without any", () => expect(replyTotals([reply("Priya", 1, {})])).toBeNull());

  it("a guest's allergies join what the couple wrote, once", () => {
    expect(withAllergies(null, "nuts")).toBe("nuts");
    expect(withAllergies("Vegetarian", "nuts")).toBe("Vegetarian, nuts");
    expect(withAllergies("Vegetarian, Nuts", "nuts")).toBe("Vegetarian, Nuts");
    expect(withAllergies("Vegetarian", undefined)).toBe("Vegetarian");
  });
});

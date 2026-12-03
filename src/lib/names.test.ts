import { describe, it, expect } from "vitest";
import { splitNames } from "./names";

describe("splitNames", () => {
  it("splits at an ampersand, or at \"and\" in the couple's language", () => {
    expect(splitNames("Ana & Boris", "en-US")).toEqual(["Ana", "Boris"]);
    expect(splitNames("Camille et Hugo", "fr-FR")).toEqual(["Camille", "Hugo"]);
    expect(splitNames("Lucía y Marco", "es-ES")).toEqual(["Lucía", "Marco"]);
    expect(splitNames("Jonas und Lena", "de-DE")).toEqual(["Jonas", "Lena"]);
    expect(splitNames("Giulia e Luca", "it-IT")).toEqual(["Giulia", "Luca"]);
    expect(splitNames("Maya and Theo", "it-IT")).toEqual(["Maya", "Theo"]);
  });

  it("leaves names alone otherwise", () => {
    expect(splitNames("Ana E Costa & Ben", "it-IT")).toEqual(["Ana E Costa", "Ben"]);
    expect(splitNames("Ana E Costa and Ben", "en-GB")).toEqual(["Ana E Costa", "Ben"]);
    expect(splitNames("Ana", "en-US")).toEqual(["Ana", ""]);
  });
});

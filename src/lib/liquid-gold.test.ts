import { existsSync, readFileSync, statSync } from "node:fs";
import { resolve } from "node:path";
import { beforeEach, describe, expect, it, vi } from "vitest";

/* public/designs/liquid-gold/cast.js: the couple's initials and their date in cast gold */
const DIR = resolve(__dirname, "../../public/designs/liquid-gold");
type Cast = { letter(n: string): string; figures(n: string): string; mark(h: HTMLElement, a: string, b: string): boolean };
const cast = () => (window as unknown as { LGCast: Cast }).LGCast;

beforeEach(() => {
  document.body.innerHTML = '<div id="host"></div>';
  vi.spyOn(HTMLCanvasElement.prototype, "getContext").mockReturnValue(null);
  new Function(readFileSync(resolve(DIR, "cast.js"), "utf8"))();
});

describe("Liquid Gold's cast letters", () => {
  it("finds the letter to cast, without its accent", () => {
    expect(["Ana", " boris", "Élodie", "Ørsted", "Łucja", "Žana"].map((n) => cast().letter(n))).toEqual(["A", "B", "E", "O", "L", "Z"]);
  });

  it("casts nothing for a letter there is no gold for, so the names stay large", () => {
    const host = document.getElementById("host")!;
    expect(cast().mark(host, "Ана", "Борис")).toBe(false);
    expect(cast().mark(host, "Ana", "")).toBe(false);
    expect(host.children).toHaveLength(0);
  });

  it("draws the two initials with the & between them", () => {
    const host = document.getElementById("host")!;
    expect(cast().mark(host, "Ana", "Boris")).toBe(true);
    expect([...host.children].map((c) => c.className)).toEqual(["cast-letter", "cast-amp", "cast-letter"]);
  });

  it("sets a number in figures and leaves anything else to the page", () => {
    expect(cast().figures("12").match(/f-\d\.webp/g)).toEqual(["f-1.webp", "f-2.webp"]);
    expect(cast().figures("June")).toBe("");
  });

  it("has a file for every letter and figure, none of them heavy", () => {
    const files = [..."ABCDEFGHIJKLMNOPQRSTUVWXYZ"].map((c) => `l-${c}`).concat("l-amp", [..."0123456789"].map((c) => `f-${c}`), "merge", "spill");
    for (const f of files) {
      const p = resolve(DIR, `assets/cast/${f}.webp`);
      expect(existsSync(p), f).toBe(true);
      expect(statSync(p).size, f).toBeLessThan(260 * 1024);
    }
  });
});

describe("Mirror Palace's opening", () => {
  it("has a film, a first and a last picture for a phone and for a laptop", () => {
    for (const shape of ["tall", "wide"])
      for (const f of [`hall-${shape}.mp4`, `hall-${shape}.jpg`, `doors-${shape}.jpg`]) {
        const p = resolve(DIR, `../mirror-palace/assets/hall/${f}`);
        expect(existsSync(p), f).toBe(true);
        expect(statSync(p).size, f).toBeLessThan(1600 * 1024);
      }
  });
});

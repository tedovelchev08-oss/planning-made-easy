import { existsSync, readFileSync, statSync } from "node:fs";
import { describe, expect, it } from "vitest";

const D = "public/designs/art-deco/";
const read = (p: string) => readFileSync(D + p, "utf8");
const kb = (p: string) => statSync(D + "assets/" + p).size / 1024;

describe("Art Deco's doors", () => {
  it("has a film for phones and for laptops, small enough to start on a phone", () => {
    for (const shape of ["tall", "wide"]) {
      expect(kb(`doors-${shape}.mp4`)).toBeLessThan(1800);
      for (const still of ["shut", "hall"]) expect(kb(`${still}-${shape}.webp`), still).toBeLessThan(260);
    }
  });

  it("asks only for pictures that exist", () => {
    const asked = [...(read("deco.css") + read("index.html")).matchAll(/assets\/([\w-]+\.\w+)/g)].map((m) => m[1]).filter((f) => f !== "CREDITS.txt");
    expect(asked.length).toBeGreaterThan(4);
    for (const f of asked) expect(existsSync(D + "assets/" + f), f).toBe(true);
  });

  it("goes straight in when the film can't play, and the editor's names stay plain", () => {
    const js = read("deco.js");
    expect(js).toContain("p.then(on, off)");
    expect(js).toContain("setTimeout(off, 2500)");
    expect(js).toContain("q.get('edit') === '1'");
  });
});

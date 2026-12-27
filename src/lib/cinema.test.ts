import { existsSync, readFileSync, statSync } from "node:fs";
import { describe, expect, it } from "vitest";

const D = "public/designs/cinema/";
const read = (p: string) => readFileSync(D + p, "utf8");
const kb = (p: string) => statSync(D + "assets/" + p).size / 1024;

describe("The Picture House", () => {
  it("has a curtain film for phones and for laptops, small enough to start on a phone", () => {
    for (const shape of ["tall", "wide"]) {
      expect(kb(`curtain-${shape}.mp4`)).toBeLessThan(1800);
      for (const still of ["shut", "screen", "house"]) expect(kb(`${still}-${shape}.webp`), still).toBeLessThan(260);
    }
  });

  it("asks only for pictures that exist", () => {
    const asked = [...(read("wedding-design.css") + read("index.html")).matchAll(/assets\/([\w-]+\.\w+)/g)].map((m) => m[1]);
    expect(asked.length).toBeGreaterThan(8);
    for (const f of asked) expect(existsSync(D + "assets/" + f), f).toBe(true);
  });

  it("goes straight to the screen when the film can't play", () => {
    const js = read("design.js");
    expect(js).toContain("p.then(on, off)");
    expect(js).toContain("later(3000, off)");
  });

  it("keeps the real fields under the tickets", () => {
    const html = read("index.html");
    for (const n of ['name="guest_names"', 'name="attending" value="yes"', 'name="attending" value="no"', 'name="guest_count"', 'name="plusone_name"', 'name="notes"']) expect(html).toContain(n);
  });
});

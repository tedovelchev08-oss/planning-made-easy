import { existsSync, readFileSync, statSync } from "node:fs";
import { describe, expect, it } from "vitest";

const D = "public/designs/";
const read = (p: string) => readFileSync(D + p, "utf8");

type Shape = { d: string; tone: string; run: number };
type Motif = { w: number; h: number; shapes: Shape[] };
const motifs = (() => {
  const w: { Motifs?: { get(n: string): Motif | undefined } } = {};
  new Function("window", read("_shared/motifs.js"))(w);
  return w.Motifs!;
})();

describe("the embroidered and carved pictures", () => {
  const used = [
    ...[...read("red-thread/index.html").matchAll(/data-sew="(\w+)"/g)].map((m) => m[1]),
    ...[...read("inscription/index.html").matchAll(/data-relief="(\w+)"/g)].map((m) => m[1]),
  ];

  it("every picture a page asks for exists", () => {
    expect(used.length).toBeGreaterThanOrEqual(9);
    for (const name of used) expect(motifs.get(name), name).toBeTruthy();
  });

  it("stays inside its frame, so no leaf is cut off", () => {
    for (const name of new Set(used)) {
      const m = motifs.get(name)!;
      for (const s of m.shapes) {
        expect(s.d).not.toMatch(/NaN|undefined/);
        const n = s.d.match(/-?\d+(\.\d+)?/g)!.map(Number);
        n.forEach((v, i) => {
          expect(v, `${name}: ${s.d}`).toBeGreaterThanOrEqual(-2);
          expect(v, `${name}: ${s.d}`).toBeLessThanOrEqual((i % 2 ? m.h : m.w) + 2);
        });
      }
    }
  });

  it("the Red Thread has a silk for every colour used", () => {
    const silk = read("red-thread/design.js").match(/var SILK = \{([^;]+)\};/)![1];
    for (const m of read("red-thread/index.html").matchAll(/data-sew="(\w+)"/g))
      for (const s of motifs.get(m[1])!.shapes) expect(silk).toContain(`${s.tone}:[`);
  });

  it("decoration is hidden from screen readers", () => {
    for (const [page, mark] of [["red-thread", "data-sew"], ["inscription", "data-relief"]])
      for (const tag of read(`${page}/index.html`).match(new RegExp(`<div[^>]*${mark}[^>]*>`, "g"))!) expect(tag).toContain('aria-hidden="true"');
  });
});

describe("the Red Thread's things", () => {
  it("are all there, and light enough for a phone", () => {
    const max: Record<string, number> = { "cord.webp": 60, "ring.webp": 40, "needle.webp": 20, "linen.webp": 200, "knot.webp": 300, "knot-tall.mp4": 1500, "knot-wide.mp4": 1500 };
    for (const [f, kb] of Object.entries(max)) {
      const p = `${D}red-thread/assets/${f}`;
      expect(existsSync(p), f).toBe(true);
      expect(statSync(p).size / 1024, f).toBeLessThan(kb);
    }
  });
});

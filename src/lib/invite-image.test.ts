// @vitest-environment node
import { describe, it, expect, vi, afterEach } from "vitest";
import { existsSync, readFileSync } from "node:fs";
import { deflateSync } from "node:zlib";
import { resolve } from "node:path";
import { seedTemplates } from "./data";
import { STUDIO_DESIGNS } from "../../api/_lib/studioDesigns";
import { CLASSIC, FACES, STUDIO_LOOKS, fontFiles, lookFor, nameSizes, previewTree, wordsFor } from "../../api/_lib/previewImage";
import { decodePng, pngToJpeg } from "../../api/_lib/pngToJpeg";
import handler from "../../api/invite-image";

/**
 * The picture a shared invitation link shows: the couple's names, day and
 * place, drawn in the look of their design (api/invite-image.ts).
 */
const PUBLIC = resolve(__dirname, "../../public");
const COUPLE = { partnerA: "Ana", partnerB: "Boris", date: "2027-06-12", venue: "Villa Lago", location: "Lake Como" };

describe("each design's look", () => {
  it("has one for every studio design, and its picture and fonts are in public/og", () => {
    for (const d of STUDIO_DESIGNS) {
      const look = STUDIO_LOOKS[d.id];
      expect(look, d.id).toBeDefined();
      if (look.image) expect(existsSync(`${PUBLIC}/og/bg/${look.image}.jpg`), look.image).toBe(true);
    }
    const looks = [...Object.values(STUDIO_LOOKS), ...Object.keys(CLASSIC).map((id) => lookFor(id, "luxe"))];
    for (const look of looks) {
      for (const f of fontFiles(look)) expect(existsSync(`${PUBLIC}/og/fonts/${f.file}.ttf`), f.file).toBe(true);
    }
  });

  it("keeps the built-in designs' colours in step with src/lib/data.ts", () => {
    expect(Object.keys(CLASSIC).sort()).toEqual(seedTemplates.map((t) => t.id).sort());
    for (const t of seedTemplates) expect(CLASSIC[t.id], t.id).toEqual([t.bg, t.ink, t.accent, t.serif, ...(t.luxe ? [true] : [])]);
  });

  it("draws what guests will see: a design the plan lacks shows as the free one", () => {
    const free = lookFor("tp13", "essential");
    expect(lookFor("studio:celestial", "luxe")).toBe(STUDIO_LOOKS.celestial);
    expect(lookFor("studio:celestial", "celebration")).toEqual(free);
    expect(lookFor("studio:tide", "celebration")).toBe(STUDIO_LOOKS.tide);
    expect(lookFor("tp12", "celebration")).toEqual(free); // a Luxe classic
    expect(lookFor("tp2", "essential")).toEqual(free);
    expect(lookFor("tp2", "celebration").ground).toBe("#FFFFFF");
    expect(lookFor("studio:nope", "luxe")).toEqual(free);
    expect(lookFor(null, null)).toEqual(free);
  });

  it("every font a look names has its faces listed", () => {
    for (const look of Object.values(STUDIO_LOOKS)) {
      expect(FACES[look.names.font], look.names.font).toBeDefined();
      expect(FACES[look.label.font], look.label.font).toBeDefined();
    }
  });
});

describe("what it says", () => {
  it("the couple, the day and the place, in the wedding's language", () => {
    expect(wordsFor(COUPLE)).toEqual({ eyebrow: "The wedding of", first: "Ana", second: "Boris", date: "Saturday 12 June 2027", place: "Villa Lago, Lake Como" });
    expect(wordsFor({ ...COUPLE, locale: "de-DE" })).toMatchObject({ eyebrow: "Die Hochzeit von", date: "Samstag, 12. Juni 2027" });
    expect(wordsFor({ names: "Ana et Boris", locale: "fr" })).toMatchObject({ first: "Ana", second: "Boris" });
    expect(wordsFor({ names: "  " })).toBeNull();
  });

  it("short names on one line, long ones over two", () => {
    expect(nameSizes({ first: "Ana", second: "Boris" }, 1000, false)).toEqual({ lines: 1, size: 104 });
    expect(nameSizes({ first: "Maximiliane-Charlotte", second: "Bartholomew" }, 1000, false).lines).toBe(2);
  });

  it("puts the names in the tree as text, never as markup", () => {
    const tree = JSON.stringify(previewTree(STUDIO_LOOKS.tide, wordsFor({ ...COUPLE, partnerA: "<b>Ana</b>" })!));
    expect(tree).toContain('"<b>Ana</b>"');
  });
});

describe("the JPEG", () => {
  function png(width: number, height: number, rows: number[][]) {
    const chunk = (name: string, body: Buffer) => {
      const len = Buffer.alloc(4); len.writeUInt32BE(body.length);
      return Buffer.concat([len, Buffer.from(name, "latin1"), body, Buffer.alloc(4)]);
    };
    const ihdr = Buffer.alloc(13);
    ihdr.writeUInt32BE(width, 0); ihdr.writeUInt32BE(height, 4); ihdr[8] = 8; ihdr[9] = 6;
    return Buffer.concat([Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]), chunk("IHDR", ihdr), chunk("IDAT", deflateSync(Buffer.from(rows.flat()))), chunk("IEND", Buffer.alloc(0))]);
  }

  it("reads every PNG row filter", () => {
    // 2x3 RGBA: row 0 unfiltered, row 1 "sub", row 2 "up"
    const out = decodePng(png(2, 3, [[0, 10, 20, 30, 255, 11, 21, 31, 255], [1, 5, 5, 5, 255, 1, 1, 1, 0], [2, 1, 1, 1, 0, 1, 1, 1, 0]]));
    expect([...out.data]).toEqual([10, 20, 30, 255, 11, 21, 31, 255, 5, 5, 5, 255, 6, 6, 6, 255, 6, 6, 6, 255, 7, 7, 7, 255]);
    expect(pngToJpeg(png(1, 1, [[0, 1, 2, 3, 255]])).subarray(0, 2)).toEqual(Buffer.from([0xff, 0xd8]));
  });
});

describe("the function", () => {
  afterEach(() => { vi.unstubAllEnvs(); vi.unstubAllGlobals(); });

  async function get(search: string, rpc: Record<string, unknown> = {}) {
    vi.stubEnv("SUPABASE_URL", "https://staging.example.supabase.co");
    vi.stubEnv("VITE_SUPABASE_ANON_KEY", "anon");
    vi.stubGlobal("fetch", vi.fn(async (url: string) => {
      if (url.includes("/rpc/")) return new Response(JSON.stringify(rpc[url.split("/rpc/")[1]] ?? null));
      const path = `${PUBLIC}${new URL(url).pathname}`;
      return existsSync(path) ? new Response(readFileSync(path)) : new Response("", { status: 404 });
    }));
    const out: { status?: number; body?: Buffer; location?: string; headers: Record<string, string> } = { headers: {} };
    const res = {
      setHeader(k: string, v: string) { out.headers[k.toLowerCase()] = v; },
      status(n: number) { out.status = n; return this; },
      send(b: Buffer) { out.body = b; return this; },
      redirect(n: number, to: string) { out.status = n; out.location = to; return this; },
    };
    await handler({ url: `/api/invite-image${search}`, query: Object.fromEntries(new URLSearchParams(search)), headers: { host: "x.app" } } as never, res as never);
    return out;
  }

  it("draws an open invitation as a JPEG", async () => {
    const r = await get("?slug=ana-boris", { get_public_wedding: { ...COUPLE, live: true, slug: "ana-boris", plan: "celebration", invitation: { template_id: "studio:tide" } } });
    expect(r.status).toBe(200);
    expect(r.headers["content-type"]).toBe("image/jpeg");
    expect(r.body!.subarray(0, 2)).toEqual(Buffer.from([0xff, 0xd8]));
    expect(r.body!.length).toBeLessThan(300_000);
  }, 30_000);

  it("a closed invitation gets the plain Twofold picture", async () => {
    const r = await get("?slug=ana-boris", { get_public_wedding: { slug: "ana-boris", live: false } });
    expect(r.status).toBe(302);
    expect(r.location).toBe("/brand/og-image.png");
  });

  it("draws a made-up couple for ?sample=, and nothing for a design that doesn't exist", async () => {
    expect((await get("?sample=celestial&lang=fr")).status).toBe(200);
    expect((await get("?sample=../../etc")).status).toBe(302);
  }, 30_000);
});

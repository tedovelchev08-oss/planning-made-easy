import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import indexHtml from "../../index.html?raw";
import vercelJson from "../../vercel.json?raw";
import handler, { escapeHtml, longDate, previewFor, withPreview } from "../../api/invite-page";

/**
 * A guest link pasted into a chat shows a preview read from the page's <head>
 * by a server that runs no JavaScript. /invite now carries the couple's names
 * there, but only for an invitation that is open to guests.
 */
const TOKEN = "3f2b9c1e-8a4d-4e6f-9b0a-1c2d3e4f5a6b";
const OPEN = { live: true, slug: "ana-boris", names: "Ana & Boris", partnerA: "Ana", partnerB: "Boris", date: "2027-06-12", venue: "Villa Lago", location: "Lake Como" };

describe("what the preview says", () => {
  it("names the couple, the day and the place", () => {
    expect(previewFor(OPEN)).toEqual({
      title: "Ana & Boris are getting married",
      description: "Saturday 12 June 2027 · Villa Lago, Lake Como. You're invited: open the invitation to reply.",
    });
  });

  it("keeps the wedding's own calendar day in every timezone", () => {
    expect(longDate("2027-06-12")).toBe("Saturday 12 June 2027");
    expect(longDate("2027-06-12T23:30:00Z")).toBe("Saturday 12 June 2027");
    expect(longDate("not a date")).toBeNull();
  });

  it("speaks the wedding's language", () => {
    expect(previewFor({ ...OPEN, locale: "fr-FR" })).toEqual({
      title: "Ana & Boris se marient",
      description: "samedi 12 juin 2027 · Villa Lago, Lake Como. Vous êtes parmi les invités : ouvrez l’invitation pour répondre.",
      lang: "fr",
    });
    expect(longDate("2027-06-12", "de")).toBe("Samstag, 12. Juni 2027");
    expect(longDate("2027-06-12", "es")).toBe("sábado 12 de junio de 2027");
    expect(previewFor({ ...OPEN, locale: "it-IT" })?.title).toBe("Ana & Boris si sposano");
    expect(previewFor({ ...OPEN, locale: "nl-NL" })?.title).toBe("Ana & Boris are getting married");
    expect(withPreview('<html lang="en"><title>x</title>', previewFor({ ...OPEN, locale: "es-ES" })!, "https://x.app")).toContain('<html lang="es"');
  });

  it("says less, not something wrong, when details are missing", () => {
    expect(previewFor({ names: "Ana & Boris" })?.description).toBe("You're invited: open the invitation to reply.");
    expect(previewFor({ names: "  " })).toBeNull();
  });
});

describe("writing it into the page", () => {
  it("replaces the title, description, og:title, og:description and og:url", () => {
    const out = withPreview(indexHtml, previewFor(OPEN)!, "https://x.app/invite?slug=ana-boris");
    expect(out).toContain("<title>Ana &amp; Boris are getting married</title>");
    expect(out).toContain('property="og:title" content="Ana &amp; Boris are getting married"');
    expect(out).toContain('property="og:url" content="https://x.app/invite?slug=ana-boris"');
    expect(out).toMatch(/name="description"\s+content="Saturday 12 June 2027/);
    expect(out).not.toContain("Two of you. One plan.</title>");
  });

  it("can't be used to inject markup: names are escaped", () => {
    const evil = previewFor({ partnerA: '"><script>alert(1)</script>', partnerB: "B" })!;
    const out = withPreview(indexHtml, evil, "https://x.app/invite");
    expect(out).not.toContain("<script>alert(1)");
    expect(escapeHtml(`<a href="x">'&`)).toBe("&lt;a href=&quot;x&quot;&gt;&#39;&amp;");
  });

  it("index.html still has every tag the function rewrites", () => {
    for (const tag of [/property="og:image"\s+content="/, /<title>/, /<meta\s+name="description"\s+content="/, /property="og:title"\s+content="/, /property="og:description"\s+content="/, /property="og:url"\s+content="/]) {
      expect(indexHtml).toMatch(tag);
    }
  });

  it("vercel.json sends /invite to the function, ahead of the app's catch-all", () => {
    const rewrites = (JSON.parse(vercelJson) as { rewrites: { source: string; destination: string }[] }).rewrites;
    expect(rewrites[0]).toEqual({ source: "/invite", destination: "/api/invite-page" });
  });
});

describe("the function", () => {
  let rpcAnswers: Record<string, unknown>;
  let indexOk: boolean;
  beforeEach(() => {
    vi.stubEnv("SUPABASE_URL", "https://staging.example.supabase.co");
    vi.stubEnv("VITE_SUPABASE_ANON_KEY", "anon");
    rpcAnswers = {};
    indexOk = true;
    vi.stubGlobal("fetch", vi.fn(async (url: string, init?: RequestInit) => {
      if (url.endsWith("/index.html")) return indexOk ? new Response(indexHtml) : new Response("", { status: 500 });
      const fn = url.split("/rpc/")[1];
      void init;
      return new Response(JSON.stringify(rpcAnswers[fn] ?? null), { status: 200 });
    }));
  });
  afterEach(() => { vi.unstubAllEnvs(); vi.unstubAllGlobals(); });

  async function get(search: string) {
    const out: { status?: number; body?: string; location?: string; headers: Record<string, string> } = { headers: {} };
    const res = {
      setHeader(k: string, v: string) { out.headers[k.toLowerCase()] = v; },
      status(n: number) { out.status = n; return this; },
      send(b: string) { out.body = b; return this; },
      redirect(n: number, to: string) { out.status = n; out.location = to; return this; },
    };
    const query = Object.fromEntries(new URLSearchParams(search));
    await handler({ url: `/invite${search}`, query, headers: { host: "x.app" } } as never, res as never);
    return out;
  }

  it("an open invitation by slug gets the couple's names", async () => {
    rpcAnswers.get_public_wedding = OPEN;
    const r = await get("?slug=ana-boris");
    expect(r.status).toBe(200);
    expect(r.body).toContain("<title>Ana &amp; Boris are getting married</title>");
    expect(r.headers["cache-control"]).toContain("s-maxage=60");
  });

  it("points the link's picture at the couple's own, by the wedding, never the guest", async () => {
    rpcAnswers.get_guest_by_token = { name: "Priya Shah", slug: "ana-boris" };
    rpcAnswers.get_public_wedding = { ...OPEN, invitation: { template_id: "studio:tide" } };
    const r = await get(`?token=${TOKEN}`);
    expect(r.body).toMatch(/property="og:image" content="https:\/\/x\.app\/api\/invite-image\?slug=ana-boris&amp;v=[0-9a-f]{10}"/);
    expect(r.body).not.toContain(`invite-image?token`);
    const before = /invite-image\?slug=ana-boris&amp;v=([0-9a-f]+)/.exec(r.body!)![1];
    rpcAnswers.get_public_wedding = { ...OPEN, invitation: { template_id: "studio:celestial" } };
    const after = /invite-image\?slug=ana-boris&amp;v=([0-9a-f]+)/.exec((await get(`?token=${TOKEN}`)).body!)![1];
    expect(after).not.toBe(before); // a new design, a new address, so chat apps fetch it again
  });

  it("a closed invitation keeps the plain Twofold picture", async () => {
    rpcAnswers.get_public_wedding = { slug: "ana-boris", live: false };
    expect((await get("?slug=ana-boris")).body).toContain('property="og:image" content="https://planning-made-easy.vercel.app/brand/og-image.png"');
  });

  it("a personal link gets the couple's names, never the guest's", async () => {
    rpcAnswers.get_guest_by_token = { name: "Priya Shah", slug: "ana-boris" };
    rpcAnswers.get_public_wedding = OPEN;
    const r = await get(`?token=${TOKEN}&src=whatsapp`);
    expect(r.body).toContain("Ana &amp; Boris are getting married");
    expect(r.body).not.toContain("Priya");
  });

  it("a closed invitation says nothing about the couple", async () => {
    rpcAnswers.get_public_wedding = { slug: "ana-boris", live: false };
    const r = await get("?slug=ana-boris");
    expect(r.status).toBe(200);
    expect(r.body).toContain("<title>Twofold — Two of you. One plan.</title>");
  });

  it("a malformed link gets the plain page and asks the database nothing", async () => {
    const r = await get("?slug=<script>");
    expect(r.body).toContain("<title>Twofold — Two of you. One plan.</title>");
    expect((fetch as unknown as ReturnType<typeof vi.fn>).mock.calls.some(([u]) => String(u).includes("/rpc/"))).toBe(false);
  });

  it("if the page itself can't be read, the guest still reaches the invitation", async () => {
    indexOk = false;
    const r = await get(`?token=${TOKEN}`);
    expect(r.status).toBe(307);
    expect(r.location).toBe(`/#/invite?token=${TOKEN}`);
  });
});

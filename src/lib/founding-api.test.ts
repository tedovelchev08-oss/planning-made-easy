import { describe, it, expect, vi, beforeEach } from "vitest";

/**
 * api/founding-list.ts: closed unless switched on; a visitor needs the tick
 * and Cloudflare's check before anything reaches the database; a signed-in
 * couple's address is always their account's, never one in the body.
 */
const rpc = vi.fn();
const getUser = vi.fn();
vi.mock("@supabase/supabase-js", () => ({ createClient: () => ({ rpc, auth: { getUser } }) }));

const { default: handler, parseJoin, PER_HOUR } = await import("../../api/founding-list");

function call(body: unknown, headers: Record<string, string> = { "x-forwarded-for": "203.0.113.7" }) {
  const res: { statusCode?: number; body?: unknown; setHeader: () => void; status: (n: number) => typeof res; json: (b: unknown) => typeof res } = {
    setHeader: () => {},
    status(n) { this.statusCode = n; return this; },
    json(b) { this.body = b; return this; },
  };
  return handler({ method: "POST", body, headers } as never, res as never).then(() => res);
}

const visitor = { email: "Ana@Example.com", locale: "fr-FR", weddingDate: "2027-06-12", consent: true, turnstile: "XXXX.DUMMY" };
let human = true;

beforeEach(() => {
  rpc.mockReset(); getUser.mockReset(); human = true;
  vi.stubEnv("VITE_FOUNDING_LIST", "1");
  vi.stubEnv("SUPABASE_URL", "https://staging.example.supabase.co");
  vi.stubEnv("SUPABASE_SERVICE_ROLE_KEY", "service-role-test");
  vi.stubEnv("TURNSTILE_SECRET_KEY", "1x0000000000000000000000000000000AA");
  vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ success: human }))));
  rpc.mockImplementation(async (fn: string) => (fn === "api_rate_hit" ? { data: 1, error: null } : { data: null, error: null }));
  vi.spyOn(console, "error").mockImplementation(() => {});
});

describe("parseJoin", () => {
  it("a visitor needs an address, the tick and the check", () => {
    expect(parseJoin({ ...visitor, consent: false }, false)).toMatch(/tick the box/);
    expect(parseJoin({ ...visitor, email: "not-an-address" }, false)).toMatch(/email address/);
    expect(parseJoin({ ...visitor, turnstile: "" }, false)).toMatch(/check/);
    expect(parseJoin({ ...visitor, weddingDate: "12 June" }, false)).toMatch(/wedding date/);
    expect(parseJoin(visitor, false)).toEqual({ email: "Ana@Example.com", locale: "fr-FR", weddingDate: "2027-06-12", plan: null, turnstile: "XXXX.DUMMY" });
  });

  it("a signed-in couple sends a plan, and any address in the body is ignored", () => {
    expect(parseJoin({ plan: "luxe", email: "someone-else@example.com" }, true)).toEqual({ email: null, locale: "en-US", weddingDate: null, plan: "luxe", turnstile: null });
    expect(parseJoin({}, true)).toBe("Which plan?");
  });
});

describe("POST /api/founding-list", () => {
  it("is closed unless the founding list is switched on", async () => {
    vi.stubEnv("VITE_FOUNDING_LIST", "");
    expect((await call(visitor)).statusCode).toBe(404);
    expect(rpc).not.toHaveBeenCalled();
  });

  it("a visitor joins: the check, then the hourly limit, then the list", async () => {
    const res = await call(visitor);
    expect(res.statusCode).toBe(200);
    expect(rpc.mock.calls.map(([fn]) => fn)).toEqual(["api_rate_hit", "join_founding_list"]);
    expect(rpc.mock.calls[1][1]).toMatchObject({ p_email: "Ana@Example.com", p_locale: "fr-FR", p_wedding_date: "2027-06-12", p_user: null, p_source: "page" });
  });

  it("failing the check never reaches the database", async () => {
    human = false;
    expect((await call(visitor)).statusCode).toBe(403);
    expect(rpc).not.toHaveBeenCalled();
  });

  it(`past ${PER_HOUR} tries an hour, nothing more is added`, async () => {
    rpc.mockImplementation(async () => ({ data: PER_HOUR + 1, error: null }));
    expect((await call(visitor)).statusCode).toBe(429);
    expect(rpc).toHaveBeenCalledTimes(1);
  });

  it("a signed-in couple joins with their account's address and the plan they wanted, no check needed", async () => {
    getUser.mockResolvedValue({ data: { user: { id: "u1", email: "couple@example.com" } }, error: null });
    const res = await call({ plan: "celebration", locale: "de-DE", email: "evil@example.com" }, { authorization: "Bearer jwt" });
    expect(res.statusCode).toBe(200);
    expect(res.body).toEqual({ ok: true, email: "couple@example.com" });
    expect(rpc.mock.calls[1][1]).toMatchObject({ p_email: "couple@example.com", p_plan: "celebration", p_user: "u1", p_source: "upgrade" });
    expect(fetch).not.toHaveBeenCalled();
  });

  it("a token that isn't valid is refused", async () => {
    getUser.mockResolvedValue({ data: { user: null }, error: { message: "bad" } });
    expect((await call({ plan: "luxe" }, { authorization: "Bearer junk" })).statusCode).toBe(401);
    expect(rpc).not.toHaveBeenCalled();
  });
});

import { describe, it, expect, vi, beforeEach } from "vitest";

/**
 * "Your partner is here": a private presence channel per wedding (0023).
 * The database decides who may join; this checks what the planner shares
 * and how it reads the others.
 */
type Handler = () => void;
let presenceHandler: Handler = () => {};
let subscribed: (status: string) => void = () => {};
let state: Record<string, { name?: string; page?: string }[]> = {};
const track = vi.fn(async () => "ok");
const removeChannel = vi.fn(async () => "ok");
const channelArgs: unknown[][] = [];

vi.mock("./supabase", () => ({
  requireSb: () => ({
    channel: (...args: unknown[]) => {
      channelArgs.push(args);
      const ch = {
        on: (_t: string, _f: unknown, h: Handler) => { presenceHandler = h; return ch; },
        subscribe: (cb: (s: string) => void) => { subscribed = cb; return ch; },
        presenceState: () => state,
        track,
      };
      return ch;
    },
    removeChannel,
  }),
}));

const { joinPresence } = await import("./api");
const { pageName } = await import("../components/dashboard/Shell");

beforeEach(() => {
  state = {};
  track.mockClear();
  removeChannel.mockClear();
  channelArgs.length = 0;
});

describe("joinPresence", () => {
  it("joins the wedding's private channel, keyed by the account", () => {
    joinPresence("w1", { id: "u1", name: "Ana", page: "/planner" }, () => {});
    expect(channelArgs[0]).toEqual(["presence:w1", { config: { private: true, presence: { key: "u1" } } }]);
  });

  it("shares a first name and the page, once the database lets it in", () => {
    joinPresence("w1", { id: "u1", name: "Ana", page: "/planner/seating" }, () => {});
    expect(track).not.toHaveBeenCalled();
    subscribed("SUBSCRIBED");
    expect(track).toHaveBeenCalledWith({ name: "Ana", page: "/planner/seating" });
  });

  it("refused (not a member): shares nothing", () => {
    joinPresence("w1", { id: "u1", name: "Ana", page: "/planner" }, () => {});
    subscribed("CHANNEL_ERROR");
    expect(track).not.toHaveBeenCalled();
  });

  it("lists everyone else, one entry per person however many tabs they have", () => {
    const seen = vi.fn();
    joinPresence("w1", { id: "u1", name: "Ana", page: "/planner" }, seen);
    state = { u1: [{ name: "Ana", page: "/planner" }], u2: [{ name: "Boris", page: "/planner/guests" }, { name: "Boris", page: "/planner/seating" }] };
    presenceHandler();
    expect(seen).toHaveBeenLastCalledWith([{ id: "u2", name: "Boris", page: "/planner/seating" }]);
  });

  it("tells the others when this tab moves to another page, and leaves cleanly", () => {
    const p = joinPresence("w1", { id: "u1", name: "Ana", page: "/planner" }, () => {});
    subscribed("SUBSCRIBED");
    p.setPage("/planner/budget");
    expect(track).toHaveBeenLastCalledWith({ name: "Ana", page: "/planner/budget" });
    p.setPage("/planner/budget");
    expect(track).toHaveBeenCalledTimes(2);
    p.leave();
    expect(removeChannel).toHaveBeenCalledTimes(1);
  });
});

describe("pageName", () => {
  it("names planner pages, and nothing else", () => {
    expect(pageName("/planner")).toBe("Overview");
    expect(pageName("/planner/seating")).toBe("Seating");
    expect(pageName("/planner/invitation?tab=replies")).toBe("Invitation");
    expect(pageName("/demo")).toBe("Overview");
    expect(pageName("/invite")).toBeNull();
  });
});

import { readFileSync } from "node:fs";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

/** K.film (public/designs/_shared/kit.js): an opening lasts as long as its film does, however slowly the film arrives */
type Kit = { film: (f: unknown, src: string, ms: number, started: () => void, done: (failed?: boolean) => void) => () => void; at: (f: unknown, ms: number, fn: () => void) => number };
const kit = () => (window as unknown as { Kit: Kit }).Kit;
const film = () => ({ src: "", currentTime: 0, ended: false, play: () => undefined });

beforeEach(() => { vi.useFakeTimers(); new Function(readFileSync("public/designs/_shared/kit.js", "utf8"))(); });
afterEach(() => { vi.useRealTimers(); });

describe("a filmed opening", () => {
  it("waits while the film waits for more of itself", () => {
    const f = film(), done = vi.fn(), named = vi.fn();
    kit().film(f, "a.mp4", 4000, () => { kit().at(f, 2000, named); }, done);
    f.currentTime = 1; vi.advanceTimersByTime(3500);
    expect(done).not.toHaveBeenCalled(); expect(named).not.toHaveBeenCalled();
    f.currentTime = 2.1; vi.advanceTimersByTime(1000);
    expect(named).toHaveBeenCalledTimes(1); expect(done).not.toHaveBeenCalled();
    f.currentTime = 4; vi.advanceTimersByTime(100);
    expect(done).toHaveBeenCalledTimes(1);
  });
  it("goes on without a film that never comes", () => {
    const done = vi.fn(); kit().film(film(), "a.mp4", 4000, () => {}, done);
    vi.advanceTimersByTime(4300); expect(done).toHaveBeenCalledWith(true);
  });
});

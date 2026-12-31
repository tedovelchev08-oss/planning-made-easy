import { afterEach, beforeEach, describe, it, expect, vi } from "vitest";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

/** Celestial's telescope: an opening in front of the design's own, which must never be in anyone's way (dome.js) */
const DOME = readFileSync(resolve(__dirname, "../../public/designs/celestial/dome.js"), "utf8");
const root = document.documentElement;
const dome = () => document.getElementById("dome");

function start(search = "", loading = true) {
  history.replaceState(null, "", "/" + search);
  document.body.innerHTML = '<div id="envelope-overlay"></div><div id="dome"><div id="domePlate"><img id="shutL"><img id="shutR"><img id="domeRoom"></div><button id="domeSkip">Skip</button></div>';
  root.className = loading ? "luma-loading" : "";
  new Function(DOME)();
}
const pictures = () => document.querySelectorAll("#dome img").forEach((i) => i.dispatchEvent(new Event("load")));
const shown = async () => { root.classList.remove("luma-loading"); await vi.advanceTimersByTimeAsync(0); };

beforeEach(() => { vi.useFakeTimers(); });
afterEach(() => { document.getElementById("domeSkip")?.click(); vi.useRealTimers(); root.className = ""; history.replaceState(null, "", "/"); });

describe("Celestial's telescope", () => {
  it("waits until guests can see the page, opens, and leaves", async () => {
    start(); pictures();
    await vi.advanceTimersByTimeAsync(9000);
    expect(root.classList.contains("dome-open")).toBe(false);
    await shown();
    await vi.advanceTimersByTimeAsync(600);
    expect(root.classList.contains("dome-open")).toBe(true);
    await vi.advanceTimersByTimeAsync(6000);
    expect(dome()).toBeNull();
    expect(root.className).toBe("");
  });

  it("can be skipped", async () => {
    start(); pictures(); await shown();
    document.getElementById("domeSkip")!.click();
    expect(dome()).toBeNull();
    expect(root.classList.contains("dome-on")).toBe(false);
  });

  it("isn't shown in the planner's preview", () => {
    start("?preview=1&quiet=1");
    expect(dome()).toBeNull();
  });

  it("never keeps a guest waiting for a picture that doesn't come", async () => {
    start(); await shown();
    await vi.advanceTimersByTimeAsync(5100);
    expect(dome()).toBeNull();
  });

  it("isn't left over the message on a closed page", async () => {
    start(); document.getElementById("envelope-overlay")!.remove(); await shown();
    expect(dome()).toBeNull();
  });
});

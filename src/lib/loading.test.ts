import { readFileSync } from "node:fs";
import { afterEach, beforeEach, expect, it, vi } from "vitest";

const html = readFileSync("index.html", "utf8");
const boot = () => document.getElementById("boot")!;
let L: typeof import("./loading");

beforeEach(async () => {
  vi.useFakeTimers();
  vi.resetModules();
  document.body.innerHTML = new DOMParser().parseFromString(html, "text/html").body.innerHTML;
  L = await import("./loading");
});
afterEach(() => { vi.useRealTimers(); document.body.innerHTML = ""; });

it("a quick page: the loading screen goes without ever having shown", () => {
  boot().style.opacity = "0";
  L.ready();
  vi.advanceTimersByTime(130);
  expect(boot().className).toBe("tfl");
});

it("a slow page: the diamond shines, then it goes", () => {
  boot().style.opacity = "1";
  L.ready();
  vi.advanceTimersByTime(130);
  expect(boot().className).toBe("tfl on end");
  vi.advanceTimersByTime(1000);
  expect(boot().className).toBe("tfl");
});

it("stays up while the app hands over to a page's own code", () => {
  L.busy();
  L.ready();
  vi.advanceTimersByTime(500);
  expect(boot().className).toBe("tfl on");
});

it("comes back for a slow page later on", () => {
  L.ready();
  vi.advanceTimersByTime(2000);
  L.busy();
  expect(boot().className).toBe("tfl on");
});

it("lets the shine finish when another wait begins during it, then shows again", () => {
  boot().style.opacity = "1";
  L.ready();
  vi.advanceTimersByTime(200);
  L.busy();
  expect(boot().className).toBe("tfl on end");
  vi.advanceTimersByTime(1000);
  expect(boot().className).toBe("tfl on");
  L.ready();
  vi.advanceTimersByTime(1200);
  expect(boot().className).toBe("tfl");
});

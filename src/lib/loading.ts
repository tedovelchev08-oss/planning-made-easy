/**
 * The loading screen: one element in index.html (#boot), there before any script.
 * `busy()` when something the whole screen waits for begins, `ready()` when it has come.
 * It stays invisible for half a second, so most pages never show it. When it did show,
 * the gold closes, the diamond shines and it fades over the page, which can already be used.
 */
let waiting = 1; // the app itself, still on its way when index.html drew the element
let timer: ReturnType<typeof setTimeout> | undefined;
const screen = () => document.getElementById("boot");

export function busy() {
  waiting++;
  // already up, it carries on; on its way out, the shine finishes first and then it looks again
  if (waiting === 1 && !screen()?.classList.contains("on")) begin();
}

function begin() {
  const el = screen();
  if (!el) return;
  clearTimeout(timer);
  document.documentElement.removeAttribute("data-night"); // that was for the first page only
  el.className = "tfl";
  void el.offsetWidth; // so its half second starts again
  el.className = "tfl on";
}

export function ready() {
  waiting = Math.max(0, waiting - 1);
  if (screen()?.classList.contains("end")) return;
  clearTimeout(timer);
  // one wait often hands over to the next: end only once nothing has followed
  timer = setTimeout(() => { if (!waiting) finish(); }, 120);
}

function finish() {
  const el = screen();
  if (!el || !el.classList.contains("on")) return;
  const rings = el.querySelector<HTMLElement>(".tfl-logo");
  if (!rings || !(Number(getComputedStyle(el).opacity) > 0.4)) { el.className = "tfl"; return; }
  // the gold goes on from where it is, instead of jumping
  const gold = getComputedStyle(rings).getPropertyValue("--gold");
  rings.style.animation = "none";
  rings.style.setProperty("--gold", gold);
  void rings.offsetWidth;
  el.className = "tfl on end";
  rings.removeAttribute("style");
  timer = setTimeout(() => { el.className = "tfl"; if (waiting) begin(); }, 950);
}

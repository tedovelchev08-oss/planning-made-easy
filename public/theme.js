/* Runs before the first paint, so a dark planner never flashes white. A file of its
   own because app pages allow no inline script. Same rule as src/lib/theme.ts. */
(function () {
  try {
    var p = location.pathname, want = localStorage.getItem("twofold.theme");
    // a guest's link belongs to the couple: no loading screen with our name on it
    if (/^\/invite(\/|$)/.test(p)) document.documentElement.setAttribute("data-guest", "");
    // the home page opens on black: so does the wait for it
    if (p === "/") document.documentElement.setAttribute("data-night", "");
    if (!/^\/(planner|demo)(\/|$)/.test(p)) return;
    if (want === "dark" || (want === "auto" && matchMedia("(prefers-color-scheme: dark)").matches))
      document.documentElement.setAttribute("data-theme", "dark");
  } catch { /* storage blocked: light */ }
})();

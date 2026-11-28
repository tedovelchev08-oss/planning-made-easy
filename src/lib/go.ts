/**
 * Goes to a page of the app from code that has no router at hand (the store,
 * menu actions). The router listens for popstate, so it follows along as if
 * a link had been clicked; nothing reloads.
 */
export function go(path: string, opts: { replace?: boolean } = {}) {
  if (opts.replace) window.history.replaceState(null, "", path);
  else window.history.pushState(null, "", path);
  window.dispatchEvent(new PopStateEvent("popstate"));
}

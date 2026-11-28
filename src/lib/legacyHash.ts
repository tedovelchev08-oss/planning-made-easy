/**
 * Addresses used to carry the page after a "#" (/#/invite?token=…), because
 * the app ran on a hash router. They are plain paths now (/invite?token=…),
 * which link previews and search engines can read.
 *
 * Links already sent to guests, saved in bookmarks and printed in old emails
 * still say /#/…, so before anything else reads the address, an old one is
 * rewritten in place to its plain form. Only "#/" is touched: the sign-in
 * links Supabase sends back end in "#access_token=…" and must reach it as is.
 *
 * Imported first in main.tsx, ahead of the Supabase client and the router.
 */
export function plainFromHash(hash: string): string | null {
  if (!hash.startsWith("#/")) return null;
  return hash.slice(1) || "/";
}

if (typeof window !== "undefined") {
  const plain = plainFromHash(window.location.hash);
  if (plain) window.history.replaceState(window.history.state, "", plain);
}

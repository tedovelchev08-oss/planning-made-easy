/**
 * Writes the page of the two emails Supabase sends (supabase/templates/*.html) from the same
 * letter as all the others (api/_lib/emails.ts). Their words stay in the files, above the page.
 *   node scripts/mail-templates.mjs          then paste the files into Supabase again (docs/GO-LIVE.md, step 2)
 */
import { readFileSync, writeFileSync } from "node:fs";
import { stripTypeScriptTypes } from "node:module";

// api/ is CommonJS to Node, so the file is read and loaded as the module it is
const code = stripTypeScriptTypes(readFileSync("api/_lib/emails.ts", "utf8"));
const { supabaseLetter } = await import(`data:text/javascript,${encodeURIComponent(code)}`);

for (const name of ["confirmation", "recovery"]) {
  const file = `supabase/templates/${name}.html`;
  const words = readFileSync(file, "utf8").split("<!doctype html>")[0];
  writeFileSync(file, words + supabaseLetter());
}

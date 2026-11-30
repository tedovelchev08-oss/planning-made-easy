// The first download: everything a visitor's browser fetches before the
// landing page can show (the entry script, the scripts it preloads, the
// stylesheets), gzipped as it travels. Fails the build when it grows past the
// budget, so a heavy import into the landing page can't slip in unnoticed.
//
// Raise BUDGET_KB on purpose, in the same PR as the reason, never to make a
// red build green. Run after `npm run build`.
import { readFileSync } from "node:fs";
import { gzipSync } from "node:zlib";
import process from "node:process";

export const BUDGET_KB = 230;

const dist = process.argv[2] ?? "dist";
const html = readFileSync(`${dist}/index.html`, "utf8");
const files = [
  ...html.matchAll(/<script[^>]+type="module"[^>]+src="([^"]+)"/g),
  ...html.matchAll(/<link[^>]+rel="modulepreload"[^>]+href="([^"]+)"/g),
  ...html.matchAll(/<link[^>]+rel="stylesheet"[^>]+href="([^"]+)"/g),
].map((m) => m[1]).filter((f) => f.startsWith("/assets/"));

if (files.length === 0) {
  console.error("::error::check-bundle found no scripts in dist/index.html: was the build run?");
  process.exit(1);
}

let total = 0;
for (const f of [...new Set(files)]) {
  const kb = gzipSync(readFileSync(`${dist}${f}`)).length / 1024;
  total += kb;
  console.log(`${kb.toFixed(1).padStart(7)} KB  ${f}`);
}
console.log(`${total.toFixed(1).padStart(7)} KB  first download, gzipped (budget ${BUDGET_KB} KB)`);

if (total > BUDGET_KB) {
  console.error(`::error::The first download is ${total.toFixed(1)} KB gzipped, over the ${BUDGET_KB} KB budget. Load the new code on demand (lazyPage), or raise BUDGET_KB in scripts/check-bundle.mjs with the reason.`);
  process.exit(1);
}

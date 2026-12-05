import { readFileSync } from "node:fs";
import { describe, it, expect } from "vitest";
import { LOCALES } from "./i18n";

/**
 * The emails Supabase sends (supabase/templates) are Go templates. This reads
 * just the parts they use; the end-to-end job sends them through a real one.
 */
const file = (name: string) => readFileSync(`supabase/templates/${name}`, "utf8");

function render(src: string, locale: string | undefined) {
  const vars: Record<string, string> = { $l: locale ?? "<nil>" };
  let out = "";
  let taken = true;  // are we in the branch that applies?
  let done = false;  // has a branch of this if already applied?
  for (const part of src.split(/(\{\{.*?\}\})/)) {
    const tag = part.match(/^\{\{\s*(.*?)\s*\}\}$/)?.[1];
    if (tag === undefined) { if (taken) out += part; continue; }
    const cond = tag.match(/^(else )?if eq \$l "(.+)"$/);
    const set = tag.match(/^(\$\w+) :?= "(.*)"$/);
    if (cond) { if (!cond[1]) done = false; taken = !done && vars.$l === cond[2]; done ||= taken; }
    else if (tag === "else") taken = !done;
    else if (tag === "end") taken = true;
    else if (tag === '$l := printf "%v" .Data.locale') continue;
    else if (set) { if (taken) vars[set[1]] = set[2]; }
    else if (tag === ".ConfirmationURL") { if (taken) out += "https://example.com/verify"; }
    else if (tag in vars) { if (taken) out += vars[tag]; }
    else throw new Error(`not understood: {{ ${tag} }}`);
  }
  return out.trim();
}

const codes = LOCALES.map((l) => l.id);

describe.each(["confirmation", "recovery"])("the %s email", (name) => {
  it("has its own words in every language the app speaks, and English without one", () => {
    const bodies = codes.map((c) => render(file(`${name}.html`), c));
    const subjects = codes.map((c) => render(file(`${name}.subject.txt`), c));
    expect(new Set(subjects).size).toBe(codes.length);
    codes.forEach((c, i) => expect(bodies[i]).toContain(`<html lang="${c.slice(0, 2)}">`));
    const headings = bodies.map((b) => b.match(/<h1[^>]*>(.+)<\/h1>/)![1]);
    expect(new Set(headings).size).toBe(codes.length);
    const english = codes.indexOf("en-US");
    expect(render(file(`${name}.html`), undefined)).toBe(bodies[english]);
    expect(render(file(`${name}.subject.txt`), undefined)).toBe(subjects[english]);
  });

  it("carries the link twice, loads nothing, and repeats nothing typed at sign-up", () => {
    const html = file(`${name}.html`);
    expect(html.match(/href="\{\{ \.ConfirmationURL \}\}"/g)).toHaveLength(2);
    expect(html).not.toMatch(/<img|<link|url\(|<script/);
    // names typed by a stranger would let them write to anyone, in our name
    expect((html + file(`${name}.subject.txt`)).match(/\.Data\.\w+/g)).toEqual([".Data.locale", ".Data.locale"]);
  });
});

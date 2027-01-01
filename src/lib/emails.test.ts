import { existsSync, readFileSync } from "node:fs";
import { describe, it, expect } from "vitest";
import { LOCALES } from "./i18n";
import { email, supabaseLetter, type EmailData } from "../../api/_lib/emails";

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
    else if (tag === ".SiteURL") { if (taken) out += "https://example.com"; }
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

  it("carries the link twice, loads only our own pictures and lettering, and repeats nothing typed at sign-up", () => {
    const html = file(`${name}.html`);
    expect(html.match(/href="\{\{ \.ConfirmationURL \}\}"/g)).toHaveLength(2);
    expect(html).not.toMatch(/<link|<script/);
    const loaded = [...html.matchAll(/(?:src="|url\(")([^"]+)"/g)].map((m) => m[1]);
    expect(loaded).toHaveLength(4);
    for (const from of loaded) for (const lang of ["en", "fr", "de", "es", "it"]) expect(existsSync(`public${from.replace("{{ .SiteURL }}", "").replace("{{ $lang }}", lang)}`)).toBe(true);
    // names typed by a stranger would let them write to anyone, in our name
    expect((html + file(`${name}.subject.txt`)).match(/\.Data\.\w+/g)).toEqual([".Data.locale", ".Data.locale"]);
  });

  it("is the same letter as all the others (node scripts/mail-templates.mjs writes it)", () => {
    const html = file(`${name}.html`).replace(/\r\n/g, "\n");
    expect(html.slice(html.indexOf("<!doctype html>"))).toBe(supabaseLetter());
  });
});

const SITE = "https://example.com";
const DATA: EmailData = {
  welcome: { you: "Ana", partner: "Boris" },
  partner: { from: "ana@example.com" },
  reply: { guest: "Elena & Marco", coming: true, people: 2, comingSoFar: 64, invited: 101, note: true },
  replyBy: { day: "2027-05-01", waiting: 23, answered: 78 },
  receipt: { plan: "Luxe", amount: 99, currency: "EUR", paid: "2027-01-12T10:00:00Z", order: "TF-10482" },
  deleted: { wedding: true, paid: true, support: "help@example.com" },
};
const kinds = Object.keys(DATA) as (keyof EmailData)[];
const write = (kind: keyof EmailData, locale?: string) => email(kind, locale, DATA[kind] as never, SITE);

describe.each(kinds)("our own %s email", (kind) => {
  it("has its own words in every language, and English in one we don't speak", () => {
    const mails = codes.map((c) => write(kind, c));
    expect(new Set(mails.map((m) => m.subject)).size).toBe(codes.length);
    expect(new Set(mails.map((m) => m.html.match(/<h1[^>]*>(.+)<\/h1>/)![1])).size).toBe(codes.length);
    mails.forEach((m, i) => {
      expect(m.html).toContain(`<html lang="${codes[i].slice(0, 2)}">`);
      expect(m.html + m.text + m.subject).not.toMatch(/undefined|NaN|\[object/);
    });
    expect(write(kind, "nl-NL").subject).toBe(write(kind, "en-GB").subject);
    expect(write(kind).subject).toBe(write(kind, "en-GB").subject);
  });
});

describe("what goes into an email", () => {
  it("no space in it is padding, which abv.bg's phone app takes away", () => {
    for (const html of [supabaseLetter(), ...kinds.map((k) => write(k).html)]) expect(html).not.toMatch(/padding(?!="0")/);
  });

  it("nobody can put their own page into one through a name", () => {
    const evil = '<a href="https://bad.example">x</a>"';
    const html = email("welcome", "en-GB", { you: evil, partner: evil }, SITE).html + email("reply", "en-GB", { ...DATA.reply, guest: evil }, SITE).html;
    expect(html).not.toContain("<a href=\"https://bad");
    expect(email("reply", "en-GB", { ...DATA.reply, guest: "A\r\nBcc: b@example.com" }, SITE).subject).not.toMatch(/[\r\n]/);
  });

  it("writes days and money the way the couple's country does, and a bare day stays that day", () => {
    expect(write("receipt", "fr-FR").text).toMatch(/99\s€/);
    expect(write("receipt", "en-GB").text).toContain("€99");
    expect(write("replyBy", "de-DE").text).toContain("1. Mai 2027");
    expect(write("replyBy", "fr-FR").text).toContain("1er mai 2027");
    expect(write("reply", "fr-FR").html).toContain("Marco&#160;: c’est oui.");
    expect(write("replyBy", "en-US").text).toContain("May 1, 2027");
    expect(email("receipt", "en-GB", { ...DATA.receipt, amount: 50.5 }, SITE).text).toContain("€50.50");
  });

  it("a no has no seats in it", () => {
    expect(email("reply", "en-GB", { ...DATA.reply, coming: false }, SITE).text).not.toContain("Seats");
  });

  it("a partner who leaves isn't told the wedding is gone", () => {
    expect(email("deleted", "en-GB", { ...DATA.deleted, wedding: false, paid: false }, SITE).text).toContain("It stays with your partner");
  });
});

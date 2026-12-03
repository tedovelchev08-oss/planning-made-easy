/** "and" in the languages Twofold speaks */
const AND: Record<string, string> = { en: "and", fr: "et", es: "y|e", de: "und", it: "e" };

/**
 * "Camille et Hugo" → ["Camille", "Hugo"]. An ampersand always splits; a word
 * only in the couple's own language, so "Ana E Costa" keeps her initial in English.
 */
export function splitNames(names: string, locale: string): [first: string, second: string] {
  const words = AND[locale.slice(0, 2).toLowerCase()] ?? AND.en;
  const at = names.includes("&") ? /\s*&\s*/ : new RegExp(`\\s+(?:${words}|and)\\s+`, "i");
  const [first = "", ...rest] = names.trim().split(at);
  return [first.trim(), (rest[0] ?? "").trim()];
}

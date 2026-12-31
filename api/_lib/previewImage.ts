/**
 * The picture a shared invitation link shows in WhatsApp, iMessage or an email:
 * 1200x630, the couple's names, the day and the place, in the look of the
 * design they chose (its own artwork, colours and lettering).
 *
 * Drawn by Satori (@vercel/og) from the element tree built here, so it can be
 * tested without drawing. Satori reads TTF, not woff2: the faces used here are
 * converted copies in public/og/fonts, the backgrounds 1200x630 crops of each
 * design's own artwork in public/og/bg. Both are fetched from the site itself.
 */
import { longDate, langOf } from "../invite-page";
import { planAllows, studioDesignOf } from "./studioDesigns";

type Face = { file: string; weight: 300 | 400 | 500; style: "normal" | "italic" };
/** font name -> its faces. Every face has a latin file and, where the design has one, a latin-ext file. */
export const FACES: Record<string, Face[]> = {
  "Cormorant Garamond": [{ file: "cormorant-garamond-300-normal", weight: 300, style: "normal" }, { file: "cormorant-garamond-400-italic", weight: 400, style: "italic" }],
  Jost: [{ file: "jost-400-normal", weight: 400, style: "normal" }],
  "Bodoni Moda": [{ file: "bodoni-moda-normal", weight: 500, style: "normal" }, { file: "bodoni-moda-italic", weight: 500, style: "italic" }],
  "DM Serif Display": [{ file: "dm-serif-display-400-normal", weight: 400, style: "normal" }],
  Marcellus: [{ file: "marcellus-400-normal", weight: 400, style: "normal" }],
  Karla: [{ file: "karla-500-normal", weight: 500, style: "normal" }],
  "EB Garamond": [{ file: "eb-garamond-400-italic", weight: 400, style: "italic" }, { file: "eb-garamond-400-normal", weight: 400, style: "normal" }],
  "Poiret One": [{ file: "poiret-one-400-normal", weight: 400, style: "normal" }],
  "Josefin Sans": [{ file: "josefin-sans-400-normal", weight: 400, style: "normal" }],
  Sora: [{ file: "sora-300-normal", weight: 300, style: "normal" }],
  Archivo: [{ file: "archivo-400-normal", weight: 400, style: "normal" }],
  Cinzel: [{ file: "cinzel-400-normal", weight: 400, style: "normal" }],
  "Libre Franklin": [{ file: "libre-franklin-400-normal", weight: 400, style: "normal" }],
  Manrope: [{ file: "manrope-400-normal", weight: 400, style: "normal" }],
  "Playfair Display": [{ file: "playfair-display-500-normal", weight: 500, style: "normal" }, { file: "playfair-display-400-italic", weight: 400, style: "italic" }],
  "Azeret Mono": [{ file: "azeret-mono-400-normal", weight: 400, style: "normal" }],
  Inter: [{ file: "inter-400-normal", weight: 400, style: "normal" }],
  "Pinyon Script": [{ file: "pinyon-script-400-normal", weight: 400, style: "normal" }],
  Fraunces: [{ file: "fraunces-300-italic", weight: 300, style: "italic" }],
  Prata: [{ file: "prata-400-normal", weight: 400, style: "normal" }],
  "Schibsted Grotesk": [{ file: "schibsted-grotesk-500-normal", weight: 500, style: "normal" }],
  Newsreader: [{ file: "newsreader-italic", weight: 300, style: "italic" }],
  Outfit: [{ file: "outfit-400-normal", weight: 400, style: "normal" }],
  Gloock: [{ file: "gloock-400-normal", weight: 400, style: "normal" }],
  "Albert Sans": [{ file: "albert-sans-500-normal", weight: 500, style: "normal" }],
  "Space Mono": [{ file: "space-mono-400-normal", weight: 400, style: "normal" }],
  "Work Sans": [{ file: "work-sans-500-normal", weight: 500, style: "normal" }],
  "Libre Caslon Text": [{ file: "libre-caslon-text-400-italic", weight: 400, style: "italic" }],
};
/** faces with no latin-ext file among the designs' fonts (Inter, always loaded, covers those letters) */
export const NO_EXT = new Set(["cormorant-garamond-300-normal", "cormorant-garamond-400-italic", "jost-400-normal", "pinyon-script-400-normal", "prata-400-normal"]);

interface Type { font: keyof typeof FACES; weight?: number; italic?: boolean; caps?: boolean; tracking?: number }
export interface Look {
  /** colour (or gradient) under everything */
  ground: string;
  /** /og/bg/<design>.jpg, drawn over the ground: a crop of the design's artwork, already darkened or washed so the words read */
  image?: string;
  /** a paper card the words sit on, over the picture (its shadow is baked into the crop: a blurred shadow is slow to paint) */
  card?: { paper: string; edge?: string };
  ink: string;
  accent: string;
  /** "The wedding of" in the ink, when the accent is too pale to read on the ground */
  quietEyebrow?: boolean;
  /** how far above the middle the words sit, for a picture whose calm part is its upper half */
  lift?: number;
  /** how wide the words may run, when the picture has something at its sides */
  room?: number;
  names: Type;
  label: Type;
}

const look = (l: Look) => l;
/** each studio design, from its own first screen */
export const STUDIO_LOOKS: Record<string, Look> = {
  celestial: look({ ground: "#0B1026", image: "celestial", ink: "#F3EAD3", accent: "#E8C87E", names: { font: "Cormorant Garamond", weight: 300 }, label: { font: "Jost", caps: true, tracking: 0.32 } }),
  "mirror-palace": look({ ground: "#0a0a0a", image: "mirror-palace", ink: "#f4f0e8", accent: "#d9c08a", names: { font: "Bodoni Moda", italic: true }, label: { font: "Inter", caps: true, tracking: 0.34 } }),
  "red-thread": look({ ground: "#f6efe1", image: "red-thread", ink: "#2f1219", accent: "#a8323a", names: { font: "Newsreader", italic: true, weight: 300 }, label: { font: "Outfit", caps: true, tracking: 0.3 } }),
  riviera: look({ ground: "#5b86a8", image: "riviera", lift: 84, ink: "#fff3da", accent: "#fcce5e", names: { font: "Gloock" }, label: { font: "Josefin Sans" } }),
  "all-in": look({ ground: "#0f3b2a", image: "all-in", ink: "#f3f0e8", accent: "#ecd391", names: { font: "DM Serif Display" }, label: { font: "Work Sans", caps: true, tracking: 0.3 } }),
  glasshouse: look({ ground: "linear-gradient(160deg, #f1f4ee 0%, #dfe8dc 100%)", ink: "#17251b", accent: "#2f5741", names: { font: "Sora", weight: 300 }, label: { font: "Archivo", caps: true, tracking: 0.3 } }),
  "liquid-gold": look({ ground: "#050403", image: "liquid-gold", ink: "#efe6d4", accent: "#d6b36a", names: { font: "Bodoni Moda" }, label: { font: "Manrope", caps: true, tracking: 0.34 } }),
  cinema: look({ ground: "#2a0d08", image: "cinema", ink: "#fff1d2", accent: "#ffd592", names: { font: "Bodoni Moda" }, label: { font: "Jost", caps: true, tracking: 0.2 } }),
  map: look({ ground: "#dcc296", image: "map", ink: "#2b190d", accent: "#8e1a1c", names: { font: "EB Garamond", italic: true }, label: { font: "EB Garamond", caps: true, tracking: 0.2 } }),
  inscription: look({ ground: "#ddded9", image: "inscription", ink: "#3d3831", accent: "#a3301f", names: { font: "Cinzel", caps: true, tracking: 0.08 }, label: { font: "Libre Franklin", caps: true, tracking: 0.3 } }),
  plaster: look({ ground: "#e9dccb", image: "plaster", card: { paper: "#f7efe2", edge: "#c9a9a0" }, ink: "#33202a", accent: "#8e4d3c", names: { font: "Prata" }, label: { font: "Schibsted Grotesk", caps: true, tracking: 0.26 } }),
  tide: look({ ground: "#8a5f49", image: "tide", lift: -110, ink: "#fff1e2", accent: "#ffd9b8", names: { font: "Cormorant Garamond", italic: true, weight: 400 }, label: { font: "Cormorant Garamond", italic: true, weight: 400 } }),
  starlight: look({ ground: "#0c1536", image: "starlight", lift: 146, ink: "#ffe3a6", accent: "#fff3d8", names: { font: "Cinzel", caps: true, tracking: 0.05 }, label: { font: "EB Garamond" } }),
  sunrise: look({ ground: "#b32a45", image: "sunrise", lift: 146, ink: "#fff7ea", accent: "#fff1dd", names: { font: "Playfair Display", italic: true, weight: 400 }, label: { font: "Jost" } }),
  paradise: look({ ground: "#8d4a9c", image: "paradise", lift: 146, ink: "#ffffff", accent: "#fff1ea", names: { font: "Pinyon Script" }, label: { font: "EB Garamond" } }),
  passage: look({ ground: "#6a4bb0", image: "passage", ink: "#ffffff", accent: "#fbefff", names: { font: "Fraunces", italic: true, weight: 300 }, label: { font: "Karla", weight: 500 } }),
  wildflower: look({ ground: "#1f6fd0", image: "wildflower", ink: "#ffffff", accent: "#fff3b0", names: { font: "Prata" }, label: { font: "Outfit" } }),
  rosewater: look({ ground: "#2a1466", image: "rosewater", lift: 90, ink: "#ffffff", accent: "#ffd9a6", names: { font: "Bodoni Moda", italic: true }, label: { font: "Jost" } }),
  aegean: look({ ground: "#0b5fc4", image: "aegean", lift: 90, ink: "#ffffff", accent: "#ffffff", names: { font: "Marcellus" }, label: { font: "Albert Sans" } }),
  jackpot: look({ ground: "#8e0a18", image: "jackpot", room: 860, ink: "#a80d1c", accent: "#a66a12", names: { font: "Gloock" }, label: { font: "Outfit" } }),
  undersea: look({ ground: "#1b7f92", image: "undersea", ink: "#fbffff", accent: "#e2fffb", names: { font: "Marcellus" }, label: { font: "Marcellus" } }),
  "shore-dinner": look({ ground: "#6b3f63", image: "shore-dinner", lift: 96, ink: "#fff4e4", accent: "#ffdba4", names: { font: "Libre Caslon Text", italic: true }, label: { font: "Karla", weight: 500 } }),
  amalfi: look({ ground: "#efe9dc", image: "amalfi", ink: "#143a78", accent: "#1f55a6", names: { font: "DM Serif Display" }, label: { font: "EB Garamond", italic: true } }),
  "art-deco": look({ ground: "#16120e", image: "art-deco", ink: "#f4efe4", accent: "#d4af5a", names: { font: "Poiret One", caps: true, tracking: 0.08 }, label: { font: "Josefin Sans", caps: true, tracking: 0.34 } }),
  "palm-springs": look({ ground: "#3a0f58", image: "palm-springs", ink: "#fff0f6", accent: "#ffc46a", names: { font: "Newsreader", italic: true, weight: 300 }, label: { font: "Jost", caps: true, tracking: 0.24 } }),
  "orange-grove": look({ ground: "#2a1a10", image: "orange-grove", ink: "#f1e2c4", accent: "#e3c787", names: { font: "EB Garamond", caps: true, tracking: 0.1 }, label: { font: "EB Garamond", caps: true, tracking: 0.3 } }),
  "in-bloom": look({ ground: "#dcbcb1", image: "in-bloom", card: { paper: "#f8f1de", edge: "#a8434f" }, ink: "#2a2321", accent: "#a8434f", names: { font: "Bodoni Moda", caps: true, tracking: 0.04 }, label: { font: "Bodoni Moda", caps: true, tracking: 0.24 } }),
  "palm-shadow": look({ ground: "#d9b083", image: "palm-shadow", ink: "#4a3322", accent: "#5f4630", names: { font: "Cormorant Garamond", italic: true }, label: { font: "Jost", caps: true, tracking: 0.24 } }),
};

/** the built-in designs' colours, as in src/lib/data.ts (a test keeps them in step): bg, ink, accent, serif, luxe */
export const CLASSIC: Record<string, [string, string, string, boolean, boolean?]> = {
  tp1: ["#FFF8F0", "#332B31", "#D4AF37", true], tp2: ["#FFFFFF", "#1E1A1D", "#EE8FA1", false], tp3: ["#FBF2E4", "#332B31", "#74996B", true],
  tp4: ["#EEE8F9", "#332B31", "#A78BD4", false, true], tp5: ["#E7F0E3", "#332B31", "#74996B", true], tp6: ["#FFF8F0", "#3E4A38", "#A8C5A0", true],
  tp7: ["#FFFFFF", "#332B31", "#A8C5A0", false], tp8: ["#EEE8F9", "#3E4A38", "#74996B", true, true], tp9: ["#FFE7EC", "#332B31", "#E98BA0", false],
  tp10: ["#FFFFFF", "#1E1A1D", "#D4AF37", false], tp11: ["#FFF8F0", "#332B31", "#A78BD4", false], tp12: ["#332B31", "#FFF8F0", "#FFB5C2", false, true],
  tp13: ["#FFE7EC", "#5C4F55", "#D4AF37", true], tp14: ["#EEE8F9", "#5C4F55", "#E98BA0", true], tp15: ["#FFF8F0", "#5C4F55", "#EE8FA1", true, true],
  tp16: ["#FFFFFF", "#5C4F55", "#FFB5C2", true], tp17: ["#FFFFFF", "#1E1A1D", "#1E1A1D", false], tp18: ["#FFF8F0", "#332B31", "#74996B", false],
  tp19: ["#FBF2E4", "#5C4F55", "#D4AF37", true], tp20: ["#FFFFFF", "#332B31", "#EE8FA1", false, true], tp21: ["#FFF8F0", "#332B31", "#D4AF37", true],
  tp22: ["#FFFFFF", "#332B31", "#D4AF37", true], tp23: ["#E7F0E3", "#332B31", "#D4AF37", true], tp24: ["#EEE8F9", "#332B31", "#D4AF37", true, true],
};
const FREE = "tp13";

function classicLook(id: string): Look {
  const [bg, ink, accent, serif] = CLASSIC[id] ?? CLASSIC[FREE];
  return {
    ground: bg,
    ink,
    accent,
    quietEyebrow: true,
    names: serif ? { font: "Cormorant Garamond", weight: 300 } : { font: "Jost", caps: true, tracking: 0.12 },
    label: { font: "Jost", caps: true, tracking: 0.3 },
  };
}

const RANK: Record<string, number> = { essential: 0, celebration: 1, luxe: 2 };

/**
 * The look guests will actually see: a design the plan doesn't include falls
 * back to the free one, as the guest page does (GuestInvite, api/invitation).
 */
export function lookFor(templateId: string | null | undefined, plan: string | null | undefined): Look {
  const rank = RANK[plan ?? "essential"] ?? 0;
  const id = templateId ?? FREE;
  const studio = studioDesignOf(id);
  if (id.startsWith("studio:")) return studio && STUDIO_LOOKS[studio.id] && planAllows(plan, studio) ? STUDIO_LOOKS[studio.id] : classicLook(FREE);
  const c = CLASSIC[id];
  if (!c) return classicLook(FREE);
  const onPlan = c[4] ? rank >= RANK.luxe : id === FREE || rank >= RANK.celebration;
  return classicLook(onPlan ? id : FREE);
}

const EYEBROW = { en: "The wedding of", fr: "Le mariage de", de: "Die Hochzeit von", es: "La boda de", it: "Il matrimonio di" } as const;

export interface Words { eyebrow: string; first: string; second: string; date: string | null; place: string }

/** what the picture says: the same facts as the link's title and description */
export function wordsFor(w: { names?: string | null; partnerA?: string | null; partnerB?: string | null; date?: string | null; venue?: string | null; location?: string | null; locale?: string | null }): Words | null {
  const lang = langOf(w.locale);
  let pair = [w.partnerA, w.partnerB].map((n) => (n ?? "").trim()).filter(Boolean);
  if (pair.length < 2) pair = (w.names ?? "").split(/\s+(?:&|and|et|und|y|e)\s+/i).map((s) => s.trim()).filter(Boolean);
  if (!pair.length) return null;
  return {
    eyebrow: EYEBROW[lang],
    first: pair[0].slice(0, 40),
    second: (pair[1] ?? "").slice(0, 40),
    date: w.date ? longDate(w.date, lang) : null,
    place: [w.venue, w.location].map((s) => (s ?? "").trim()).filter(Boolean).join(", ").slice(0, 90),
  };
}

type Node = { type: string; props: Record<string, unknown> & { style?: Record<string, unknown>; children?: unknown } };
/** an element; style entries left undefined are dropped (Satori reads every key it is given) */
const el = (type: string, style: Record<string, unknown>, children?: unknown, extra: Record<string, unknown> = {}): Node => ({
  type,
  props: { style: Object.fromEntries(Object.entries(style).filter(([, v]) => v !== undefined)), ...(children === undefined ? {} : { children }), ...extra },
});

const typeStyle = (t: Type) => ({
  fontFamily: t.font,
  fontWeight: t.weight ?? (FACES[t.font].find((f) => (f.style === "italic") === !!t.italic)?.weight ?? 400),
  fontStyle: t.italic ? "italic" : "normal",
  ...(t.caps ? { textTransform: "uppercase" } : {}),
  ...(t.tracking ? { letterSpacing: `${t.tracking}em` } : {}),
});

/** names that fit the space: one line when short, otherwise "A" over "& B" */
export function nameSizes(words: Pick<Words, "first" | "second">, width: number, caps: boolean) {
  const per = caps ? 0.68 : 0.5; // average letter width, in em
  const one = words.second ? `${words.first} & ${words.second}` : words.first;
  const oneSize = Math.min(104, width / (one.length * per));
  if (!words.second || oneSize >= 66) return { lines: 1 as const, size: Math.round(oneSize) };
  const longest = Math.max(words.first.length, words.second.length + 2);
  return { lines: 2 as const, size: Math.round(Math.min(92, width / (longest * per))) };
}

/** the element tree Satori draws (positioned layers paint over the rest, as in a browser: the words are positioned too); `image` is the background as a data: address, when the design has one */
export function previewTree(lk: Look, words: Words, image?: string): Node {
  const width = lk.card ? 720 : (lk.room ?? 1000);
  const sizes = nameSizes(words, width, !!lk.names.caps);
  const names = typeStyle(lk.names);
  const label = typeStyle(lk.label);
  const amp = el("span", { color: lk.accent, fontFamily: lk.names.font, fontStyle: "italic", padding: "0 0.18em" }, "&");
  const nameLines =
    sizes.lines === 1
      ? [el("div", { display: "flex", alignItems: "baseline" }, words.second ? [words.first, amp, words.second] : [words.first])]
      : [el("div", { display: "flex" }, words.first), el("div", { display: "flex", alignItems: "baseline" }, [amp, words.second])];

  const content = el(
    "div",
    { display: "flex", flexDirection: "column", alignItems: "center", textAlign: "center", color: lk.ink, position: "relative", marginTop: lk.lift ? -2 * lk.lift : undefined },
    [
      el("div", { display: "flex", ...label, fontSize: 24, color: lk.quietEyebrow ? lk.ink : lk.accent, opacity: lk.quietEyebrow ? 0.72 : 1, marginBottom: 22 }, words.eyebrow),
      el("div", { display: "flex", flexDirection: "column", alignItems: "center", ...names, fontSize: sizes.size, lineHeight: 1.04 }, nameLines),
      el("div", { display: "flex", width: 72, height: 2, background: lk.accent, margin: "30px 0 24px" }),
      ...(words.date ? [el("div", { display: "flex", ...label, fontSize: 30, color: lk.ink }, words.date)] : []),
      ...(words.place ? [el("div", { display: "flex", ...label, fontSize: 23, color: lk.ink, opacity: 0.8, marginTop: 14, maxWidth: width, justifyContent: "center" }, words.place)] : []),
    ],
  );

  const layers: Node[] = [];
  if (image) layers.push(el("img", { position: "absolute", left: 0, top: 0, width: 1200, height: 630, objectFit: "cover" }, undefined, { src: image, width: 1200, height: 630 }));
  layers.push(
    lk.card
      ? el(
          "div",
          {
            display: "flex", alignItems: "center", justifyContent: "center", width: 820, height: 500, background: lk.card.paper, position: "relative",
            border: lk.card.edge ? `2px solid ${lk.card.edge}` : undefined,
          },
          [el("div", { display: "flex", alignItems: "center", justifyContent: "center", width: 788, height: 468, border: lk.card.edge ? `1px solid ${lk.card.edge}` : undefined }, [content])],
        )
      : content,
  );

  const ground = lk.ground.startsWith("#") ? { backgroundColor: lk.ground } : { backgroundImage: lk.ground };
  return el("div", { display: "flex", alignItems: "center", justifyContent: "center", width: 1200, height: 630, position: "relative", ...ground }, layers);
}

/** the font files a look needs, plus Inter for letters a face doesn't have */
export function fontFiles(lk: Look): { name: string; file: string; weight: number; style: "normal" | "italic" }[] {
  const out: { name: string; file: string; weight: number; style: "normal" | "italic" }[] = [];
  const add = (name: string, f: Face) => {
    if (out.some((o) => o.file === f.file)) return;
    out.push({ name, file: f.file, weight: f.weight, style: f.style });
    if (!NO_EXT.has(f.file)) out.push({ name, file: `${f.file}-ext`, weight: f.weight, style: f.style });
  };
  for (const t of [lk.names, lk.label]) {
    for (const f of FACES[t.font]) add(t.font, f);
  }
  for (const f of FACES.Inter) add("Inter", f);
  return out;
}

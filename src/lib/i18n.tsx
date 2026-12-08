import React, { createContext, useContext, useEffect, useMemo, useState } from "react";
import englishText from "./text/en";

/* ------------------------------------------------------------------ */
/* i18n — strings live in dictionaries, not inlined in JSX.            */
/*                                                                     */
/* The active locale follows the wedding record (see configureFormat). */
/* A dictionary maps message keys → per-locale strings with {tokens}.  */
/* Components read via useT(); unknown keys fall back to en-US, then   */
/* to the key itself, so a missing translation never renders blank.    */
/* ------------------------------------------------------------------ */

export type Locale = "en-US" | "fr-FR" | "es-ES" | "de-DE" | "it-IT";

export const LOCALES: { id: Locale; label: string; currency: string }[] = [
  { id: "en-US", label: "English (US)", currency: "USD" },
  { id: "fr-FR", label: "Français", currency: "EUR" },
  { id: "es-ES", label: "Español", currency: "EUR" },
  { id: "de-DE", label: "Deutsch", currency: "EUR" },
  { id: "it-IT", label: "Italiano", currency: "EUR" },
];

type Dict = Record<string, string>;

const en: Dict = {
  "nav.dashboard": "Dashboard",
  "nav.guests": "Guest List",
  "nav.budget": "Budget",
  "nav.timeline": "Timeline",
  "nav.vendors": "Vendors",
  "nav.seating": "Seating",
  "nav.registry": "Registry",
  "nav.page": "Invitation",
  "greeting.morning": "Good morning",
  "greeting.afternoon": "Good afternoon",
  "greeting.evening": "Good evening",
  "onboard.title": "Let's set the date.",
  "onboard.subtitle": "Three fields. The rest of the plan grows around them.",
  "onboard.names": "Your two names",
  "onboard.date": "Wedding date",
  "onboard.venue": "Venue or city",
  "onboard.locale": "Language & region",
  "onboard.currency": "Currency",
  "onboard.submit": "Create our plan",
  "onboard.welcome": "Welcome to Twofold",
  "onboard.essential": "You'll start on Engaged, free — upgrade any time with one payment, no subscription.",
};

const fr: Dict = {
  "nav.dashboard": "Aperçu",
  "nav.guests": "Invités",
  "nav.budget": "Budget",
  "nav.timeline": "Calendrier",
  "nav.vendors": "Prestataires",
  "nav.seating": "Plan de table",
  "nav.registry": "Liste de mariage",
  "nav.page": "Invitation",
  "greeting.morning": "Bonjour",
  "greeting.afternoon": "Bon après-midi",
  "greeting.evening": "Bonsoir",
  "onboard.title": "Fixons la date.",
  "onboard.subtitle": "Trois champs. Le reste du plan grandit autour.",
  "onboard.names": "Vos deux prénoms",
  "onboard.date": "Date du mariage",
  "onboard.venue": "Lieu ou ville",
  "onboard.locale": "Langue & région",
  "onboard.currency": "Devise",
  "onboard.submit": "Créer notre plan",
  "onboard.welcome": "Bienvenue sur Twofold",
  "onboard.essential": "Vous commencez avec Engaged, gratuit — évoluez quand vous voulez, en un seul paiement, sans abonnement.",
};

const es: Dict = {
  "nav.dashboard": "Resumen",
  "nav.guests": "Invitados",
  "nav.budget": "Presupuesto",
  "nav.timeline": "Calendario",
  "nav.vendors": "Proveedores",
  "nav.seating": "Mesas",
  "nav.registry": "Lista de bodas",
  "nav.page": "Invitación",
  "greeting.morning": "Buenos días",
  "greeting.afternoon": "Buenas tardes",
  "greeting.evening": "Buenas noches",
  "onboard.title": "Fijemos la fecha.",
  "onboard.subtitle": "Tres campos. El resto del plan crece alrededor.",
  "onboard.names": "Vuestros dos nombres",
  "onboard.date": "Fecha de la boda",
  "onboard.venue": "Lugar o ciudad",
  "onboard.locale": "Idioma y región",
  "onboard.currency": "Moneda",
  "onboard.submit": "Crear nuestro plan",
  "onboard.welcome": "Bienvenidos a Twofold",
  "onboard.essential": "Empezáis con Engaged, gratis — mejorad cuando queráis con un solo pago, sin suscripción.",
};

const de: Dict = {
  "nav.dashboard": "Übersicht",
  "nav.guests": "Gästeliste",
  "nav.budget": "Budget",
  "nav.timeline": "Zeitplan",
  "nav.vendors": "Dienstleister",
  "nav.seating": "Sitzplan",
  "nav.registry": "Wunschliste",
  "nav.page": "Einladung",
  "greeting.morning": "Guten Morgen",
  "greeting.afternoon": "Guten Tag",
  "greeting.evening": "Guten Abend",
  "onboard.title": "Legen wir das Datum fest.",
  "onboard.subtitle": "Drei Felder. Der Rest des Plans wächst darum.",
  "onboard.names": "Ihre beiden Namen",
  "onboard.date": "Hochzeitsdatum",
  "onboard.venue": "Location oder Stadt",
  "onboard.locale": "Sprache & Region",
  "onboard.currency": "Währung",
  "onboard.submit": "Unseren Plan erstellen",
  "onboard.welcome": "Willkommen bei Twofold",
  "onboard.essential": "Sie starten mit Engaged, kostenlos. Ein Upgrade geht jederzeit, mit einer einzigen Zahlung, ohne Abo.",
};

const it: Dict = {
  "nav.dashboard": "Panoramica",
  "nav.guests": "Invitati",
  "nav.budget": "Budget",
  "nav.timeline": "Calendario",
  "nav.vendors": "Fornitori",
  "nav.seating": "Pianta dei tavoli",
  "nav.registry": "Lista nozze",
  "nav.page": "Invito",
  "greeting.morning": "Buongiorno",
  "greeting.afternoon": "Buon pomeriggio",
  "greeting.evening": "Buonasera",
  "onboard.title": "Fissiamo la data.",
  "onboard.subtitle": "Tre campi. Il resto del piano cresce intorno.",
  "onboard.names": "I vostri due nomi",
  "onboard.date": "Data del matrimonio",
  "onboard.venue": "Location o città",
  "onboard.locale": "Lingua e regione",
  "onboard.currency": "Valuta",
  "onboard.submit": "Crea il nostro piano",
  "onboard.welcome": "Benvenuti su Twofold",
  "onboard.essential": "Iniziate con Engaged, gratis — aggiornate quando volete con un unico pagamento, senza abbonamento.",
};

/*
 * English is built in: it is every other language's fallback. The rest of
 * each language (the guest page and the planner, src/lib/text/<lang>.ts)
 * arrives only when a wedding speaks it, so a visitor reading English never
 * downloads French, Spanish, German and Italian. Until it has arrived, a line
 * shows in English for a moment; useLocale() redraws when it lands.
 */
const dictionaries: Record<Locale, Dict> = {
  "en-US": { ...en, ...englishText },
  "fr-FR": fr,
  "es-ES": es,
  "de-DE": de,
  "it-IT": it,
};

const LOADERS: Record<string, () => Promise<{ default: Dict }>> = {
  fr: () => import("./text/fr"),
  es: () => import("./text/es"),
  de: () => import("./text/de"),
  it: () => import("./text/it"),
};
const loaded = new Map<string, Promise<void>>();
const arrived = new Set<string>();
const languageOf = (locale: string | null | undefined): string => (locale ?? "").slice(0, 2).toLowerCase();

/*
 * English for the pages translated after the first download filled up
 * (Seating, the Invitation page) comes in its own file, with the planner.
 * Every language loads it too: it is their fallback while their own lines travel.
 */
let englishMore: Promise<void> | null = null;
let englishMoreHere = false;
function loadEnglishMore(): Promise<void> {
  englishMore ??= import("./text/en-planner")
    .then((m) => { dictionaries["en-US"] = { ...dictionaries["en-US"], ...m.default }; englishMoreHere = true; })
    .catch(() => { englishMore = null; });
  return englishMore;
}

/** Fetches a language's lines once; resolves at once for a language already here. */
export function loadLocale(locale: string | null | undefined): Promise<void> {
  const english = loadEnglishMore();
  const lang = languageOf(locale);
  const load = LOADERS[lang];
  if (!load) return english;
  let p = loaded.get(lang);
  if (!p) {
    const target = (Object.keys(dictionaries) as Locale[]).find((l) => l.startsWith(`${lang}-`))!;
    p = load()
      .then((m) => { dictionaries[target] = { ...dictionaries[target], ...m.default }; arrived.add(lang); })
      .catch(() => { loaded.delete(lang); }); // offline: English for now, try again next time
    loaded.set(lang, p);
  }
  return Promise.all([english, p]).then(() => undefined);
}

/** True once a language's lines are here, with the rest of English. */
const isLoaded = (locale: string | null | undefined) => {
  const lang = languageOf(locale);
  return englishMoreHere && (!LOADERS[lang] || arrived.has(lang));
};

/** Loads the locale's lines and redraws the caller when they arrive. */
export function useLocale(locale: string | null | undefined): void {
  const [, bump] = useState(0);
  useEffect(() => {
    if (isLoaded(locale)) return;
    let alive = true;
    void loadLocale(locale).then(() => { if (alive) bump((n) => n + 1); });
    return () => { alive = false; };
  }, [locale]);
}

/** The language we answer a locale in: "fr-CA" or "fr" reads French, one we don't speak reads English. */
export const spoken = (locale: string | null | undefined): Locale =>
  LOCALES.find((l) => l.id === locale)?.id ?? LOCALES.find((l) => l.id.startsWith(`${languageOf(locale)}-`))?.id ?? "en-US";

export const dictionaryFor = (locale: string | null | undefined): Dict => dictionaries[spoken(locale)];

/** The language this browser asks for. */
export const browserLocale = (): string => (typeof navigator !== "undefined" && navigator.language) || "en-US";

/** Interpolate {tokens} into a message. */
const fill = (msg: string, vars?: Record<string, string | number>) =>
  vars ? msg.replace(/\{(\w+)\}/g, (_, k) => String(vars[k] ?? `{${k}}`)) : msg;

/** Translate a key for a locale, falling back to the same language, then English, then the key. */
export const translate = (locale: string, key: string, vars?: Record<string, string | number>): string =>
  fill(dictionaryFor(locale)[key] ?? dictionaries["en-US"][key] ?? key, vars);

/**
 * What went wrong, in the reader's language: a refusal from our functions
 * carries a `code` ("srv.<code>"); anything else keeps its own message.
 */
export const errorText = (err: unknown, t: (key: string) => string, fallback: string): string => {
  const code = (err as { code?: unknown } | null)?.code;
  if (typeof code === "string") {
    const said = t(`srv.${code}`);
    if (said !== `srv.${code}`) return said;
  }
  return err instanceof Error && err.message ? err.message : fallback;
};

/** A translated line with elements in place of its {tokens}. */
export const withParts = (line: string, parts: Record<string, React.ReactNode>) =>
  line.split(/\{(\w+)\}/).map((s, i) => <React.Fragment key={i}>{i % 2 ? parts[s] : s}</React.Fragment>);

interface I18nCtx {
  locale: string;
  t: (key: string, vars?: Record<string, string | number>) => string;
}

const Ctx = createContext<I18nCtx>({ locale: "en-US", t: (k, v) => translate("en-US", k, v) });

/** Provides t() bound to the wedding's locale. */
export function I18nProvider({ locale, children }: { locale: string; children: React.ReactNode }) {
  useLocale(locale);
  const ready = isLoaded(locale);
  const value = useMemo<I18nCtx>(
    () => ({ locale, t: (key, vars) => translate(locale, key, vars) }),
    // a new t once the language's lines arrive, so everything reading it redraws
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [locale, ready],
  );
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export const useT = () => useContext(Ctx);

/** Time-of-day greeting key for the dashboard. */
export const greetingKey = (): string => {
  const h = new Date().getHours();
  if (h < 12) return "greeting.morning";
  if (h < 18) return "greeting.afternoon";
  return "greeting.evening";
};

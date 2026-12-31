import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import type { StudioDesign } from "../../../api/_lib/studioDesigns";
import { GALLERY, OPENS_ON_TAP, SAMPLE_NAMES, prepareSample } from "../../lib/sampleInvitation";
import { useMediaQuery } from "../../lib/hooks";
import { spoken, useT } from "../../lib/i18n";
import "./landing.css";

/* =====================================================================
   The landing page. The words on the silk and the rings, then the
   invitations one world at a time (live, with your names), then the plan on
   both your screens, then the price.
   ===================================================================== */

const reduceMotion = () =>
  typeof window !== "undefined" && window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;

/* ------------------------------ the opening ------------------------------ */

/**
 * The opening (4C, owner's choice): no card, the words straight on the silk
 * and the rings. On a phone the rings come first, the words under them.
 */
export function Hero() {
  const { t } = useT();
  const stage = useRef<HTMLElement>(null);
  useEffect(() => {
    // a slow drift of the silk as the page scrolls, on a wide screen only
    if (reduceMotion() || !window.matchMedia?.("(min-width: 900px)").matches) return;
    let raf = 0;
    const on = () => {
      if (raf) return;
      raf = requestAnimationFrame(() => { raf = 0; stage.current?.style.setProperty("--y", `${Math.min(window.scrollY, 1200) * 0.25}px`); });
    };
    window.addEventListener("scroll", on, { passive: true });
    return () => { window.removeEventListener("scroll", on); cancelAnimationFrame(raf); };
  }, []);
  const toInvitations = () => document.getElementById("invitations")?.scrollIntoView({ behavior: reduceMotion() ? "auto" : "smooth" });

  return (
    <section ref={stage} className="tf-hero" aria-label="Twofold">
      <div className="tf-silk" aria-hidden="true" />
      <div className="tf-hero-copy">
        <p className="tf-kicker">{t("ld.hero.kicker")}</p>
        <h1>{t("ld.hero.a")} <em className="tf-foil">{t("ld.hero.b")}</em></h1>
        <div className="tf-rule" aria-hidden="true"><i /></div>
        <p className="tf-lead">{t("ld.hero.lead")}</p>
        <div className="tf-ctas">
          <Link to="/planner" className="tf-btn gold">{t("ld.hero.start")}</Link>
          <button type="button" onClick={toInvitations} className="tf-btn line">{t("ld.hero.see")}</button>
        </div>
        <div className="tf-proof">
          <div><b>{GALLERY.length}</b>{t("ld.hero.designs")}</div>
          <div><b>5</b>{t("ld.hero.languages")}</div>
          <div><b>2</b>{t("ld.hero.phones")}</div>
        </div>
      </div>
    </section>
  );
}

/* ------------------------------ the worlds ------------------------------ */

/** calls back once a design's page has its details in and has painted (it hides itself while loading) */
function whenDrawn(frame: HTMLIFrameElement, done: () => void) {
  const start = Date.now();
  const look = () => {
    let busy = false;
    try { busy = !!frame.contentDocument?.documentElement.classList.contains("luma-loading"); } catch { /* not ours: show it */ }
    if (busy && Date.now() - start < 6000) { window.setTimeout(look, 80); return; }
    window.setTimeout(done, 120);
  };
  look();
}

/** the order they are shown in: the big, colourful ones first; the rest follow */
const FIRST = ["aegean", "wildflower", "paradise", "passage", "palm-springs", "rosewater", "amalfi", "starlight", "jackpot", "tide", "celestial", "riviera"];
const place = (d: StudioDesign) => { const i = FIRST.indexOf(d.id); return i < 0 ? FIRST.length : i; };
const WORLDS = [...GALLERY].sort((a, b) => place(a) - place(b));
const shortName = (name: string) => name.replace(/^The /, "");

/**
 * The invitations, one at a time over the whole screen (owner's choice): the
 * arrows, a swipe or the little pictures change the world, never the scroll.
 * Its picture shows at once; the live page, with the visitor's names, fades in
 * over it. Nothing loads until the section is near the screen.
 */
export function DesignGallery() {
  const { t, locale } = useT();
  const box = useRef<HTMLElement>(null);
  const strip = useRef<HTMLDivElement>(null);
  const [near, setNear] = useState(false);
  const [cur, setCur] = useState(WORLDS[0].id);
  const [names, setNames] = useState({ a: "", b: "" });
  // up to two live pages: the one on show stays until the next has drawn itself
  const [frames, setFrames] = useState<{ id: string; src: string }[]>([]);
  const [shown, setShown] = useState<{ id: string; src: string } | null>(null);
  const typed = useRef(false);
  const shownSrc = useRef<string | null>(null);
  shownSrc.current = shown?.src ?? null;
  const touch = useRef<{ x: number; y: number } | null>(null);

  const at = WORLDS.findIndex((d) => d.id === cur);
  const design = WORLDS[at];
  const next = WORLDS[(at + 1) % WORLDS.length], before = WORLDS[(at + WORLDS.length - 1) % WORLDS.length];

  useEffect(() => {
    const el = box.current;
    if (!el || typeof IntersectionObserver === "undefined") { setNear(true); return; }
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { setNear(true); io.disconnect(); } }, { rootMargin: "600px 0px" });
    io.observe(el);
    return () => io.disconnect();
  }, []);

  // the design's page reads the sample from this device; it waits until a visitor
  // has stopped flicking past, or stopped typing, before it is fetched
  useEffect(() => {
    if (!near) return;
    const w = window.setTimeout(() => {
      const f = { id: design.id, src: `${prepareSample(design, names.a, names.b, spoken(locale))}${OPENS_ON_TAP.has(design.id) ? "" : "&quiet=1"}&k=${Date.now()}` };
      setFrames((fs) => [...fs.filter((x) => x.src === shownSrc.current), f]);
    }, typed.current ? 600 : 350);
    typed.current = false;
    return () => clearTimeout(w);
    // t, not locale: the sample's words are drawn again once their language arrives
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [near, design.id, names.a, names.b, t]);

  const pick = (id: string) => {
    if (id === cur) return;
    typed.current = false;
    setCur(id);
    // only the strip moves, never the page
    const s = strip.current, b = s?.querySelector<HTMLElement>(`[data-id="${id}"]`);
    if (s && b) s.scrollTo?.({ left: b.offsetLeft - (s.clientWidth - b.offsetWidth) / 2, behavior: reduceMotion() ? "auto" : "smooth" });
  };
  const type = (who: "a" | "b") => (e: React.ChangeEvent<HTMLInputElement>) => { typed.current = true; const v = e.target.value; setNames((n) => ({ ...n, [who]: v })); };
  const openFull = () => { window.open(prepareSample(design, names.a, names.b, spoken(locale)), "twofold-design-preview"); };
  const picture = (id: string) => (
    <picture>
      <source media="(min-width: 700px)" srcSet={`/landing/wide-${id}.webp`} />
      <img src={`/landing/inv-${id}.webp`} alt="" />
    </picture>
  );

  return (
    <section ref={box} id="invitations" className="tf-worlds" aria-labelledby="tf-worlds-h"
      onTouchStart={(e) => { const p = e.touches[0]; touch.current = strip.current?.contains(e.target as Node) ? null : { x: p.clientX, y: p.clientY }; }}
      onTouchEnd={(e) => {
        const from = touch.current, p = e.changedTouches[0];
        touch.current = null;
        if (!from) return;
        const dx = p.clientX - from.x, dy = p.clientY - from.y;
        if (Math.abs(dx) > 48 && Math.abs(dx) > Math.abs(dy) * 1.5) pick((dx < 0 ? next : before).id);
      }}>
      <h2 id="tf-worlds-h" className="sr-only">{t("ld.shelf.a")} {t("ld.shelf.b")}</h2>
      <div className="tf-world" aria-hidden="true">
        {near && <div key={cur} className="tf-world-pic">{picture(cur)}</div>}
        {frames.map((f) => (
          <iframe key={f.src} src={f.src} title={t("ld.wall.frame", { name: design.name })} tabIndex={-1}
            className={shown?.src === f.src && f.id === cur ? "on" : ""}
            onLoad={(e) => whenDrawn(e.currentTarget, () => {
              setShown(f);
              setFrames((fs) => fs.filter((x) => x.src === f.src || fs.indexOf(x) > fs.indexOf(f)));
            })} />
        ))}
        {/* the neighbours' pictures, so an arrow answers at once */}
        {shown && <div hidden>{picture(next.id)}{picture(before.id)}</div>}
      </div>
      <button type="button" className="tf-arrow prev" onClick={() => pick(before.id)} aria-label={t("ld.wall.prev")}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7" /></svg></button>
      <button type="button" className="tf-arrow next" onClick={() => pick(next.id)} aria-label={t("ld.wall.next")}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7" /></svg></button>
      <div className="tf-world-foot">
        <p className="tf-world-name" aria-live="polite"><b>{design.name}</b><span>{t(`ld.shelf.${design.id}`)}</span></p>
        <div className="tf-names">
          <span className="tf-names-say">{t("ld.wall.try")}</span>
          <input value={names.a} onChange={type("a")} placeholder={SAMPLE_NAMES[0]} maxLength={20} aria-label={t("ld.wall.yours")} autoComplete="off" />
          <em aria-hidden="true">&amp;</em>
          <input value={names.b} onChange={type("b")} placeholder={SAMPLE_NAMES[1]} maxLength={20} aria-label={t("ld.wall.theirs")} autoComplete="off" />
        </div>
        <button type="button" className="tf-btn glass" onClick={openFull}>{t("ld.wall.openIt")}</button>
      </div>
      <div ref={strip} className="tf-strip" role="group" aria-label={t("ld.wall.pick")}>
        {WORLDS.map((d) => (
          <button key={d.id} type="button" data-id={d.id} aria-pressed={d.id === cur} aria-label={d.name} title={shortName(d.name)} onClick={() => pick(d.id)}>
            <img src={near ? `/landing/thumb-${d.id}.webp` : undefined} alt="" width={64} height={80} />
          </button>
        ))}
      </div>
    </section>
  );
}

/* ------------------------------ both of you, in the same plan ------------------------------ */

const PAGES = ["seating", "guests", "budget", "timeline", "vendors"] as const;

/** the planner itself on a laptop's screen and on a phone, in the château's morning suite. Real pictures of the demo, in the visitor's language */
export function Together() {
  const { t, locale } = useT();
  const [page, setPage] = useState<(typeof PAGES)[number]>("seating");
  const lang = ["fr", "de", "es", "it"].find((l) => spoken(locale).startsWith(l)) ?? "en";
  const wide = useMediaQuery("(min-width: 900px)");
  // beside the laptop the phone is the other one's, somewhere else in the same plan;
  // on a phone it stands alone, large enough to read, and shows the page you pick
  const other = !wide ? page : page === "guests" ? "budget" : "guests";
  return (
    <section id="planner" className="tf-suite" aria-labelledby="tf-together-h">
      <div className="tf-suite-text">
        <h2 id="tf-together-h">{t("ld.duo.a")} <em>{t("ld.duo.b")}</em></h2>
        <p>{t("ld.duo.body")}</p>
        <div className="tf-tabs" role="group" aria-label={t("ld.duo.pages")}>
          {PAGES.map((p) => <button key={p} type="button" aria-pressed={p === page} onClick={() => setPage(p)}>{t(`pl.page.${p}`)}</button>)}
        </div>
      </div>
      <div className="tf-screens">
        {wide && <img key={page} className="tf-window" src={`/landing/plan/${lang}/${page}-wide.webp`} alt={t("ld.duo.alt", { page: t(`pl.page.${page}`) })} width={1792} height={1133} loading="lazy" />}
        <div className="tf-phone">
          <img key={other} className="tf-phone-screen" src={`/landing/plan/${lang}/${other}-phone.webp`} alt={t("ld.duo.altPhone", { page: t(`pl.page.${other}`) })} width={918} height={1995} loading="lazy" />
          <img className="tf-phone-body" src="/landing/phone.webp" alt="" width={1176} height={2226} loading="lazy" />
        </div>
      </div>
    </section>
  );
}

/* ------------------------------ honest notes ------------------------------ */

export function HonestNotes() {
  const { t } = useT();
  return (
    <section className="tf-notes" aria-label={t("ld.notes.label")}>
      <p><b>{t("ld.notes.payB")}</b> {t("ld.notes.pay")}</p>
      <p><b>{t("ld.notes.trackB")}</b> {t("ld.notes.track")}</p>
      <p><b>{t("ld.notes.yoursB")}</b> {t("ld.notes.yours")}</p>
    </section>
  );
}

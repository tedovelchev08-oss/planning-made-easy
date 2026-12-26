import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import type { StudioDesign } from "../../../api/_lib/studioDesigns";
import { GALLERY, OPENS_ON_TAP, SAMPLE_NAMES, prepareSample } from "../../lib/sampleInvitation";
import { spoken, useT } from "../../lib/i18n";
import "./landing.css";

/* =====================================================================
   The landing page. The words on the silk and the rings, then the
   invitations (one live, with your names), then the plan with both of you
   working in it, then what your guests see, then the price.
   ===================================================================== */

const reduceMotion = () =>
  typeof window !== "undefined" && window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;

/* ------------------------------ the duet ------------------------------ */

/**
 * The planner with both partners in it. Each takes a turn, a change lands,
 * and a quiet note says who did what. A loop, slowly; still for anyone
 * who has asked for less motion.
 */
export function Duet({ active = true }: { active?: boolean }) {
  const { t, locale } = useT();
  const euros = (n: number) => new Intl.NumberFormat(spoken(locale), { style: "currency", currency: "EUR", maximumFractionDigits: 0 }).format(n);
  const root = useRef<HTMLDivElement>(null);
  const curA = useRef<HTMLDivElement>(null);
  const curB = useRef<HTMLDivElement>(null);
  const sofiaStatus = useRef<HTMLSpanElement>(null);
  const flowers = useRef<HTMLSpanElement>(null);
  const [sofiaComing, setSofiaComing] = useState(false);
  const [flowerSpend, setFlowerSpend] = useState(1800);
  const [note, setNote] = useState<{ who: "a" | "b"; text: string } | null>(null);
  const [flash, setFlash] = useState(0);
  const [clickA, setClickA] = useState(0);
  const [clickB, setClickB] = useState(0);

  useEffect(() => {
    if (!active || reduceMotion()) return;
    const timers: number[] = [];
    const at = (el: HTMLElement | null, cur: HTMLDivElement | null, dx = 12) => {
      if (!el || !cur || !root.current) return;
      const r = el.getBoundingClientRect(), p = root.current.getBoundingClientRect();
      cur.style.transform = `translate(${r.left - p.left + dx}px, ${r.top - p.top + r.height / 2}px)`;
    };
    const park = () => {
      const p = root.current?.getBoundingClientRect();
      if (!p || !curA.current || !curB.current) return;
      curA.current.style.transform = `translate(${p.width * 0.18}px, ${p.height * 0.86}px)`;
      curB.current.style.transform = `translate(${p.width * 0.78}px, ${p.height * 0.12}px)`;
    };
    const say = (who: "a" | "b", text: string) => {
      setNote({ who, text });
      timers.push(window.setTimeout(() => setNote(null), 2600));
    };
    const steps: [number, () => void][] = [
      [600, () => at(sofiaStatus.current, curB.current)],
      [1500, () => { setClickB((n) => n + 1); setSofiaComing(true); setFlash((n) => n + 1); say("b", t("ld.duet.noteB")); }],
      [1600, () => at(flowers.current, curA.current, 30)],
      [1500, () => { setClickA((n) => n + 1); setFlowerSpend(2100); say("a", t("ld.duet.noteA", { amount: euros(2100) })); }],
      [2400, park],
      [2600, () => { setSofiaComing(false); setFlowerSpend(1800); }],
    ];
    const run = () => {
      let t = 0;
      for (const [wait, fn] of steps) { t += wait; timers.push(window.setTimeout(fn, t)); }
      timers.push(window.setTimeout(run, t + 600));
    };
    park();
    timers.push(window.setTimeout(run, 900));
    return () => timers.forEach(clearTimeout);
    // restarts when the language arrives, so the notes speak it too
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [active, t]);

  const still = !active || reduceMotion();

  return (
    <div ref={root} className="tf-planner" aria-label={t("ld.duet.label")}>
      <div className="tf-p-top">
        <div>
          <p className="tf-p-who">Ana &amp; Boris</p>
          <p className="tf-p-when">{t("ld.duet.when")}</p>
        </div>
        <p className="tf-p-here"><span className="tf-av a" aria-hidden="true">A</span><span className="tf-av b" aria-hidden="true">B</span><span>{t("ld.duet.here")}</span></p>
      </div>
      <p className="tf-p-tabs" aria-hidden="true"><b>{t("ld.duet.guests")}</b><span>{t("ld.duet.budget")}</span><span>{t("ld.duet.seating")}</span></p>
      <ul className="tf-rows">
        <li><span><span className="tf-g-name">Amara &amp; Kwame Okafor</span><span className="tf-g-sub">{t("ld.duet.risotto")}</span></span><span className="tf-st yes">{t("ld.duet.coming")}</span></li>
        <li><span><span className="tf-g-name">Liam Bennett</span><span className="tf-g-sub">{t("ld.duet.bestMan")}</span></span><span className="tf-st yes">{t("ld.duet.coming")}</span></li>
        <li key={flash} className={flash ? "tf-flash" : ""}>
          <span><span className="tf-g-name">Sofia &amp; Erik Lindqvist</span><span className="tf-g-sub">{t("ld.duet.bass")}</span></span>
          <span ref={sofiaStatus} className={`tf-st ${sofiaComing ? "yes" : "wait"}`}>{sofiaComing ? t("ld.duet.coming") : t("ld.duet.notYet")}</span>
        </li>
        <li><span><span className="tf-g-name">Marcus Silva</span><span className="tf-g-sub">{t("ld.duet.vegan")}</span></span><span className="tf-st wait">{t("ld.duet.notYet")}</span></li>
      </ul>
      <div className="tf-p-budget">
        <span className="tf-lbl">{t("ld.duet.flowers")}</span>
        <span ref={flowers} className="tf-val">{euros(flowerSpend)} <small>{t("ld.duet.of", { total: euros(2500) })}</small></span>
        <span className="tf-bar" aria-hidden="true"><i style={{ width: `${(flowerSpend / 2500) * 100}%` }} /></span>
      </div>
      <p className={`tf-feed ${note ? "on" : ""}`} aria-live="polite">
        {note && <><span className={`tf-av ${note.who}`} aria-hidden="true">{note.who === "a" ? "A" : "B"}</span><span>{note.text}</span><small>{t("ld.duet.now")}</small></>}
      </p>
      {!still && (
        <>
          <div ref={curA} className={`tf-cur a ${clickA ? (clickA % 2 ? "c1" : "c2") : ""}`} aria-hidden="true">
            <svg width="18" height="22" viewBox="0 0 18 22"><path d="M1 1l15 11-7 1.3L5.4 21z" fill="#9a7a3f" stroke="#fff" strokeWidth="1.4" strokeLinejoin="round" /></svg>
            <span>Ana</span>
          </div>
          <div ref={curB} className={`tf-cur b ${clickB ? (clickB % 2 ? "c1" : "c2") : ""}`} aria-hidden="true">
            <svg width="18" height="22" viewBox="0 0 18 22"><path d="M1 1l15 11-7 1.3L5.4 21z" fill="#5f6a75" stroke="#fff" strokeWidth="1.4" strokeLinejoin="round" /></svg>
            <span>Boris</span>
          </div>
        </>
      )}
    </div>
  );
}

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

/** both of you in the same plan, live: the planner as it is, working */
export function Together() {
  const { t } = useT();
  const box = useRef<HTMLElement>(null);
  const [seen, setSeen] = useState(false);
  useEffect(() => {
    const el = box.current;
    if (!el || typeof IntersectionObserver === "undefined") { setSeen(true); return; }
    const io = new IntersectionObserver(([e]) => setSeen(e.isIntersecting), { threshold: 0.3 });
    io.observe(el);
    return () => io.disconnect();
  }, []);
  return (
    <section ref={box} className="tf-together" aria-labelledby="tf-together-h">
      <div className="tf-together-text">
        <h2 id="tf-together-h">{t("ld.duo.a")} <em>{t("ld.duo.b")}</em></h2>
        <p>{t("ld.duo.body")}</p>
      </div>
      <Duet active={seen} />
    </section>
  );
}

/* ------------------------------ the invitations ------------------------------ */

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

/** the width, in CSS pixels, a design is laid out at inside the phone (its picture was taken at it too) */
const PHONE_W = 390;

/** shown at once, best-looking first: the designs made from real things (a book, photographs,
    a chart on a table, a card table, a cinema). "See all" adds the plainer ones. Reviewed at a
    phone's size, top to bottom, on 2026-12-26, after the owner found the first seven too basic. */
const FIRST = ["orange-grove", "palm-springs", "celestial", "all-in", "cinema", "palm-shadow", "map", "riviera", "tide"];

/**
 * The gallery (A2, owner's choice): one design live in a phone, with the
 * visitor's own names once they type them, over a backdrop that takes that
 * design's colours. Nothing loads until the section is near the screen.
 */
export function DesignGallery() {
  const { t, locale } = useT();
  const box = useRef<HTMLElement>(null);
  const [near, setNear] = useState(false);
  const [all, setAll] = useState(false);
  const [cur, setCur] = useState(FIRST[0]);
  const [names, setNames] = useState({ a: "", b: "" });
  // up to two live pages: the one on show stays until the next has drawn itself
  const [frames, setFrames] = useState<{ id: string; src: string }[]>([]);
  const [shown, setShown] = useState<{ id: string; src: string } | null>(null);
  const typed = useRef(false);
  const shownSrc = useRef<string | null>(null);
  shownSrc.current = shown?.src ?? null;
  const [back, setBack] = useState<{ ids: [string, string]; on: 0 | 1 }>({ ids: [FIRST[0], FIRST[0]], on: 0 });
  // the live page is 390px wide, scaled to the screen it sits in
  const screen = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = screen.current;
    if (!el) return;
    const fit = () => { if (el.clientWidth) el.style.setProperty("--s", String(el.clientWidth / PHONE_W)); };
    fit();
    if (typeof ResizeObserver === "undefined") return;
    const ro = new ResizeObserver(fit);
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  const first = FIRST.map((id) => GALLERY.find((d) => d.id === id)).filter((d): d is StudioDesign => !!d);
  const list = all ? [...first, ...GALLERY.filter((d) => !FIRST.includes(d.id))] : first;
  const design = GALLERY.find((d) => d.id === cur) ?? first[0];

  useEffect(() => {
    const el = box.current;
    if (!el || typeof IntersectionObserver === "undefined") { setNear(true); return; }
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { setNear(true); io.disconnect(); } }, { rootMargin: "600px 0px" });
    io.observe(el);
    return () => io.disconnect();
  }, []);

  // the design's page reads the sample from this device; typed names wait for a pause
  useEffect(() => {
    if (!near || !design) return;
    const go = () => {
      const f = { id: design.id, src: `${prepareSample(design, names.a, names.b, spoken(locale))}${OPENS_ON_TAP.has(design.id) ? "" : "&quiet=1"}&k=${Date.now()}` };
      setFrames((fs) => [...fs.filter((x) => x.src === shownSrc.current), f]);
    };
    // a new design loads at once; typed names wait for a pause
    if (!typed.current) { go(); return; }
    typed.current = false;
    const w = window.setTimeout(go, 600);
    return () => clearTimeout(w);
    // t, not locale: the sample's words are drawn again once their language arrives
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [near, design?.id, names.a, names.b, t]);

  const pick = (id: string) => {
    if (id === cur) return;
    typed.current = false;
    setCur(id);
    setBack((b) => { const on = b.on ? 0 : 1; const ids: [string, string] = [...b.ids]; ids[on] = id; return { ids, on }; });
  };
  const openFull = () => { if (design) window.open(prepareSample(design, names.a, names.b, spoken(locale)), "twofold-design-preview"); };
  const plan = design?.plan === "luxe" ? "Luxe" : "Celebration";

  return (
    <section ref={box} id="invitations" className="tf-gallery" style={{ "--dot": design?.placeholder.to } as React.CSSProperties}>
      {back.ids.map((id, k) => (
        <div key={k} className={`tf-amb ${back.on === k ? "on" : ""}`} aria-hidden="true" style={near ? { backgroundImage: `url(/landing/inv-${id}.jpg)` } : undefined} />
      ))}
      <div className="tf-tint" aria-hidden="true" />
      <div className="tf-gallery-text">
        <h2>{t("ld.shelf.a")} <em>{t("ld.shelf.b")}</em></h2>
        <p>{t("ld.wall.body")}</p>
        <div className="tf-try">
          <p>{t("ld.wall.names")}</p>
          <div className="tf-names">
            <input value={names.a} onChange={(e) => { typed.current = true; setNames((n) => ({ ...n, a: e.target.value })); }} placeholder={SAMPLE_NAMES[0]} maxLength={20} aria-label={t("ld.wall.yours")} autoComplete="off" />
            <em aria-hidden="true">&amp;</em>
            <input value={names.b} onChange={(e) => { typed.current = true; setNames((n) => ({ ...n, b: e.target.value })); }} placeholder={SAMPLE_NAMES[1]} maxLength={20} aria-label={t("ld.wall.theirs")} autoComplete="off" />
          </div>
        </div>
      </div>
      <div className="tf-show">
        <div className="tf-glow" aria-hidden="true" />
        <div className="tf-device">
          <div className="tf-screen" ref={screen}>
            {/* the design's picture shows at once; its live page fades in over it once drawn */}
            <img src={`/landing/inv-${cur}.jpg`} alt="" width={600} height={1298} className={shown?.id === cur ? "" : "on"} />
            {frames.map((f) => (
              <iframe key={f.src} src={f.src} title={t("ld.wall.frame", { name: design?.name ?? "" })}
                className={shown?.src === f.src && f.id === cur ? "on" : ""}
                tabIndex={shown?.src === f.src ? 0 : -1}
                onLoad={(e) => whenDrawn(e.currentTarget, () => {
                  setShown(f);
                  setFrames((fs) => fs.filter((x) => x.src === f.src || fs.indexOf(x) > fs.indexOf(f)));
                })} />
            ))}
          </div>
        </div>
        <div className="tf-picks" role="group" aria-label={t("ld.wall.pick")}>
          {list.map((d) => (
            <button key={d.id} type="button" className="tf-pick" aria-pressed={d.id === cur} onClick={() => pick(d.id)}>
              <img src={`/landing/inv-${d.id}.jpg`} alt="" width={64} height={92} loading="lazy" />
              <span>{d.name.replace(/^The /, "")}</span>
            </button>
          ))}
        </div>
        <p className="tf-cap" aria-live="polite">
          <b>{design?.name}</b>
          <span>{design && t(`ld.shelf.${design.id}`)}</span>
          <small>{t("ld.wall.plan", { plan })}</small>
        </p>
        <button type="button" className="tf-full" onClick={openFull}>{t("ld.wall.open")}</button>
      </div>
      {!all && GALLERY.length > first.length && (
        <button type="button" className="tf-more" onClick={() => setAll(true)}>{t("ld.wall.all", { n: GALLERY.length })}</button>
      )}
    </section>
  );
}

/* ------------------------------ the guest's side ------------------------------ */

/** a real sequence, so the steps are numbered: message, invitation, reply */
export function GuestSide() {
  const { t } = useT();
  return (
    <section id="guests" className="tf-guests">
      <h2>{t("ld.guests.a")} <em>{t("ld.guests.b")}</em></h2>
      <ol className="tf-steps">
        <li>
          <div className="tf-step-art tf-msg" aria-hidden="true">
            <p className="tf-bubble">{t("ld.guests.bubble")}<span>{t("ld.guests.openInv")}</span></p>
          </div>
          <h3><span>1</span>{t("ld.guests.s1")}</h3>
          <p>{t("ld.guests.s1.body")}</p>
        </li>
        <li>
          <div className="tf-step-art tf-inv" aria-hidden="true"><img src="/landing/inv-tide.jpg" alt="" width={600} height={1298} loading="lazy" /></div>
          <h3><span>2</span>{t("ld.guests.s2")}</h3>
          <p>{t("ld.guests.s2.body")}</p>
        </li>
        <li>
          <div className="tf-step-art tf-reply" aria-hidden="true">
            <p className="tf-r-q">{t("ld.guests.q")}</p>
            <p className="tf-r-a">{t("ld.guests.ans")}</p>
            <p className="tf-r-land"><span className="tf-st yes">{t("ld.duet.coming")}</span> Sofia &amp; Erik Lindqvist</p>
          </div>
          <h3><span>3</span>{t("ld.guests.s3")}</h3>
          <p>{t("ld.guests.s3.body")}</p>
        </li>
      </ol>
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

import { useEffect, useState } from "react";
import { AnimatePresence, m } from "framer-motion";
import { ChevronLeft, ChevronRight, Lock } from "lucide-react";
import { TESTIMONIALS } from "../../lib/data";
import { FOUNDING, PLANS, PLAN_ORDER, formatPrice, foundingListOpen, type FoundingOffer, type Plan } from "../../lib/plans";
import { GALLERY } from "../../lib/sampleInvitation";
import { foundingOffer } from "../../lib/api";
import { useCurrency } from "../../lib/currency";
import { Link, useNavigate } from "react-router-dom";
import { useApp } from "../../lib/store";
import { useMediaQuery } from "../../lib/hooks";
import { CurrencySelect, Reveal, Stars } from "../ui";
import { useT } from "../../lib/i18n";

/* ------------------------------ pricing ------------------------------ */

/** what stands behind each door */
const DOORS: Record<Plan, Record<string, string>> = {
  essential: { "--pic": "url(/landing/suite.webp)", "--at": "26% 50%" },
  celebration: { "--pic": "url(/designs/art-deco/assets/hall-tall.webp)", "--at": "50% 70%" },
  luxe: { "--pic": "url(/designs/passage/assets/first-wide.webp)", "--at": "50% 60%" },
};

/**
 * Free to start, two one-time upgrades. Plans, prices and feature lists all
 * come from lib/plans.ts; the currency is the visitor's to choose, and the
 * number is the same in each (€49 / $49 / £49) — never a conversion.
 */
export function Pricing() {
  const { openCheckout, openAuth, user, mode } = useApp();
  const navigate = useNavigate();
  const [currency, setCurrency] = useCurrency();
  const { t } = useT();
  // once payments are open: the founding offer, while seats are left
  const [offer, setOffer] = useState<FoundingOffer | null>(null);
  useEffect(() => {
    if (foundingListOpen() || mode !== "cloud") return;
    let live = true;
    void foundingOffer().then((o) => { if (live) setOffer(o); });
    return () => { live = false; };
  }, [mode]);

  const choose = (plan: Plan) => {
    if (plan === "essential") {
      // the free plan is not bought: it starts the planner
      if (mode === "demo") navigate("/demo");
      else if (user) navigate("/planner");
      else openAuth("begin");
      return;
    }
    // a purchase attaches to a wedding, so it needs an account first
    if (mode === "cloud" && !user) { openAuth("begin"); return; }
    openCheckout(plan);
  };

  const [open, setOpen] = useState<Plan>("luxe");
  const wide = useMediaQuery("(min-width: 900px)");
  const studio = (plan: string) => GALLERY.filter((d) => (plan === "luxe") === (d.plan === "luxe")).length;
  const founding = foundingListOpen() || offer?.open;

  return (
    <section id="pricing" className="tf-price" aria-labelledby="tf-price-h">
      <div className="tf-price-top">
        <div>
          <h2 id="tf-price-h">{t("ld.price.a")} <em>{t("ld.price.b")}</em></h2>
          <p>{t("ld.price.body", { free: PLANS.essential.name })}</p>
          {/* the founding offer, said plainly: where to ask for it before payments open, how many are left after */}
          {founding && (
            <p>
              {t("ld.price.founding", { n: FOUNDING.seats, celebration: formatPrice(FOUNDING.celebration, currency), luxe: formatPrice(FOUNDING.luxe, currency) })}{" "}
              {foundingListOpen() ? <Link to="/founding">{t("ld.price.tell")}</Link> : offer && t("ld.price.left", { left: offer.left, n: FOUNDING.seats })}
            </p>
          )}
        </div>
        <CurrencySelect value={currency} onChange={setCurrency} tone="dark" className="mt-6" />
      </div>

      {/* three doors, each a room of its own. On a phone one stands open and the others are a strip to tap */}
      <div className="tf-doors">
        {PLAN_ORDER.map((id) => {
          const plan = PLANS[id];
          const free = plan.price === 0;
          const isOpen = open === id;
          const face = (
            <>
              <h3>{plan.name}</h3>
              <span className="tf-door-say">{t(`ld.price.${id}`)}</span>
              <span className="tf-door-price">{formatPrice(plan.price, currency)}</span>
            </>
          );
          return (
            <article key={id} className={`tf-door ${id === "luxe" ? "lux" : ""} ${isOpen ? "open" : ""}`} style={DOORS[id] as React.CSSProperties}
              aria-label={free ? t("ld.price.ariaFree", { plan: plan.name }) : t("ld.price.ariaPaid", { plan: plan.name, price: formatPrice(plan.price, currency) })}>
              {wide ? <div className="tf-door-face">{face}</div>
                : <button type="button" className="tf-door-face" aria-expanded={isOpen} aria-controls={`tf-door-${id}`} onClick={() => setOpen(id)}>{face}</button>}
              <div className="tf-door-in" id={`tf-door-${id}`}>
                <div>
                  <ul>{[1, 2, 3].map((k) => <li key={k}>{t(`ld.price.${id}.${k}`, { n: studio(id) })}</li>)}</ul>
                  <button type="button" onClick={() => choose(id)} className={`tf-btn ${id === "luxe" ? "gold" : "glass"}`}>
                    {free ? t("ld.price.startFree") : t("ld.price.choose", { plan: plan.name })}
                  </button>
                </div>
              </div>
            </article>
          );
        })}
      </div>

      <div className="tf-price-foot">
        <details className="tf-all">
          <summary>{t("ld.price.all")}</summary>
          <div>
            {PLAN_ORDER.map((id) => (
              <div key={id}>
                <h4>{PLANS[id].name}</h4>
                <ul>{PLANS[id].features.map((f, k) => <li key={f}>{t(`pl.${id}.f${k}`)}</li>)}</ul>
              </div>
            ))}
          </div>
        </details>
        <p className="flex flex-wrap items-center justify-center gap-2">
          <Lock size={13} className="text-champagne" aria-hidden="true" />
          {t("ld.price.secure")}
        </p>
      </div>
    </section>
  );
}

/* ------------------------------ testimonials ------------------------------ */

function QuoteBlock({ t, big = false, className = "" }: { t: (typeof TESTIMONIALS)[number]; big?: boolean; className?: string }) {
  return (
    <figure className={`relative ${className}`}>
      <span className="pointer-events-none absolute -left-3 -top-9 font-display text-ornament leading-none text-blush/35 select-none" aria-hidden="true">“</span>
      <Stars className="relative" />
      <blockquote className={`relative mt-4 font-display leading-snug text-ink ${big ? "text-heading sm:text-display-xs" : "text-title sm:text-title-lg"}`}>
        {t.quote}
      </blockquote>
      <figcaption className="mt-5 flex items-center gap-3">
        <span className="h-px w-8 bg-blush-deep/70" aria-hidden="true" />
        <span className="text-small font-medium text-ink">{t.names}</span>
        <span className="text-small font-medium text-ink-mute">· {t.city}</span>
      </figcaption>
    </figure>
  );
}

export function Stories() {
  const isMd = useMediaQuery("(min-width: 768px)");
  const [idx, setIdx] = useState(0);
  // Nothing real to show — render nothing rather than an empty shell or, as
  // before, invented quotes. Populate TESTIMONIALS and the section returns.
  const hasStories = TESTIMONIALS.length > 0;
  const next = () => setIdx((i) => (i + 1) % TESTIMONIALS.length);
  const prev = () => setIdx((i) => (i - 1 + TESTIMONIALS.length) % TESTIMONIALS.length);

  if (!hasStories) return null;

  return (
    <section id="stories" className="relative mx-auto max-w-7xl scroll-mt-28 px-5 py-24 sm:px-8 sm:py-32">
      <Reveal>
        <p className="flex items-center gap-3 text-eyebrow font-medium uppercase tracking-label-x text-blush-deep">
          <span className="h-px w-9 bg-blush-deep/60" /> Love notes
        </p>
        <h2 className="mt-5 font-display text-4xl leading-[1.08] tracking-tight text-ink sm:text-5xl">
          Couples kept <em className="text-blush-deep">the calm.</em>
        </h2>
      </Reveal>

      {isMd ? (
        <div className="mt-16 grid grid-cols-12 gap-x-10 gap-y-20">
          <Reveal className="col-span-7"><QuoteBlock t={TESTIMONIALS[0]} big /></Reveal>
          <Reveal className="col-span-5 mt-24" delay={0.15}><QuoteBlock t={TESTIMONIALS[1]} /></Reveal>
          <Reveal className="col-span-5 -mt-6" delay={0.1}><QuoteBlock t={TESTIMONIALS[2]} /></Reveal>
          <Reveal className="col-span-7 mt-14" delay={0.2}><QuoteBlock t={TESTIMONIALS[3]} big /></Reveal>
        </div>
      ) : (
        <div className="mt-12">
          <div className="relative overflow-hidden rounded-panel border border-white/70 bg-white/50 p-8 backdrop-blur-md">
            <AnimatePresence mode="wait">
              <m.div
                key={idx}
                initial={{ opacity: 0, x: 40 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -40 }}
                transition={{ duration: 0.4, ease: [0.22, 1, 0.36, 1] }}
              >
                <QuoteBlock t={TESTIMONIALS[idx]} big />
              </m.div>
            </AnimatePresence>
          </div>
          <div className="mt-5 flex items-center justify-between">
            <div className="flex gap-2">
              {TESTIMONIALS.map((_, i) => (
                <button key={i} onClick={() => setIdx(i)} aria-label={`Story ${i + 1}`}
                  className={`h-2 rounded-full transition-all duration-300 cursor-pointer ${i === idx ? "w-7 bg-blush-deep" : "w-2 bg-ink/20 hover:bg-ink/40"}`} />
              ))}
            </div>
            <div className="flex gap-2">
              <button onClick={prev} aria-label="Previous story" className="rounded-full border border-ink/15 p-2.5 text-ink-2 transition hover:border-ink/40 hover:text-ink cursor-pointer"><ChevronLeft size={15} /></button>
              <button onClick={next} aria-label="Next story" className="rounded-full border border-ink/15 p-2.5 text-ink-2 transition hover:border-ink/40 hover:text-ink cursor-pointer"><ChevronRight size={15} /></button>
            </div>
          </div>
        </div>
      )}
    </section>
  );
}

import React, { useEffect, useMemo, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { createPortal } from "react-dom";
import { ArrowRight, Check, Loader2, Lock, RefreshCw, Sparkles, X } from "lucide-react";
import { TIERS, Plan, planRank } from "../lib/data";
import { FEATURES, FOUNDING, PLANS, PLAN_ORDER, CURRENCIES, CURRENCY_ORDER, FREE_GUEST_LIMIT, formatPrice, foundingBeforeDeadline, foundingListOpen, foundingPrice, upgradePrice, type Currency, type FoundingOffer } from "../lib/plans";
import { useCurrency } from "../lib/currency";
import { purchaseArrived } from "../lib/checkout";
import { useApp, usePrefersReducedMotion, useToasts } from "../lib/store";
import { authApi, createCheckoutSession, foundingOffer, joinFoundingList } from "../lib/api";
import { I18nProvider, LOCALES, browserLocale, spoken, translate, useT, withParts, type Locale } from "../lib/i18n";
import { captureError, track } from "../lib/report";
import { SUPPORT_EMAIL } from "../lib/links";
import { localPhoto } from "../lib/images";
import { splitNames } from "../lib/names";

/* ------------------------------ logo ------------------------------ */

export function Logo({ dark = false, className = "" }: { dark?: boolean; className?: string }) {
  // the Twofold wordmark: the two O's are her ring (with its solitaire) and his band
  return (
    <span className={`inline-flex items-center select-none ${className}`}>
      <img
        src={dark ? "/brand/twofold-wordmark-on-dark.svg" : "/brand/twofold-wordmark-on-light.svg"}
        alt="Twofold"
        width={132}
        height={22}
        className="block h-[22px] w-auto"
        draggable={false}
      />
    </span>
  );
}

/* ------------------------------ buttons ------------------------------ */

const btnBase =
  "inline-flex items-center justify-center gap-2 font-medium transition-all duration-300 active:scale-[0.97] disabled:opacity-50 disabled:pointer-events-none cursor-pointer";

export const btn = {
  ink: `${btnBase} rounded-full bg-ink text-cream hover:bg-ink/85 hover:shadow-lift px-6 py-3`,
  gold: `${btnBase} rounded-full bg-gold text-ink hover:brightness-105 hover:shadow-lift px-6 py-3`,
  blush: `${btnBase} rounded-full bg-blush-deep text-white hover:brightness-105 px-6 py-3`,
  outline: `${btnBase} rounded-full border border-ink/20 text-ink hover:border-ink/50 hover:bg-white/60 px-6 py-3`,
  outlineLight: `${btnBase} rounded-full border border-cream/40 text-cream hover:bg-cream/10 px-6 py-3`,
  ghost: `${btnBase} rounded-full px-4 py-2 text-ink-2 hover:text-ink hover:bg-ink/5`,
  sm: `${btnBase} rounded-full px-4 py-2 text-sm`,
};

/* ------------------------------ inputs ------------------------------ */

export const inputCls =
  "w-full rounded-[2px] border border-[rgb(28_26_23/.16)] bg-[#fbf7ef] px-3.5 py-2.5 text-[15px] text-[#1c1a17] placeholder:text-[rgb(28_26_23/.42)] caret-[#7a5c28] hover:border-[rgb(28_26_23/.3)] focus:border-[#7a5c28] focus:outline-none focus:ring-1 focus:ring-[#7a5c28] transition";

export const selectCls =
  "rounded-[2px] border border-[rgb(28_26_23/.16)] bg-[#fbf7ef] px-3 py-2.5 text-[14px] text-[#1c1a17] hover:border-[rgb(28_26_23/.3)] focus:border-[#7a5c28] focus:outline-none focus:ring-1 focus:ring-[#7a5c28] transition cursor-pointer";

export function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <label className="block">
      <span className="mb-1.5 block text-[13px] text-[rgb(28_26_23/.7)]">{label}</span>
      {children}
    </label>
  );
}

/* ------------------------------ pills ------------------------------ */

const tones: Record<string, string> = {
  confirmed: "bg-sage-soft text-sage-deep border-sage/50",
  pending: "bg-blush-soft text-blush-deep border-blush/60",
  declined: "bg-ink/5 text-ink-mute border-ink/10",
  Inquiry: "bg-lav-soft text-lav-deep border-lav/60",
  Proposal: "bg-blush-soft text-blush-deep border-blush/60",
  Booked: "bg-sage-soft text-sage-deep border-sage/50",
  Declined: "bg-ink/5 text-ink-mute border-ink/10",
  gold: "bg-gold-soft text-gold-deep border-gold/40",
};

export function Pill({ tone, children, className = "" }: { tone: string; children: React.ReactNode; className?: string }) {
  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[0.72rem] font-medium tracking-wide whitespace-nowrap ${tones[tone] ?? "bg-ink/5 text-ink-2 border-ink/10"} ${className}`}>
      {children}
    </span>
  );
}

/* ------------------------------ modal / drawer ------------------------------ */

export function Modal({
  open, onClose, children, wide = false, label,
}: { open: boolean; onClose: () => void; children: React.ReactNode; wide?: boolean; label: string }) {
  const dlgRef = useRef<HTMLDivElement>(null);
  const { t } = useT();

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    document.addEventListener("keydown", onKey);
    const prev = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => { document.removeEventListener("keydown", onKey); document.body.style.overflow = prev; };
  }, [open, onClose]);

  // move focus into the dialog on open, restore it to the trigger on close
  useEffect(() => {
    if (!open) return;
    const trigger = document.activeElement as HTMLElement | null;
    const timer = window.setTimeout(() => dlgRef.current?.focus(), 40);
    return () => { window.clearTimeout(timer); trigger?.focus?.(); };
  }, [open]);

  // A closing layer stops taking clicks the moment its exit starts. The
  // sign-in modal once finished fading out without ever unmounting, leaving an
  // invisible full-screen overlay that swallowed every click on the page.
  // pointer-events is not animatable, so framer applies it instantly.
  return createPortal(
    <AnimatePresence>
      {open && (
        <motion.div
          className="fixed inset-0 z-[80] flex items-end sm:items-center justify-center p-0 sm:p-6"
          initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0, pointerEvents: "none" }}
        >
          <button aria-label={t("ui.closeDialog")} className="absolute inset-0 bg-ink/45 backdrop-blur-[3px] cursor-default" onClick={onClose} />
          <motion.div
            ref={dlgRef} tabIndex={-1}
            role="dialog" aria-modal="true" aria-label={label}
            initial={{ y: 46, opacity: 0, scale: 0.98 }}
            animate={{ y: 0, opacity: 1, scale: 1 }}
            exit={{ y: 30, opacity: 0, scale: 0.98 }}
            transition={{ type: "spring", stiffness: 320, damping: 30 }}
            className={`relative w-full ${wide ? "sm:max-w-3xl" : "sm:max-w-lg"} max-h-[92vh] overflow-y-auto rounded-t-[10px] sm:rounded-[3px] bg-[#f6f0e4] shadow-[0_40px_80px_-30px_rgb(0_0_0/.55)]`}
          >
            <button
              onClick={onClose} aria-label={t("ui.close")}
              className="absolute right-3 top-3 z-10 flex h-10 w-10 items-center justify-center rounded-full text-ink-2 transition hover:bg-ink/5 hover:text-ink cursor-pointer"
            >
              <X size={18} strokeWidth={1.6} />
            </button>
            {children}
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>,
    document.body,
  );
}

/* ------------------------------ reveal ------------------------------ */

export function Reveal({ children, delay = 0, y = 30, className = "" }: { children: React.ReactNode; delay?: number; y?: number; className?: string }) {
  return (
    <motion.div
      className={className}
      initial={{ opacity: 0, y }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "-60px" }}
      transition={{ duration: 0.8, delay, ease: [0.22, 1, 0.36, 1] }}
    >
      {children}
    </motion.div>
  );
}

/* ------------------------------ empty state ------------------------------ */

export function EmptyState({ title, body, action }: { title: string; body: string; action?: React.ReactNode }) {
  return (
    <div className="flex flex-col items-center justify-center rounded-[3px] border border-dashed border-ink/20 px-8 py-16 text-center">
      {/* the two rings, linked */}
      <svg width="56" height="34" viewBox="0 0 56 34" fill="none" aria-hidden="true" className="mb-5">
        <circle cx="21" cy="17" r="13" stroke="#c9a86a" strokeWidth="1.6" />
        <circle cx="35" cy="17" r="13" stroke="#7a5c28" strokeWidth="1.6" />
      </svg>
      <h3 className="font-display text-2xl text-ink">{title}</h3>
      <p className="mt-2 max-w-sm text-[0.95rem] leading-relaxed text-ink-2">{body}</p>
      {action && <div className="mt-6">{action}</div>}
    </div>
  );
}

/* ------------------------------ toasts ------------------------------ */

export function ToastHost() {
  const { toasts, dismissToast } = useToasts();
  const { t: tr } = useT();
  return createPortal(
    <div className="pointer-events-none fixed bottom-5 right-5 z-[95] flex w-[min(92vw,360px)] flex-col gap-2.5" aria-live="polite">
      <AnimatePresence>
        {toasts.map((t) => (
          <motion.div
            key={t.id}
            layout
            initial={{ opacity: 0, y: 24, scale: 0.96 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, x: 40 }}
            transition={{ type: "spring", stiffness: 380, damping: 30 }}
            className="pointer-events-auto flex items-start gap-3 rounded-2xl border border-white/60 bg-ink/95 px-4 py-3.5 text-cream shadow-glass backdrop-blur"
          >
            <span className={`mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full ${t.tone === "success" ? "bg-sage text-ink" : t.tone === "warn" ? "bg-blush text-ink" : "bg-lav text-ink"}`}>
              <Check size={12} strokeWidth={3} />
            </span>
            <div className="min-w-0 flex-1">
              <p className="text-sm font-medium">{t.title}</p>
              {t.desc && <p className="mt-0.5 text-xs text-cream/70">{t.desc}</p>}
            </div>
            <button onClick={() => dismissToast(t.id)} aria-label={tr("ui.dismiss")} className="text-cream/50 transition hover:text-cream cursor-pointer">
              <X size={14} />
            </button>
          </motion.div>
        ))}
      </AnimatePresence>
    </div>,
    document.body,
  );
}

/* ------------------------------ plan tag ------------------------------ */

/** A small "Celebration" / "Luxe" marker on a control the current plan doesn't include. */
export function PlanTag({ plan }: { plan: Plan }) {
  return (
    <span className="inline-flex items-center gap-1 whitespace-nowrap text-[12.5px] text-[#7a5c28]">
      <Lock size={11} strokeWidth={1.8} aria-hidden="true" /> {PLANS[plan].name}
    </span>
  );
}

/* ------------------------------ currency ------------------------------ */

/** A small, quiet currency picker: prices are the same number in each. */
export function CurrencySelect({ value, onChange, className = "", tone = "light", label = "Currency" }: {
  value: Currency; onChange: (c: Currency) => void; className?: string; tone?: "light" | "dark"; label?: string;
}) {
  return (
    <label className={`inline-flex items-center gap-2 text-[0.72rem] font-medium ${tone === "dark" ? "text-cream/70" : "text-ink-mute"} ${className}`}>
      {label}
      <select
        value={value}
        onChange={(e) => onChange(e.target.value as Currency)}
        className={`cursor-pointer rounded-full border px-3 py-1.5 text-[0.75rem] font-medium focus:outline-none focus-visible:ring-2 focus-visible:ring-gold ${
          tone === "dark" ? "border-cream/25 bg-transparent text-cream" : "border-ink/15 bg-white/80 text-ink"
        }`}
      >
        {CURRENCY_ORDER.map((c) => <option key={c} value={c}>{CURRENCIES[c].label}</option>)}
      </select>
    </label>
  );
}

/* ------------------------------ upgrade prompt ------------------------------ */

/**
 * Shown when someone on a plan reaches a feature it doesn't include. It
 * explains rather than blocks: what the feature does, which plan has it and
 * the one-time price — never a bare error or a disabled control.
 */
export function UpgradeModal() {
  const { upgrade, closeUpgrade, openCheckout, db } = useApp();
  const { t } = useT();
  const [currency, setCurrency] = useCurrency();
  const [compare, setCompare] = useState(false);
  const feature = upgrade ? FEATURES[upgrade] : null;

  useEffect(() => { if (upgrade) setCompare(false); }, [upgrade]);

  const go = (plan: Plan) => { closeUpgrade(); openCheckout(plan); };
  const atLimit = upgrade === "unlimitedGuests";
  const plan = feature ? PLANS[feature.plan] : null;

  return (
    <Modal open={!!upgrade} onClose={closeUpgrade} label={t("up.label")}>
      {feature && plan && (
        <div className="p-7 sm:p-9">
          <p className="flex items-center gap-2 text-[0.7rem] font-medium uppercase tracking-[0.2em] text-gold-deep">
            <Sparkles size={13} /> {atLimit ? t("up.growing") : t("up.premium")}
          </p>
          <h2 className="mt-3 font-display text-[1.9rem] leading-tight text-ink">
            {atLimit ? t("up.limit", { plan: PLANS.essential.name }) : t(`feat.${upgrade}`)}
          </h2>
          <p className="mt-3 text-[0.95rem] leading-relaxed text-ink-2">
            {atLimit ? t("up.limit.body", { plan: PLANS.essential.name, n: FREE_GUEST_LIMIT }) : t(`feat.${upgrade}.body`)}
          </p>

          <div className="mt-6 rounded-2xl border border-gold/40 bg-gold-soft/40 p-5">
            <p className="text-[0.9rem] font-medium text-ink">
              {t(atLimit ? "up.unlimited" : "up.included", { plan: plan.name })}
            </p>
            <p className="mt-1 text-[0.85rem] text-ink-2">
              {withParts(t("up.for"), { price: <strong className="text-ink">{formatPrice(upgradePrice(plan.id, db.plan) ?? plan.price, currency)}</strong> })}
              {db.plan !== "essential" && <> {t("up.diff", { plan: PLANS[db.plan].name })}</>}
            </p>
            <CurrencySelect value={currency} onChange={setCurrency} label={t("onboard.currency")} className="mt-3" />
          </div>

          {!compare ? (
            <div className="mt-6 flex flex-col gap-3 sm:flex-row">
              <button className={`${btn.ink} flex-1`} onClick={() => go(feature.plan)}>
                {t("up.to", { plan: plan.name })}
              </button>
              <button className={`${btn.outline} flex-1`} onClick={() => setCompare(true)}>{t("up.all")}</button>
            </div>
          ) : (
            <ul className="mt-6 space-y-2.5" aria-label={t("up.allLabel")}>
              {PLAN_ORDER.map((id) => {
                const p = PLANS[id];
                const current = db.plan === id;
                const owned = planRank(id) <= planRank(db.plan);
                return (
                  <li key={id} className={`flex items-center gap-4 rounded-2xl border px-4 py-3.5 ${p.featured ? "border-blush-deep/50 bg-blush-soft/40" : "border-ink/10 bg-white/70"}`}>
                    <div className="min-w-0 flex-1">
                      <p className="font-display text-lg text-ink">
                        {p.name}{" "}
                        <span className="font-sans text-[0.8rem] font-medium text-ink-2">
                          {p.price === 0 ? t("up.free") : owned ? "" : t("up.once", { price: formatPrice(upgradePrice(id, db.plan) ?? p.price, currency) })}
                        </span>
                      </p>
                      <p className="mt-0.5 text-[0.78rem] leading-snug text-ink-2">{t(`plan.${id}`)}</p>
                    </div>
                    {current ? (
                      <span className="shrink-0 text-[0.72rem] font-medium uppercase tracking-[0.12em] text-sage-deep">{t("up.yours")}</span>
                    ) : owned ? null : (
                      <button className={`${btn.sm} shrink-0 bg-ink text-cream hover:bg-ink/85`} onClick={() => go(id)}>{t("up.choose")}</button>
                    )}
                  </li>
                );
              })}
            </ul>
          )}
        </div>
      )}
    </Modal>
  );
}

/* ------------------------------ checkout (real Stripe · one-time) ------------------------------ */

/** Stashed before redirecting to Stripe so the return gate knows what to wait for. */
const PENDING_TIER_KEY = "luma:pendingTier";

export function CheckoutModal() {
  const { checkout, closeCheckout, toast, db, mode, weddingId } = useApp();
  const { t, locale } = useT();
  const [currency, setCurrency] = useCurrency();
  const [step, setStep] = useState<"review" | "starting" | "error" | "listed">("review");
  const [errMsg, setErrMsg] = useState<string | null>(null);
  const [listedAs, setListedAs] = useState<string | null>(null);
  const tier = TIERS.find((x) => x.id === checkout);
  // before payments open: the founding price, and "tell me when I can pay" instead of a checkout
  const founding = foundingListOpen();
  // once they are open: the founding price while seats are left (the server decides, and charges it)
  const [offer, setOffer] = useState<FoundingOffer | null | undefined>(undefined);
  useEffect(() => {
    if (!checkout || founding) return;
    if (mode !== "cloud") { setOffer(null); return; }
    let live = true;
    setOffer(undefined);
    void foundingOffer(weddingId).then((o) => { if (live) setOffer(o); });
    return () => { live = false; };
  }, [checkout, founding, mode, weddingId]);
  const foundingCharge = tier ? foundingPrice(tier.id, db.plan) : null;
  const foundingApplies = foundingCharge !== null && (founding || (mode === "cloud" ? !!(offer?.applies ?? offer?.open) : foundingBeforeDeadline()));
  // what this wedding actually pays: the difference when upgrading
  const usual = tier ? upgradePrice(tier.id, db.plan) ?? tier.price : 0;
  const charge = foundingApplies && foundingCharge !== null ? foundingCharge : usual;
  const priceKnown = founding || mode !== "cloud" || offer !== undefined;

  useEffect(() => {
    if (checkout) { setStep("review"); setErrMsg(null); }
  }, [checkout]);

  const startPayment = async () => {
    if (!tier) return;
    // Monotonic guard — a UX affordance only. The webhook is the real authority
    // on entitlements; the client can never grant itself a plan.
    if (planRank(tier.id) <= planRank(db.plan)) {
      const owned = TIERS[planRank(db.plan)];
      toast(
        db.plan === tier.id ? t("co.own") : t("co.more"),
        t("co.own.body", { plan: owned.name }),
        "info",
      );
      closeCheckout();
      return;
    }

    if (founding) {
      if (tier.id === "essential") return;
      setStep("starting");
      setErrMsg(null);
      try {
        // the demo has no account to write to: say what would happen
        setListedAs(mode === "cloud" ? await joinFoundingList({ signedIn: true, plan: tier.id, locale }) : null);
        setStep("listed");
      } catch (err) {
        setStep("error");
        setErrMsg(err instanceof Error ? err.message : t("co.failed.body"));
      }
      return;
    }

    if (mode !== "cloud") {
      // Demo: clearly-labeled simulation. No server, no real money, no entitlement.
      toast(t("co.demoDone", { plan: tier.name }), t("co.demoDone.body"), "info");
      closeCheckout();
      return;
    }

    setStep("starting");
    setErrMsg(null);
    try {
      sessionStorage.setItem(PENDING_TIER_KEY, tier.id);
      if (!weddingId) throw new Error(t("co.noWedding"));
      const url = await createCheckoutSession(tier.id, weddingId, currency);
      // Top-level navigation to Stripe Checkout. The entitlement is granted by
      // the webhook; on return, CheckoutReturnGate confirms it (see below).
      window.location.assign(url);
    } catch (err) {
      // Never fall through to a fake "done" — a failed start is a real error.
      setStep("error");
      setErrMsg(err instanceof Error ? err.message : t("co.failed.body"));
    }
  };

  return (
    <Modal open={!!checkout} onClose={closeCheckout} label={t("co.label")}>
      {tier && (
        <div className="p-7 sm:p-9">
          <p className="text-[0.72rem] font-medium uppercase tracking-[0.2em] text-gold-deep">{t(founding ? "fo.label" : "co.secure")}</p>
          <h2 className="mt-2 font-display text-3xl text-ink">{tier.name}</h2>
          <p className="mt-1 text-sm text-ink-2">{t(`plan.${tier.id}`)}</p>

          <div className="mt-6 rounded-2xl border border-ink/10 bg-white/70 p-5">
            <div className="flex items-baseline justify-between">
              <span className="text-sm font-medium text-ink-2">{t("co.once")}</span>
              <span className="font-display text-3xl text-ink">{priceKnown ? formatPrice(charge, currency) : "…"}</span>
            </div>
            <p className="mt-1 text-xs text-ink-mute">
              {foundingApplies
                ? t("fo.then", { price: formatPrice(usual, currency), n: FOUNDING.seats, date: new Intl.DateTimeFormat(locale, { day: "numeric", month: "long", year: "numeric" }).format(new Date(`${FOUNDING.until}T12:00:00`)) })
                : t("co.noSub")}
            </p>
            <CurrencySelect value={currency} onChange={setCurrency} label={t("onboard.currency")} className="mt-3" />
            {db.plan !== "essential" && step === "review" && (
              <div className="mt-4 border-t border-dashed border-ink/10 pt-3 text-xs text-ink-2">
                {withParts(t("co.current"), { plan: <span className="font-medium text-ink">{PLANS[db.plan].name}</span> })}
              </div>
            )}
          </div>

          {step === "review" && founding && (
            <div className="mt-6 space-y-3">
              <button className={`${btn.ink} w-full`} onClick={() => void startPayment()}>{t("fo.tell")}</button>
              <p className="text-center text-[0.7rem] text-ink-mute">{t("fo.once")}</p>
            </div>
          )}

          {step === "listed" && (
            <div className="mt-6 rounded-2xl border border-sage/50 bg-sage-soft/50 p-5" role="status">
              <p className="text-[0.95rem] font-medium text-ink">{t("fo.done")}</p>
              <p className="mt-1.5 text-[0.85rem] leading-relaxed text-ink-2">
                {listedAs
                  ? t("fo.done.body", { email: listedAs, price: formatPrice(charge, currency), plan: tier.name })
                  : mode === "cloud"
                    ? t("fo.done.bodyNoEmail", { price: formatPrice(charge, currency), plan: tier.name })
                    : t("fo.demo")}
              </p>
              <button className={`${btn.outline} mt-4 w-full`} onClick={closeCheckout}>{t("fo.close")}</button>
            </div>
          )}

          {step === "review" && !founding && (
            <div className="mt-6 space-y-3">
              <button className={`${btn.ink} w-full`} onClick={() => void startPayment()} disabled={!priceKnown}>
                <Lock size={14} /> {t("co.pay", { price: priceKnown ? formatPrice(charge, currency) : "…" })}
              </button>
              <p className="text-center text-[0.7rem] text-ink-mute">
                {mode === "cloud"
                  ? t("co.via")
                  : t("co.demo")}
              </p>
              {/* the wording of any consent belongs to the reviewed terms, not to code:
                  this only points to them, opening a new tab so checkout isn't lost */}
              <p className="text-center text-[0.7rem] text-ink-mute">
                {withParts(t("co.read"), {
                  terms: <a href="/terms" target="_blank" rel="noreferrer" className="font-medium text-ink-2 underline underline-offset-2">{t("co.terms")}</a>,
                  refunds: <a href="/refunds" target="_blank" rel="noreferrer" className="font-medium text-ink-2 underline underline-offset-2">{t("co.refunds")}</a>,
                })}
              </p>
            </div>
          )}

          {step === "starting" && (
            <div className="mt-8 flex flex-col items-center gap-3 py-4 text-ink-2">
              <Loader2 size={26} className="animate-spin text-gold-deep" />
              <p className="text-sm font-medium">{founding ? t("fo.saving") : t("co.opening")}</p>
            </div>
          )}

          {step === "error" && (
            <div className="mt-6 rounded-2xl border border-blush-deep/40 bg-blush-soft/60 p-5">
              <p className="text-[0.88rem] font-medium text-blush-deep">{t("co.failed")}</p>
              <p className="mt-1.5 text-[0.8rem] leading-relaxed text-ink-2">{errMsg}</p>
              <div className="mt-4 flex gap-2">
                <button className={`${btn.ink} flex-1`} onClick={() => void startPayment()}>{t("co.again")}</button>
                <button className={`${btn.outline} flex-1`} onClick={closeCheckout}>{t("pl.cancel")}</button>
              </div>
            </div>
          )}
        </div>
      )}
    </Modal>
  );
}

/**
 * Handles the return from Stripe (`?checkout=success` / `?checkout=cancelled`).
 *
 * Stripe redirects to success_url the moment payment clears — often BEFORE the
 * webhook has been delivered and the entitlement written. So we don't trust a
 * single refetch: we poll the server entitlement with backoff for ~17s, showing
 * a calm "confirming…" state the whole time. We never optimistically set the
 * plan locally; the server value is the only source of truth.
 */
export function CheckoutReturnGate() {
  const { refreshEntitlement, toast, mode } = useApp();
  const { t } = useT();
  // the language arriving must not restart the wait for the payment below
  const tr = useRef(t);
  tr.current = t;
  const [phase, setPhase] = useState<"idle" | "confirming" | "success" | "waiting">("idle");
  const startedRef = useRef(false);
  const timerRef = useRef<number | undefined>(undefined);

  const readParam = (): string | null => new URLSearchParams(window.location.search).get("checkout");

  const stripParam = () => {
    const q = new URLSearchParams(window.location.search);
    if (!q.has("checkout")) return;
    q.delete("checkout");
    const rest = q.toString();
    window.history.replaceState(window.history.state, "", `${window.location.pathname}${rest ? "?" + rest : ""}`);
  };

  useEffect(() => {
    if (mode !== "cloud") return;
    const param = readParam();
    if (param === "cancelled") {
      stripParam();
      toast(tr.current("co.cancelled"), tr.current("co.cancelled.body"), "info");
      return;
    }
    if (param !== "success" || startedRef.current) return;
    startedRef.current = true;
    setPhase("confirming");

    // If we don't know what was bought (stale param), any purchase counts.
    const pendingTier = sessionStorage.getItem(PENDING_TIER_KEY) as Plan | null;
    const delays = [800, 1600, 3200, 4800, 6400]; // ~16.8s total
    let attempt = 0;
    let cancelled = false;

    const tryOnce = async () => {
      if (cancelled) return;
      const plan = await refreshEntitlement().catch(() => null);
      if (!cancelled && purchaseArrived(plan, pendingTier)) {
        sessionStorage.removeItem(PENDING_TIER_KEY);
        stripParam();
        track("purchase", { plan });
        setPhase("success");
        timerRef.current = window.setTimeout(() => setPhase("idle"), 2400);
        return;
      }
      attempt++;
      if (!cancelled && attempt < delays.length) {
        timerRef.current = window.setTimeout(() => void tryOnce(), delays[attempt]);
      } else if (!cancelled) {
        // Honest fallback — don't show a bare wrong plan.
        sessionStorage.removeItem(PENDING_TIER_KEY);
        stripParam();
        setPhase("waiting");
      }
    };
    void tryOnce();

    return () => {
      cancelled = true;
      if (timerRef.current) window.clearTimeout(timerRef.current);
    };
  }, [mode, refreshEntitlement, toast]);

  const recheck = async () => {
    setPhase("confirming");
    const plan = await refreshEntitlement().catch(() => null);
    if (purchaseArrived(plan, null)) setPhase("success");
    else setPhase("waiting");
    timerRef.current = window.setTimeout(() => setPhase("idle"), 2400);
  };

  if (phase === "idle") return null;

  return createPortal(
    <motion.div
      className="fixed inset-0 z-[90] flex items-center justify-center bg-ink/60 px-6 backdrop-blur-md"
      initial={{ opacity: 0 }} animate={{ opacity: 1 }}
      role="dialog" aria-modal="true" aria-label={t("co.status")}
    >
      <div className="w-full max-w-md rounded-[1.6rem] bg-cream p-8 text-center shadow-glass">
        {phase === "confirming" && (
          <>
            <Loader2 size={30} className="mx-auto animate-spin text-gold-deep" />
            <h2 className="mt-4 font-display text-2xl text-ink">{t("co.confirming")}</h2>
            <p className="mt-2 text-sm leading-relaxed text-ink-2">
              {t("co.confirming.body")}
            </p>
          </>
        )}
        {phase === "success" && (
          <>
            <motion.span
              initial={{ scale: 0.4, opacity: 0 }} animate={{ scale: 1, opacity: 1 }}
              transition={{ type: "spring", stiffness: 300, damping: 18 }}
              className="mx-auto flex h-14 w-14 items-center justify-center rounded-full bg-sage-soft text-sage-deep"
            >
              <Check size={26} strokeWidth={3} />
            </motion.span>
            <h2 className="mt-4 font-display text-2xl text-ink">{t("co.done")}</h2>
            <p className="mt-2 text-sm text-ink-2">{t("co.done.body")}</p>
          </>
        )}
        {phase === "waiting" && (
          <>
            <RefreshCw size={28} className="mx-auto text-gold-deep" />
            <h2 className="mt-4 font-display text-2xl text-ink">{t("co.almost")}</h2>
            <p className="mt-2 text-sm leading-relaxed text-ink-2">
              {t("co.almost.body")}
            </p>
            <button onClick={() => void recheck()} className={`${btn.ink} mt-5 w-full`}>
              {t("co.check")}
            </button>
          </>
        )}
      </div>
    </motion.div>,
    document.body,
  );
}

/* ------------------------------ first-run onboarding ------------------------------ */

/** New real accounts start empty — this creates the wedding behind a calm three-field form. */
export function OnboardingModal() {
  const { needsOnboarding, completeOnboarding } = useApp();
  const reduced = usePrefersReducedMotion();
  const [names, setNames] = useState("");
  const [date, setDate] = useState("");

  // "begin your plan" already asked for the names and the day: start from them
  useEffect(() => {
    if (!needsOnboarding) return;
    let alive = true;
    authApi.signupWedding().then((w) => {
      if (!alive || !w.partner_a) return;
      setNames((n) => n || (w.partner_b ? `${w.partner_a} & ${w.partner_b}` : w.partner_a));
      setDate((d) => d || w.wedding_date);
    }).catch(() => { /* nothing stored: they type it here */ });
    return () => { alive = false; };
  }, [needsOnboarding]);
  const [venue, setVenue] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // start from the browser's language when we translate it, otherwise English
  const initialLocale = spoken(browserLocale());
  const [locale, setLocale] = useState<Locale>(initialLocale);
  const [currency, setCurrency] = useState<string>(() => LOCALES.find((l) => l.id === initialLocale)?.currency ?? "USD");

  // this component renders the provider, so it reads the chosen language itself
  const say = (key: string) => translate(locale, key);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    if (names.trim().length < 3) { setError(say("ob.needNames")); return; }
    if (!date) { setError(say("ob.needDate")); return; }
    if (!venue.trim()) { setError(say("ob.needVenue")); return; }
    const [partnerA, second] = splitNames(names, locale);
    const partnerB = second || say("ob.partner");
    setBusy(true);
    try {
      await completeOnboarding({
        partnerA,
        partnerB,
        names: `${partnerA} & ${partnerB}`,
        date: new Date(`${date}T12:00:00`).toISOString(),
        venue: venue.trim(),
        locale,
        currency,
      });
    } catch (err) {
      setError((err as Error).message || say("ob.failed"));
    } finally {
      setBusy(false);
    }
  };

  return (
    <I18nProvider locale={locale}>
      {needsOnboarding && (
        <OnboardingForm
          names={names} setNames={setNames}
          date={date} setDate={setDate}
          venue={venue} setVenue={setVenue}
          locale={locale}
          onLocale={(l) => { setLocale(l); setCurrency(LOCALES.find((x) => x.id === l)?.currency ?? currency); }}
          currency={currency} setCurrency={setCurrency}
          busy={busy} error={error} submit={submit} reduced={reduced}
        />
      )}
    </I18nProvider>
  );
}

function OnboardingForm({
  names, setNames, date, setDate, venue, setVenue, locale, onLocale, currency, setCurrency, busy, error, submit, reduced,
}: {
  names: string; setNames: (v: string) => void;
  date: string; setDate: (v: string) => void;
  venue: string; setVenue: (v: string) => void;
  locale: Locale; onLocale: (l: Locale) => void;
  currency: string; setCurrency: (v: string) => void;
  busy: boolean; error: string | null;
  submit: (e: React.FormEvent) => Promise<void>;
  reduced: boolean;
}) {
  const { t } = useT();

  // live preview of how the plan will speak in this locale + currency
  const sampleDate = useMemo(() => {
    try {
      return new Intl.DateTimeFormat(locale, { weekday: "long", month: "long", day: "numeric", year: "numeric" })
        .format(date ? new Date(`${date}T12:00:00`) : new Date(Date.now() + 292 * 864e5));
    } catch { return ""; }
  }, [locale, date]);
  const sampleMoney = useMemo(() => {
    try {
      return new Intl.NumberFormat(locale, { style: "currency", currency: /^[A-Za-z]{3}$/.test(currency) ? currency.toUpperCase() : "USD", maximumFractionDigits: 0 }).format(4800);
    } catch { return ""; }
  }, [locale, currency]);

  return createPortal(
    <AnimatePresence>
      <motion.div
        className="fixed inset-0 z-[85] flex items-center justify-center overflow-y-auto p-5"
        initial={{ opacity: 0 }} animate={{ opacity: 1 }}
        role="dialog" aria-modal="true" aria-label={t("ob.label")}
      >
        <div className="absolute inset-0 bg-ink/55 backdrop-blur-sm" aria-hidden="true" />
        <motion.div
          initial={reduced ? false : { y: 40, opacity: 0, scale: 0.97 }}
          animate={{ y: 0, opacity: 1, scale: 1 }}
          transition={{ type: "spring", stiffness: 280, damping: 26 }}
          className="relative my-auto w-full max-w-md overflow-hidden rounded-[1.8rem] bg-cream shadow-glass"
        >
          <div className="relative overflow-hidden bg-ink px-8 py-8 text-cream">
            <div className="pointer-events-none absolute -left-14 -top-16 h-48 w-48 rounded-full bg-blush/25 blur-3xl" aria-hidden="true" />
            <div className="pointer-events-none absolute -bottom-20 -right-8 h-52 w-52 rounded-full bg-lav/20 blur-3xl" aria-hidden="true" />
            {[20, 55, 82].map((left, i) => (
              <span key={left} className="inv-petal" style={{ left: `${left}%`, animationDuration: `${11 + i * 2}s`, animationDelay: `${i * 1.6}s` }} aria-hidden="true" />
            ))}
            <p className="relative text-[0.62rem] font-medium uppercase tracking-[0.3em] text-gold">{t("onboard.welcome")}</p>
            <h2 className="relative mt-3 font-display text-[2rem] leading-tight">
              {t("onboard.title")}
            </h2>
            <p className="relative mt-2 text-[0.84rem] font-medium text-cream/60">
              {t("onboard.subtitle")}
            </p>
          </div>

          <form onSubmit={submit} className="space-y-4 p-8">
            <Field label={t("onboard.names")}>
              <input className={inputCls} value={names} onChange={(e) => setNames(e.target.value)} placeholder="Maya & Theo" autoFocus />
            </Field>
            <div className="grid grid-cols-2 gap-3">
              <Field label={t("onboard.date")}>
                <input type="date" className={inputCls} value={date} onChange={(e) => setDate(e.target.value)} min={new Date().toISOString().slice(0, 10)} />
              </Field>
              <Field label={t("onboard.locale")}>
                <select className={`${inputCls} cursor-pointer`} value={locale} onChange={(e) => onLocale(e.target.value as Locale)} aria-label={t("onboard.locale")}>
                  {LOCALES.map((l) => <option key={l.id} value={l.id}>{l.label}</option>)}
                </select>
              </Field>
            </div>
            <Field label={t("onboard.venue")}>
              <input className={inputCls} value={venue} onChange={(e) => setVenue(e.target.value)} placeholder="The Glasshouse, New York" />
            </Field>
            <Field label={t("onboard.currency")}>
              <div className="flex gap-3">
                <select className={`${inputCls} w-32 cursor-pointer`} value={currency} onChange={(e) => setCurrency(e.target.value)} aria-label={t("onboard.currency")}>
                  {[...new Set(LOCALES.map((l) => l.currency))].map((c) => <option key={c} value={c}>{c}</option>)}
                </select>
                {(sampleDate || sampleMoney) && (
                  <p className="flex min-w-0 flex-1 flex-col justify-center text-[0.72rem] font-medium text-ink-mute" aria-live="polite">
                    {sampleDate && <span className="truncate">{sampleDate}</span>}
                    {sampleMoney && <span>{sampleMoney} · {t("onboard.currency")}</span>}
                  </p>
                )}
              </div>
            </Field>
            {error && (
              <p className="rounded-xl border border-blush-deep/40 bg-blush-soft/70 px-4 py-3 text-[0.82rem] font-medium text-blush-deep" role="alert">
                {error}
              </p>
            )}
            <button type="submit" disabled={busy} className="btn3d btn3d-gold w-full rounded-2xl py-4 text-[0.95rem] font-medium disabled:pointer-events-none disabled:opacity-60 cursor-pointer">
              {busy ? <Loader2 size={17} className="mx-auto animate-spin" /> : `${t("onboard.submit")} →`}
            </button>
            <p className="text-center text-[0.68rem] font-medium text-ink-mute">
              {t("onboard.essential")}
            </p>
          </form>
        </motion.div>
      </motion.div>
    </AnimatePresence>,
    document.body,
  );
}

/* ------------------------------ feature icons (custom, animated) ------------------------------ */

/* ------------------------------ live design frame ------------------------------ */

/**
 * Shows a self-contained HTML invitation inside a fully sandboxed iframe: no
 * scripts, forms or popups. A page a couple uploaded is strangers' code shown
 * to their guests under our address, so it is displayed, never run. (New HTML
 * uploads ended in November 2026; own designs are images now.)
 * In thumbnail mode it's downscaled and non-interactive (live gallery previews);
 * otherwise it's shown full size.
 */
export function DesignFrame({
  html, title, className = "", interactive = true, thumbWidth = 144, thumbHeight = 180,
}: {
  html: string;
  title: string;
  className?: string;
  interactive?: boolean;
  thumbWidth?: number;
  thumbHeight?: number;
}) {
  if (interactive) {
    return (
      <iframe
        title={title}
        srcDoc={html}
        sandbox=""
        loading="lazy"
        className={`w-full border-0 ${className}`}
      />
    );
  }
  const scale = thumbWidth / 800;
  return (
    <div className="pointer-events-none relative overflow-hidden" style={{ width: "100%", height: thumbHeight }} aria-hidden="true">
      <iframe
        title={title}
        srcDoc={html}
        sandbox=""
        loading="lazy"
        tabIndex={-1}
        className="absolute left-0 top-0 origin-top-left border-0"
        style={{ width: 800, height: Math.round(thumbHeight / scale), transform: `scale(${scale})` }}
      />
    </div>
  );
}

/* ------------------------------ resilient image ------------------------------ */

/** <img> that degrades to a quiet branded placeholder if the asset fails to load. */
export function SafeImg({ src, alt, className = "" }: { src: string; alt: string; className?: string }) {
  const [failed, setFailed] = useState(false);
  if (failed) {
    return (
      <div
        role="img" aria-label={alt}
        className={`flex items-center justify-center bg-gradient-to-br from-blush-soft via-cream to-lav-soft ${className}`}
      >
        <svg width="30" height="30" viewBox="0 0 48 48" fill="none" aria-hidden="true">
          <path d="M24 38S10 29 6.5 21.5C4.2 16.4 7.8 11 13.2 11c3.5 0 6.4 2.1 10.8 6.1 4.4-4 7.3-6.1 10.8-6.1 5.4 0 9 5.4 6.7 10.5C38 29 24 38 24 38z" stroke="#c9a86a" strokeWidth="1.6" />
          <path d="M14 25c3 4 7 7 10 8.6M34 25c-3 4-7 7-10 8.6" stroke="#b8964f" strokeWidth="1.2" strokeLinecap="round" />
        </svg>
      </div>
    );
  }
  return <img src={localPhoto(src)} alt={alt} className={className} loading="lazy" onError={() => setFailed(true)} />;
}

/* ------------------------------ misc ------------------------------ */

export function Stars({ n = 5, className = "" }: { n?: number; className?: string }) {
  return (
    <span className={`inline-flex gap-0.5 ${className}`} aria-label={`${n} out of 5 stars`}>
      {Array.from({ length: n }).map((_, i) => (
        <svg key={i} width="11" height="11" viewBox="0 0 24 24" fill="#c9a86a" aria-hidden="true">
          <path d="M12 2.5l2.9 6.2 6.6.8-4.9 4.6 1.3 6.6L12 17.4l-5.9 3.3 1.3-6.6-4.9-4.6 6.6-.8z" />
        </svg>
      ))}
    </span>
  );
}

/* ------------------------------ top-level error boundary ------------------------------ */

interface BoundaryProps { children: React.ReactNode }
interface BoundaryState { error: Error | null }

/**
 * The last line of defence around the whole router. A render crash anywhere
 * outside the 3D hero lands here instead of blanking the document.
 * Nothing is swallowed: componentDidCatch forwards to the reporting layer
 * (Sentry when configured, /api/report otherwise) with the component stack.
 */
export class ErrorBoundary extends React.Component<BoundaryProps, BoundaryState> {
  state: BoundaryState = { error: null };

  static getDerivedStateFromError(error: Error): BoundaryState {
    return { error };
  }

  componentDidCatch(error: Error, info: React.ErrorInfo) {
    captureError(error, { scope: "root-boundary", componentStack: info.componentStack?.slice(0, 2000) ?? null });
  }

  render() {
    if (!this.state.error) return this.props.children;
    // outside every other provider: the browser's language (English until a language has loaded)
    const lang = browserLocale();
    const t = (key: string, vars?: Record<string, string>) => translate(lang, key, vars);
    return (
      <div role="alert" lang={spoken(lang)} className="relative flex min-h-[100svh] items-center justify-center overflow-hidden px-6 py-16">
        {/* ambient accents — the page stays alive even when the app isn't */}
        <div className="pointer-events-none absolute -left-24 top-[-8rem] h-[24rem] w-[24rem] rounded-full bg-blush/25 blur-3xl" aria-hidden="true" />
        <div className="pointer-events-none absolute -right-20 bottom-[-6rem] h-[22rem] w-[22rem] rounded-full bg-lav/25 blur-3xl" aria-hidden="true" />
        <svg className="anim-spin-slow pointer-events-none absolute right-[12%] top-[14%] h-24 w-24 text-gold/35" viewBox="0 0 100 100" fill="none" aria-hidden="true">
          <circle cx="50" cy="50" r="40" stroke="currentColor" strokeWidth="1.5" strokeDasharray="4 10" />
        </svg>
        {[18, 52, 81].map((left, i) => (
          <span key={left} className="inv-petal" style={{ left: `${left}%`, animationDuration: `${12 + i * 3}s`, animationDelay: `${i * 2.4}s` }} aria-hidden="true" />
        ))}

        <div className="relative w-full max-w-lg text-center">
          <p className="text-[0.66rem] font-medium uppercase tracking-[0.3em] text-gold-deep">{t("er.kicker")}</p>
          <h1 className="mt-4 font-display text-4xl leading-[1.08] tracking-tight text-ink sm:text-5xl">
            {t("er.a")}
            <span className="mt-1 block italic text-blush-deep">{t("er.b")}</span>
          </h1>
          <div className="gold-hairline mx-auto my-6 w-40" />
          <p className="mx-auto max-w-md text-[0.95rem] leading-relaxed text-ink-2">
            {t("er.body")}
          </p>

          <div className="mt-9 flex flex-wrap items-center justify-center gap-4">
            <button
              onClick={() => window.location.reload()}
              className="inline-flex items-center gap-2.5 rounded-full bg-ink px-8 py-4 text-[0.92rem] font-medium text-cream shadow-lift transition-all duration-300 hover:bg-ink/85 hover:shadow-glass active:scale-[0.97] cursor-pointer"
            >
              <RefreshCw size={16} /> {t("er.reload")}
            </button>
            <a
              href="/"
              onClick={() => { this.setState({ error: null }); }}
              className="group inline-flex items-center gap-2 rounded-full border border-ink/20 bg-white/50 px-7 py-4 text-[0.92rem] font-medium text-ink transition-all duration-300 hover:border-ink/45 hover:bg-white/80"
            >
              {t("er.home")}
              <ArrowRight size={15} className="transition-transform duration-300 group-hover:translate-x-1" />
            </a>
          </div>

          <p className="mt-8 text-[0.7rem] font-medium text-ink-mute">
            {withParts(t("er.write"), { email: <a href={`mailto:${SUPPORT_EMAIL}`} className="text-gold-deep underline underline-offset-2">{SUPPORT_EMAIL}</a> })}
          </p>
        </div>
      </div>
    );
  }
}

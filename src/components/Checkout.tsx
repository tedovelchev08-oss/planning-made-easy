/**
 * The upgrade window, checkout and the return from Stripe. Loaded only when
 * one of them opens (App.tsx), so the first page never carries them.
 */
import { useEffect, useRef, useState } from "react";
import { motion } from "framer-motion";
import { createPortal } from "react-dom";
import { Check, Loader2, Lock, RefreshCw, Sparkles } from "lucide-react";
import { TIERS, Plan, planRank } from "../lib/data";
import { FEATURES, FOUNDING, PLANS, PLAN_ORDER, FREE_GUEST_LIMIT, formatPrice, foundingBeforeDeadline, foundingListOpen, foundingPrice, upgradePrice, type FoundingOffer } from "../lib/plans";
import { useCurrency } from "../lib/currency";
import { purchaseArrived } from "../lib/checkout";
import { useApp } from "../lib/store";
import { createCheckoutSession, foundingOffer, joinFoundingList } from "../lib/api";
import { errorText, useT, withParts } from "../lib/i18n";
import { track } from "../lib/report";
import { CurrencySelect, Modal, btn } from "./ui";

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
        setErrMsg(errorText(err, t, t("co.failed.body")));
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
      setErrMsg(errorText(err, t, t("co.failed.body")));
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

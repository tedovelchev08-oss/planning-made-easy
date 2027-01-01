import React, { useEffect, useRef, useState } from "react";
import { AnimatePresence, m } from "framer-motion";
import { createPortal } from "react-dom";
import { ArrowRight, Check, Lock, RefreshCw, X } from "lucide-react";
import { Plan } from "../lib/data";
import { PLANS, CURRENCIES, CURRENCY_ORDER, type Currency } from "../lib/plans";
import { useToasts } from "../lib/store";
import { browserLocale, spoken, translate, useT, withParts } from "../lib/i18n";
import { captureError } from "../lib/report";
import { SUPPORT_EMAIL } from "../lib/links";
import { localPhoto } from "../lib/images";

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
  ink: `${btnBase} rounded-full bg-act text-cream hover:bg-act/85 hover:shadow-lift px-6 py-3`,
  gold: `${btnBase} rounded-full bg-gold text-onyx hover:brightness-105 hover:shadow-lift px-6 py-3`,
  blush: `${btnBase} rounded-full bg-blush-deep text-lit hover:brightness-105 px-6 py-3`,
  outline: `${btnBase} rounded-full border border-ink/20 text-ink hover:border-ink/50 hover:bg-lit/60 px-6 py-3`,
  outlineLight: `${btnBase} rounded-full border border-cream/40 text-cream hover:bg-cream/10 px-6 py-3`,
  ghost: `${btnBase} rounded-full px-4 py-2 text-ink-2 hover:text-ink hover:bg-ink/5`,
  sm: `${btnBase} rounded-full px-4 py-2 text-sm`,
};

/* ------------------------------ inputs ------------------------------ */

export const inputCls =
  "w-full rounded-[2px] border border-tint/16 bg-field px-3.5 py-2.5 text-[15px] text-[var(--pl-ink)] placeholder:text-tint/42 caret-bronze hover:border-tint/30 focus:border-bronze focus:outline-none focus:ring-1 focus:ring-bronze transition";

export const selectCls =
  "rounded-[2px] border border-tint/16 bg-field px-3 py-2.5 text-[14px] text-[var(--pl-ink)] hover:border-tint/30 focus:border-bronze focus:outline-none focus:ring-1 focus:ring-bronze transition cursor-pointer";

export function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <label className="block">
      <span className="mb-1.5 block text-[13px] text-tint/70">{label}</span>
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
  open, onClose, children, wide = false, label, onEnter, unsaved = false, guard = false,
}: {
  open: boolean; onClose: () => void; children: React.ReactNode; wide?: boolean; label: string;
  /** Enter in a one-line field saves the form */
  onEnter?: () => void;
  /** ask before closing by Esc, the X or a tap beside it: `guard` once something was typed, `unsaved` whenever it's true */
  guard?: boolean;
  unsaved?: boolean;
}) {
  const typed = useRef(false);
  const [asking, setAsking] = useState(false);
  const leave = () => {
    if (asking) setAsking(false);
    else if (unsaved || (guard && typed.current)) setAsking(true);
    else onClose();
  };
  const leaveRef = useRef(leave);
  leaveRef.current = leave;
  useEffect(() => { typed.current = false; setAsking(false); }, [open]);
  const dlgRef = useRef<HTMLDivElement>(null);
  /** what had the focus before: read as it opens, since a field inside may take it at once */
  const trigger = useRef<HTMLElement | null>(null);
  const wasOpen = useRef(false);
  if (open !== wasOpen.current) {
    if (open) trigger.current = document.activeElement as HTMLElement | null;
    wasOpen.current = open;
  }
  const { t } = useT();

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && leaveRef.current();
    document.addEventListener("keydown", onKey);
    const prev = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => { document.removeEventListener("keydown", onKey); document.body.style.overflow = prev; };
  }, [open]);

  // move focus into the dialog on open, restore it to the trigger on close
  useEffect(() => {
    if (!open) return;
    // a field that asked for the focus keeps it, so you can type straight away
    const timer = window.setTimeout(() => {
      if (!dlgRef.current?.contains(document.activeElement)) dlgRef.current?.focus();
    }, 40);
    return () => { window.clearTimeout(timer); trigger.current?.focus?.(); };
  }, [open]);

  // A closing layer stops taking clicks the moment its exit starts. The
  // sign-in modal once finished fading out without ever unmounting, leaving an
  // invisible full-screen overlay that swallowed every click on the page.
  // pointer-events is not animatable, so framer applies it instantly.
  return createPortal(
    <AnimatePresence>
      {open && (
        <m.div
          className="fixed inset-0 z-[80] flex items-end sm:items-center justify-center p-0 sm:p-6"
          initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0, pointerEvents: "none" }}
        >
          <button aria-label={t("ui.closeDialog")} className="absolute inset-0 bg-onyx/45 backdrop-blur-[3px] cursor-default" onClick={leave} />
          <m.div
            ref={dlgRef} tabIndex={-1} data-window=""
            onInputCapture={() => { typed.current = true; }}
            role="dialog" aria-modal="true" aria-label={label}
            onKeyDown={(e) => {
              const el = e.target as HTMLInputElement;
              if (e.key !== "Enter" || !onEnter || e.nativeEvent.isComposing || el.tagName !== "INPUT" || ["checkbox", "radio", "range", "file"].includes(el.type)) return;
              e.preventDefault();
              onEnter();
            }}
            initial={{ y: 46, opacity: 0, scale: 0.98 }}
            animate={{ y: 0, opacity: 1, scale: 1 }}
            exit={{ y: 30, opacity: 0, scale: 0.98 }}
            transition={{ type: "spring", stiffness: 320, damping: 30 }}
            className={`relative w-full ${wide ? "sm:max-w-3xl" : "sm:max-w-lg"} max-h-[92vh] overflow-y-auto rounded-t-[10px] sm:rounded-[3px] bg-[var(--pl-card)] shadow-[0_40px_80px_-30px_rgb(0_0_0/.55)]`}
          >
            <button
              onClick={leave} aria-label={t("ui.close")}
              className="absolute right-3 top-3 z-10 flex h-10 w-10 items-center justify-center rounded-full text-ink-2 transition hover:bg-ink/5 hover:text-ink cursor-pointer"
            >
              <X size={18} strokeWidth={1.6} />
            </button>
            {children}
            {asking && (
              <div role="alertdialog" aria-label={t("ui.unsaved")} className="sticky bottom-0 z-20 border-t border-[var(--pl-line)] bg-[var(--pl-card)] px-7 py-5 shadow-[0_-18px_40px_-20px_rgb(0_0_0/.5)] sm:px-8">
                <p className="text-[15px] text-ink">{t("ui.unsaved")}</p>
                <p className="mt-0.5 text-[13.5px] text-ink-2">{t("ui.unsaved.body")}</p>
                <div className="mt-4 flex flex-wrap gap-2.5">
                  <button type="button" autoFocus onClick={() => setAsking(false)} className="inline-flex h-11 items-center rounded-[2px] bg-act px-5 text-[14px] text-on-act transition hover:bg-act-2 cursor-pointer">{t("ui.unsaved.keep")}</button>
                  <button type="button" onClick={onClose} className="inline-flex h-11 items-center rounded-[2px] px-3 text-[14px] text-no underline underline-offset-4 cursor-pointer">{t("ui.unsaved.leave")}</button>
                </div>
              </div>
            )}
          </m.div>
        </m.div>
      )}
    </AnimatePresence>,
    document.body,
  );
}

/* ------------------------------ reveal ------------------------------ */

export function Reveal({ children, delay = 0, y = 30, className = "" }: { children: React.ReactNode; delay?: number; y?: number; className?: string }) {
  return (
    <m.div
      className={className}
      initial={{ opacity: 0, y }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "-60px" }}
      transition={{ duration: 0.8, delay, ease: [0.22, 1, 0.36, 1] }}
    >
      {children}
    </m.div>
  );
}

/* ------------------------------ empty state ------------------------------ */

export function EmptyState({ title, body, action }: { title: string; body: string; action?: React.ReactNode }) {
  return (
    <div className="flex flex-col items-center justify-center rounded-[3px] border border-dashed border-ink/20 px-8 py-16 text-center">
      {/* the two rings, linked */}
      <svg width="56" height="34" viewBox="0 0 56 34" fill="none" aria-hidden="true" className="mb-5">
        <circle cx="21" cy="17" r="13" stroke="#c9a86a" strokeWidth="1.6" />
        <circle cx="35" cy="17" r="13" stroke="var(--color-bronze)" strokeWidth="1.6" />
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
    <div className="pointer-events-none fixed inset-x-4 bottom-24 z-[95] ml-auto lg:inset-x-auto lg:bottom-5 lg:right-5 flex w-[min(92vw,360px)] flex-col gap-2.5" aria-live="polite">
      <AnimatePresence>
        {toasts.map((t) => (
          <m.div
            key={t.id}
            initial={{ opacity: 0, y: 24, scale: 0.96 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, x: 40 }}
            transition={{ type: "spring", stiffness: 380, damping: 30 }}
            className="pointer-events-auto flex items-start gap-3 rounded-2xl border tf-keep border-white/60 bg-ink/95 px-4 py-3.5 text-cream shadow-glass backdrop-blur"
          >
            <span className={`mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full ${t.tone === "success" ? "bg-sage text-onyx" : t.tone === "warn" ? "bg-blush text-onyx" : "bg-lav text-onyx"}`}>
              <Check size={12} strokeWidth={3} />
            </span>
            <div className="min-w-0 flex-1">
              <p className="text-sm font-medium">{t.title}</p>
              {t.desc && <p className="mt-0.5 text-xs text-cream/70">{t.desc}</p>}
            </div>
            {t.action && (
              <button onClick={() => { t.action!.run(); dismissToast(t.id); }} className="-my-1.5 shrink-0 rounded-full px-2.5 py-1.5 text-sm font-medium text-[#e3cfa5] underline underline-offset-4 transition hover:text-cream cursor-pointer">
                {t.action.label}
              </button>
            )}
            <button onClick={() => dismissToast(t.id)} aria-label={tr("ui.dismiss")} className="text-cream/50 transition hover:text-cream cursor-pointer">
              <X size={14} />
            </button>
          </m.div>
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
    <span className="inline-flex items-center gap-1 whitespace-nowrap text-[12.5px] text-bronze">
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
          tone === "dark" ? "border-cream/25 bg-transparent text-cream" : "border-ink/15 bg-lit/80 text-ink"
        }`}
      >
        {CURRENCY_ORDER.map((c) => <option key={c} value={c}>{CURRENCIES[c].label}</option>)}
      </select>
    </label>
  );
}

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
              className="inline-flex items-center gap-2.5 rounded-full bg-act px-8 py-4 text-[0.92rem] font-medium text-cream shadow-lift transition-all duration-300 hover:bg-act/85 hover:shadow-glass active:scale-[0.97] cursor-pointer"
            >
              <RefreshCw size={16} /> {t("er.reload")}
            </button>
            <a
              href="/"
              onClick={() => { this.setState({ error: null }); }}
              className="group inline-flex items-center gap-2 rounded-full border border-ink/20 bg-lit/50 px-7 py-4 text-[0.92rem] font-medium text-ink transition-all duration-300 hover:border-ink/45 hover:bg-lit/80"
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

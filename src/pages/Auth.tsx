import React, { useMemo, useRef, useState } from "react";
import { Link, Navigate, useLocation, useNavigate, useSearchParams } from "react-router-dom";
import { useApp } from "../lib/store";
import { authApi, joinFoundingList } from "../lib/api";
import { FOUNDING, PLANS, formatPrice } from "../lib/plans";
import { useCurrency } from "../lib/currency";
import { Turnstile, turnstileSiteKey, type TurnstileHandle } from "../components/Turnstile";
import { WeddingDayPicker, daysAway, daysFromToday, fromIso, spell } from "./WeddingDayPicker";
import { errorText, spoken, translate, useT, withParts } from "../lib/i18n";
import "./auth.css";
import { track } from "../lib/report";

/**
 * Sign in, begin your plan, and the two password pages. Black silk with the
 * two rings; the form on a beige card. On a laptop the left half carries the
 * couple's names as they type them, and where most couples start; on a phone
 * there is only the form.
 */

/* ------------------------------ words ------------------------------ */

type Say = (key: string, vars?: Record<string, string | number>) => string;

/** Supabase's refusals (always in English), in words a couple can act on */
const REFUSALS: [RegExp, string][] = [
  [/captcha/i, "au.e.captcha"],
  [/invalid login credentials/i, "au.e.wrong"],
  [/already registered|already been registered/i, "au.e.exists"],
  [/email not confirmed/i, "au.e.confirm"],
  [/should be different/i, "au.e.same"],
  [/rate limit|you can only request this after/i, "au.e.wait"],
  [/failed to fetch|load failed|networkerror/i, "au.e.offline"],
];
export function authMessage(message: string, t: Say = (k, v) => translate("en-US", k, v)): string {
  const known = REFUSALS.find(([said]) => said.test(message));
  return known ? t(known[1]) : message;
}

/** where couples usually start, by how many months away the day is; the steps are the new plan's own (starterTasks.ts) */
const FIRST_STEPS: [months: number, steps: string[]][] = [
  [12, ["st.budget", "st.guests", "st.venues"]],
  [9, ["st.venue", "st.photo", "st.tasting"]],
  [6, ["st.save", "st.hair", "st.hotels"]],
  [3, ["st.invites", "st.rings", "st.music"]],
  [0, ["st.chase", "st.fitting", "st.vows"]],
];
/** the day, from yyyy-mm-dd with or without a time */
const dayOf = (iso: string) => fromIso(iso.slice(0, 10));

/**
 * The couple whose plan this browser still holds. Signing out deletes that
 * copy, so this only finds someone whose session ran out on its own; with
 * more than one plan on the device it says nothing.
 */
export function rememberedCouple(): { partnerA: string; partnerB: string; date: string } | null {
  try {
    const keys = Object.keys(localStorage).filter((k) => k.startsWith("luma.cache."));
    if (keys.length !== 1) return null;
    const w = JSON.parse(localStorage.getItem(keys[0]) ?? "null")?.wedding;
    if (!w || typeof w.partnerA !== "string" || !w.partnerA.trim()) return null;
    return { partnerA: w.partnerA.trim(), partnerB: typeof w.partnerB === "string" ? w.partnerB.trim() : "", date: typeof w.date === "string" ? w.date : "" };
  } catch { return null; }
}

/* ------------------------------ the human check ------------------------------ */

/**
 * Cloudflare's check, only where there's a real account to protect. It stays
 * invisible unless Cloudflare needs the person to tick a box. Tokens are
 * single-use, so every attempt asks for a fresh one.
 */
function useHumanCheck(wanted: boolean) {
  const { mode } = useApp();
  const { t: say } = useT();
  const needed = wanted && mode === "cloud" && !!turnstileSiteKey();
  const widget = useRef<TurnstileHandle>(null);
  const token = useRef<string | null>(null);
  const waiting = useRef<((t: string | null) => void)[]>([]);
  const [unavailable, setUnavailable] = useState(false);
  const [checking, setChecking] = useState(false);

  const onToken = (t: string | null) => {
    token.current = t;
    if (t) waiting.current.splice(0).forEach((resolve) => resolve(t));
  };
  const take = async (): Promise<string | undefined> => {
    if (!needed || unavailable) return undefined;
    if (token.current) return token.current;
    setChecking(true);
    const t = await new Promise<string | null>((resolve) => {
      waiting.current.push(resolve);
      window.setTimeout(() => resolve(null), 10000);
    });
    setChecking(false);
    if (!t) throw new Error(say("au.e.slow"));
    return t;
  };
  const element = needed ? (
    <div className="tf-auth-check">
      <Turnstile ref={widget} action="auth" appearance="interaction-only" onToken={onToken} onUnavailable={() => setUnavailable(true)} />
      {unavailable && <p className="tf-auth-fine">{say("au.e.blocked")}</p>}
    </div>
  ) : null;
  return { take, reset: () => widget.current?.reset(), element, checking };
}

/**
 * One attempt: busy while it runs, its error in words, a fresh check after.
 * Choosing a new password needs no check: the emailed link already signed them in.
 */
function useAttempt({ human = true } = {}) {
  const check = useHumanCheck(human);
  const { t } = useT();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const run = async (action: (token: string | undefined) => Promise<void>) => {
    setError(null);
    setBusy(true);
    try {
      await action(await check.take());
    } catch (err) {
      // our own functions name their refusal (founding list); Supabase's are recognised by their words
      const said = errorText(err, t, "");
      setError((err as { code?: unknown }).code && said !== (err as Error).message ? said : authMessage((err as Error).message, t) || t("au.e.other"));
    } finally {
      setBusy(false);
      check.reset();
    }
  };
  return { run, busy, error, setError, check };
}

/* ------------------------------ pieces ------------------------------ */

function Stage({ aside, children, label }: { aside?: React.ReactNode; children: React.ReactNode; label: string }) {
  const { t, locale } = useT();
  return (
    <div className="tf-auth" lang={spoken(locale)}>
      <div className="tf-auth-silk" aria-hidden="true"><div className="tf-auth-light" /><div className="tf-auth-glint" /></div>
      <header className="tf-auth-top">
        <Link to="/" aria-label={t("au.homeLabel")}><img src="/brand/twofold-wordmark-on-dark.svg" alt="Twofold" width={140} height={18} /></Link>
        <Link to="/" className="tf-auth-home">{t("au.home")}</Link>
      </header>
      <main className="tf-auth-main">
        <section className="tf-auth-aside" aria-hidden="true">{aside}</section>
        <section className="tf-auth-card" aria-label={label}>{children}</section>
      </main>
    </div>
  );
}

function Line({ id, label, hint, extra, children }: { id: string; label: string; hint?: string; extra?: React.ReactNode; children: React.ReactNode }) {
  return (
    <div className="tf-auth-line">
      <div className="tf-auth-row">
        <label htmlFor={id}>{label}{hint && <small> {hint}</small>}</label>
        {extra}
      </div>
      {children}
    </div>
  );
}

function PasswordInput({ id, value, onChange, autoComplete, invalid }: {
  id: string; value: string; onChange: (v: string) => void; autoComplete: string; invalid?: boolean;
}) {
  const [shown, setShown] = useState(false);
  const { t } = useT();
  const toggle = t(shown ? "au.hide" : "au.show");
  return (
    <div className="tf-auth-field">
      <input
        id={id} type={shown ? "text" : "password"} value={value} onChange={(e) => onChange(e.target.value)}
        autoComplete={autoComplete} aria-invalid={invalid || undefined} aria-describedby={invalid ? "auth-error" : undefined} required
      />
      <button
        type="button" className="tf-auth-show" onClick={() => setShown((v) => !v)}
        aria-pressed={shown} aria-controls={id} aria-label={toggle} title={toggle}
      >
        {shown ? <SolitaireEye /> : <ClosedEye />}
      </button>
    </div>
  );
}

/** open: an eye whose pupil is a cut diamond, like the ring on the silk */
function SolitaireEye() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M1.8 12s3.8-6.6 10.2-6.6S22.2 12 22.2 12s-3.8 6.6-10.2 6.6S1.8 12 1.8 12z" />
      <path d="M12 8.6l3 3.4-3 3.4-3-3.4z" /><path d="M9 12h6" />
    </svg>
  );
}
/** closed: the same eye, shut, its lashes down */
function ClosedEye() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M2.5 11.5s3.6 5 9.5 5 9.5-5 9.5-5" />
      <path d="M5.2 14.4 3.8 16.4M9 16.1l-.6 2.3M15 16.1l.6 2.3M18.8 14.4l1.4 2" />
    </svg>
  );
}

function ErrorLine({ error }: { error: string | null }) {
  return error ? <p className="tf-auth-error" id="auth-error" role="alert">{error}</p> : null;
}

function Submit({ busy, checking, children }: { busy: boolean; checking: boolean; children: string }) {
  const { t } = useT();
  return (
    <button type="submit" className="tf-auth-send" disabled={busy} aria-busy={busy || undefined}>
      {busy ? (checking ? t("au.checking") : `${children}…`) : children}
    </button>
  );
}

/** the names, set large; they come into focus as they're typed */
function Names({ a, b }: { a: string; b: string }) {
  const { t } = useT();
  if (!a) return <p className="tf-auth-names is-empty">{t("au.yourNames")}</p>;
  return <p className="tf-auth-names" key={`${a}|${b}`}>{a}{b && <><i>&amp;</i>{b}</>}</p>;
}

function When({ date }: { date: string }) {
  const { t, locale } = useT();
  const day = dayOf(date);
  if (!day) return <p className="tf-auth-when">{t("au.when.none")}</p>;
  const n = daysFromToday(day);
  const text = spell(day, locale);
  return <p className="tf-auth-when">{n > 0 ? withParts(t("au.when"), { day: text, days: <b>{daysAway(n, t)}</b> }) : `${text}.`}</p>;
}

/** in demo builds there are no accounts to make */
function DemoNote() {
  const { t } = useT();
  return (
    <p className="tf-auth-error" role="status">
      {withParts(t("au.demo"), { link: <Link to="/demo">{t("au.demo.link")}</Link> })}
    </p>
  );
}

/** a signed-in couple has nothing to do here */
function useSignedIn() {
  const { mode, user, booting } = useApp();
  return mode === "cloud" && !booting && !!user;
}

/** only paths inside the app, so a link can't send anyone elsewhere */
function nextFrom(params: URLSearchParams) {
  const next = params.get("next") ?? "";
  return /^\/[a-z0-9/-]*$/i.test(next) ? next : "/planner";
}

/* ------------------------------ sign in ------------------------------ */

export function SignInPage() {
  const { t } = useT();
  const { mode, toast } = useApp();
  const [params] = useSearchParams();
  const signedIn = useSignedIn();
  const known = useMemo(rememberedCouple, []);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const { run, busy, error, setError, check } = useAttempt();
  const linkExpired = params.get("link") === "expired";

  if (signedIn) return <Navigate to={nextFrom(params)} replace />;

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!email.includes("@")) { setError(t("au.e.email")); return; }
    if (!password) { setError(t("au.e.password")); return; }
    void run(async (token) => {
      const { error: err } = await authApi.signIn(email.trim(), password, token);
      if (err) throw new Error(err.message);
      toast(t("au.in.back"), t("au.in.toast"));
    });
  };

  const aside = known ? (
    <>
      <div><Names a={known.partnerA} b={known.partnerB} /><When date={known.date} /></div>
      <p className="tf-auth-when">{t("au.in.known")}</p>
    </>
  ) : (
    <>
      <p className="tf-auth-names">{t("au.tagline")}</p>
      <p className="tf-auth-when">{t("au.in.partner")}</p>
    </>
  );

  return (
    <Stage aside={aside} label={t("au.in")}>
      <h1>{known ? t("au.in.backName", { name: known.partnerA }) : t("au.in.back")}</h1>
      <p className="tf-auth-sub">{t("au.in.sub")}</p>
      {linkExpired && <p className="tf-auth-error" role="status">{t("au.in.expired")}</p>}
      <form onSubmit={submit} noValidate>
        <Line id="auth-email" label={t("au.email")}>
          <input id="auth-email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" inputMode="email" required aria-invalid={!!error || undefined} />
        </Line>
        <Line id="auth-password" label={t("au.password")} extra={<Link to="/forgotten-password" state={{ email }}>{t("au.forgot")}</Link>}>
          <PasswordInput id="auth-password" value={password} onChange={setPassword} autoComplete="current-password" invalid={!!error} />
        </Line>
        {check.element}
        {mode === "demo" ? <DemoNote /> : <ErrorLine error={error} />}
        <Submit busy={busy} checking={check.checking}>{t("au.in")}</Submit>
        <p className="tf-auth-swap">{t("au.in.new")} <Link to="/begin">{t("au.begin")}</Link></p>
      </form>
    </Stage>
  );
}

/* ------------------------------ begin your plan ------------------------------ */

export function BeginPage() {
  const { t, locale } = useT();
  const { mode, signupEmail, toast } = useApp();
  const signedIn = useSignedIn();
  const [a, setA] = useState("");
  const [b, setB] = useState("");
  const [date, setDate] = useState("");
  const [email, setEmail] = useState(signupEmail ?? "");
  const [password, setPassword] = useState("");
  const [sentTo, setSentTo] = useState<string | null>(null);
  const { run, busy, error, setError, check } = useAttempt();

  if (signedIn) return <Navigate to="/planner" replace />;

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!a.trim()) { setError(t("au.e.name")); return; }
    if (!email.includes("@")) { setError(t("au.e.newEmail")); return; }
    if (password.length < 10) { setError(t("au.e.short")); return; }
    void run(async (token) => {
      const { data, error: err } = await authApi.signUp(email.trim(), password, token, {
        partner_a: a.trim(), partner_b: b.trim(), wedding_date: date, locale: spoken(locale),
      });
      if (err) throw new Error(err.message);
      if (!data.session) { setSentTo(email.trim()); return; } // confirmation pending
      track("signup");
      toast(t("au.begin.toast"), t("au.begin.toast.body"));
    });
  };

  const day = dayOf(date);
  const [months, steps] = FIRST_STEPS.find(([m]) => day && daysFromToday(day) / 30.4 >= m) ?? FIRST_STEPS[FIRST_STEPS.length - 1];
  const who = [a && b ? t("au.both") : a || t("au.you"), b || t("au.partner"), a || t("au.you")];
  const aside = (
    <>
      <div><Names a={a.trim()} b={b.trim()} /><When date={date} /></div>
      <div className="tf-auth-steps">
        <p>{t(day ? `au.first.${months}` : "au.first")}</p>
        <ul>
          {(day ? steps : ["au.first.date", "st.budget", "st.guests"]).map((s, i) => (
            <li key={s}><span>{t(s)}</span><span>{who[i]}</span></li>
          ))}
        </ul>
      </div>
    </>
  );

  if (sentTo) {
    return (
      <Stage aside={aside} label={t("au.inbox")}>
        <div role="status">
          <h1>{t("au.inbox")}</h1>
          <p className="tf-auth-sub">{withParts(t("au.inbox.begin"), { email: <strong>{sentTo}</strong> })}</p>
          <p className="tf-auth-swap"><button type="button" onClick={() => setSentTo(null)}>{t("au.inbox.other")}</button></p>
        </div>
      </Stage>
    );
  }

  return (
    <Stage aside={aside} label={t("au.begin")}>
      <h1>{t("au.begin")}</h1>
      <p className="tf-auth-sub">{t("au.begin.sub")}</p>
      <form onSubmit={submit} noValidate>
        <div className="tf-auth-two">
          <Line id="auth-a" label={t("au.begin.a")}>
            <input id="auth-a" value={a} onChange={(e) => setA(e.target.value)} autoComplete="given-name" maxLength={60} required />
          </Line>
          <Line id="auth-b" label={t("au.begin.b")} hint={t("au.begin.optional")}>
            <input id="auth-b" value={b} onChange={(e) => setB(e.target.value)} autoComplete="off" maxLength={60} />
          </Line>
        </div>
        <Line id="auth-date" label={t("au.begin.day")} hint={t("au.begin.ifKnown")}>
          <WeddingDayPicker id="auth-date" value={date} onChange={setDate} />
        </Line>
        <Line id="auth-email" label={t("au.email")}>
          <input id="auth-email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" inputMode="email" required />
        </Line>
        <Line id="auth-password" label={t("au.password")} hint={t("au.ten")}>
          <PasswordInput id="auth-password" value={password} onChange={setPassword} autoComplete="new-password" />
        </Line>
        {check.element}
        {mode === "demo" ? <DemoNote /> : <ErrorLine error={error} />}
        <Submit busy={busy} checking={check.checking}>{t("au.begin.send")}</Submit>
        <p className="tf-auth-fine">{withParts(t("au.begin.agree"), { terms: <Link to="/terms">{t("au.terms")}</Link>, privacy: <Link to="/privacy">{t("au.privacy")}</Link> })}</p>
        <p className="tf-auth-swap">{t("au.begin.have")} <Link to="/sign-in">{t("au.in")}</Link></p>
      </form>
    </Stage>
  );
}

/* ------------------------------ forgotten password ------------------------------ */

export function ForgottenPasswordPage() {
  const { t } = useT();
  const { mode } = useApp();
  // starts from the address typed on sign in, passed along in memory, never in the URL
  const from = useLocation().state as { email?: unknown } | null;
  const [email, setEmail] = useState(typeof from?.email === "string" ? from.email : "");
  const [sentTo, setSentTo] = useState<string | null>(null);
  const { run, busy, error, setError, check } = useAttempt();

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!email.includes("@")) { setError(t("au.e.email")); return; }
    void run(async (token) => {
      const { error: err } = await authApi.reset(email.trim(), token);
      if (err) throw new Error(err.message);
      setSentTo(email.trim());
    });
  };

  const aside = <><p className="tf-auth-names">{t("au.tagline")}</p><p className="tf-auth-when">{t("au.fp.aside")}</p></>;

  return (
    <Stage aside={aside} label={t("au.fp.label")}>
      {sentTo ? (
        <div role="status">
          <h1>{t("au.inbox")}</h1>
          <p className="tf-auth-sub">{withParts(t("au.fp.sent"), { email: <strong>{sentTo}</strong> })}</p>
          <p className="tf-auth-swap"><Link to="/sign-in">{t("au.fp.back")}</Link></p>
        </div>
      ) : (
        <>
          <h1>{t("au.forgot")}</h1>
          <p className="tf-auth-sub">{t("au.fp.sub")}</p>
          <form onSubmit={submit} noValidate>
            <Line id="auth-email" label={t("au.email")}>
              <input id="auth-email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" inputMode="email" required />
            </Line>
            {check.element}
            {mode === "demo" ? <DemoNote /> : <ErrorLine error={error} />}
            <Submit busy={busy} checking={check.checking}>{t("au.fp.send")}</Submit>
            <p className="tf-auth-swap">{t("au.fp.remember")} <Link to="/sign-in">{t("au.in")}</Link></p>
          </form>
        </>
      )}
    </Stage>
  );
}

/* ------------------------------ the founding list ------------------------------ */

/**
 * /founding: before payments open, a visitor asks to be told when they can
 * pay, at the founding price (docs/FOUNDER-FINDINGS.md, section 10). Only
 * routed while VITE_FOUNDING_LIST is "1" (App.tsx). The free plan stays open,
 * and the page says so first: nothing here is needed to start planning.
 * The address is written to once; the tick is the consent, and the server
 * refuses without it.
 */
export function FoundingPage() {
  const { t, locale } = useT();
  const { mode } = useApp();
  const [currency] = useCurrency();
  const [email, setEmail] = useState("");
  const [date, setDate] = useState("");
  const [consent, setConsent] = useState(false);
  const [listed, setListed] = useState<string | null>(null);
  const { run, busy, error, setError, check } = useAttempt();
  const price = (n: number) => formatPrice(n, currency);
  const until = new Intl.DateTimeFormat(spoken(locale), { day: "numeric", month: "long", year: "numeric" }).format(new Date(`${FOUNDING.until}T12:00:00`));

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!email.includes("@")) { setError(t("au.e.email")); return; }
    if (!consent) { setError(t("fl.needConsent")); return; }
    void run(async (token) => {
      if (mode === "demo") { setListed(email.trim()); return; } // nothing is saved in the demo
      await joinFoundingList({ signedIn: false, email: email.trim(), locale: spoken(locale), weddingDate: date || null, consent, turnstile: token ?? "" });
      setListed(email.trim());
    });
  };

  const aside = (
    <>
      <p className="tf-auth-names">{t("fl.aside")}</p>
      <p className="tf-auth-when">{t("fl.aside.sub", { n: FOUNDING.seats })}</p>
    </>
  );

  return (
    <Stage aside={aside} label={t("fl.label")}>
      {listed ? (
        <div role="status">
          <h1>{t("fl.done")}</h1>
          <p className="tf-auth-sub">{withParts(t("fl.done.body"), { email: <strong>{listed}</strong> })}</p>
          <p className="tf-auth-swap">{t("fl.meanwhile")} <Link to="/begin">{t("fl.start")}</Link></p>
        </div>
      ) : (
        <>
          <h1>{t("fl.title")}</h1>
          <p className="tf-auth-sub">{t("fl.free")}</p>
          <ul className="tf-founding-prices">
            <li><span>{PLANS.celebration.name}</span><b>{price(FOUNDING.celebration)}</b><s>{price(PLANS.celebration.price)}</s></li>
            <li><span>{PLANS.luxe.name}</span><b>{price(FOUNDING.luxe)}</b><s>{price(PLANS.luxe.price)}</s></li>
          </ul>
          <p className="tf-auth-fine">{t("fl.terms", { n: FOUNDING.seats, date: until })}</p>
          <form onSubmit={submit} noValidate>
            <Line id="fl-email" label={t("au.email")}>
              <input id="fl-email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" inputMode="email" required />
            </Line>
            <Line id="fl-date" label={t("au.begin.day")} hint={t("au.begin.ifKnown")}>
              <WeddingDayPicker id="fl-date" value={date} onChange={setDate} />
            </Line>
            <label className="tf-auth-consent">
              <input type="checkbox" checked={consent} onChange={(e) => setConsent(e.target.checked)} required />
              <span>{t("fl.consent")}</span>
            </label>
            {check.element}
            <ErrorLine error={error} />
            <Submit busy={busy} checking={check.checking}>{t("fl.submit")}</Submit>
            <p className="tf-auth-fine">{withParts(t("fl.privacy"), { privacy: <Link to="/privacy">{t("fl.privacy.link")}</Link> })}</p>
            <p className="tf-auth-swap">{t("fl.now")} <Link to="/begin">{t("fl.start")}</Link></p>
          </form>
        </>
      )}
    </Stage>
  );
}

/* ------------------------------ choose a new password ------------------------------ */

export function NewPasswordPage() {
  const { t } = useT();
  const { mode, user, booting, toast } = useApp();
  const navigate = useNavigate();
  const [password, setPassword] = useState("");
  const { run, busy, error, setError } = useAttempt({ human: false });
  // the reset link signs them in; without that there's nothing to change
  const noSession = mode === "cloud" && !booting && !user;

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (password.length < 10) { setError(t("au.e.short")); return; }
    void run(async () => {
      const { error: err } = await authApi.updatePassword(password);
      if (err) throw new Error(err.message);
      toast(t("au.np.toast"), t("au.np.toast.body"));
      navigate("/planner", { replace: true });
    });
  };

  const aside = <><p className="tf-auth-names">{t("au.tagline")}</p><p className="tf-auth-when">{t("au.fp.aside")}</p></>;

  return (
    <Stage aside={aside} label={t("au.np")}>
      {noSession ? (
        <div role="status">
          <h1>{t("au.np.expired")}</h1>
          <p className="tf-auth-sub">{t("au.np.expired.body")}</p>
          <p className="tf-auth-swap"><Link to="/forgotten-password">{t("au.np.again")}</Link></p>
        </div>
      ) : (
        <>
          <h1>{t("au.np")}</h1>
          <p className="tf-auth-sub">{user?.email ? <>{withParts(t("au.np.for"), { email: <strong>{user.email}</strong> })} </> : null}{t("au.np.sub")}</p>
          <form onSubmit={submit} noValidate>
            <Line id="auth-password" label={t("au.newPassword")} hint={t("au.ten")}>
              <PasswordInput id="auth-password" value={password} onChange={setPassword} autoComplete="new-password" invalid={!!error} />
            </Line>
            {mode === "demo" ? <DemoNote /> : <ErrorLine error={error} />}
            <Submit busy={busy || (mode === "cloud" && booting)} checking={false}>{t("au.np.save")}</Submit>
          </form>
        </>
      )}
    </Stage>
  );
}

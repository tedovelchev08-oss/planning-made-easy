import React, { useEffect, useMemo, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { AnimatePresence, motion } from "framer-motion";
import { Check, Heart, Loader2, Play, Sparkles, StopCircle } from "lucide-react";
import { browserLocale, translate, useLocale, errorText } from "../lib/i18n";
import { mealName } from "../lib/menu";
import { RsvpSource, configureFormat, fmtDate, seedTemplates } from "../lib/data";
import { useApp, type InvitationConfig } from "../lib/store";
import { usePrefersReducedMotion } from "../lib/hooks";
import { getGuestByToken, getPublicInvitation, submitRsvp, type PublicInvitation } from "../lib/api";
import { playChime, useChimeLoop } from "../lib/sound";
import { leaveFor, siteHost } from "../lib/links";
import { FREE_DESIGN_ID, can, designOnPlan } from "../lib/plans";
import { Turnstile, type TurnstileHandle } from "../components/Turnstile";
import { guestDesign, studioInviteUrl } from "../../api/_lib/studioDesigns";
import { goodToKnowOf, menuOf, questionsOf } from "../../api/_lib/guestDetails";
import { GoodToKnow, NO_ANSWERS, ReplyQuestions, answersOf, type AskState } from "../components/GuestDetails";
import { InviteArt } from "../components/dashboard/InviteArt";
import { DesignFrame, Logo, SafeImg } from "../components/ui";
import { localPhoto } from "../lib/images";

const VALID_SOURCES: RsvpSource[] = ["link", "whatsapp", "instagram", "messenger", "email"];

/* Custom templates arrive over the wire without client-only fields. */
type PublicCustom = { id: string; name: string; dataUrl?: string | null; html?: string | null } | null;

/** The visitor's own language, for the pages shown before the couple's is known. */

function PageSkeleton() {
  useLocale(browserLocale());
  const t = (k: string) => translate(browserLocale(), k);
  return (
    <div className="flex min-h-[100svh] flex-col items-center justify-center bg-cream px-6">
      <span className="flex h-14 w-14 items-center justify-center rounded-full border border-blush/50 bg-white/70 shadow-card">
        <Loader2 size={20} className="animate-spin text-blush-deep" />
      </span>
      <p className="mt-5 font-display text-xl italic text-ink-2">{t("guest.loading")}</p>
      <div className="mt-6 w-full max-w-sm space-y-2.5" aria-hidden="true">
        <div className="h-3 w-2/3 animate-pulse rounded-full bg-blush/30" />
        <div className="h-3 w-full animate-pulse rounded-full bg-ink/8" style={{ animationDelay: "0.15s" }} />
        <div className="h-3 w-5/6 animate-pulse rounded-full bg-ink/8" style={{ animationDelay: "0.3s" }} />
      </div>
    </div>
  );
}

function MissingInvite() {
  useLocale(browserLocale());
  const t = (k: string) => translate(browserLocale(), k);
  return (
    <div className="relative flex min-h-[100svh] flex-col items-center justify-center overflow-hidden bg-cream px-6 text-center">
      <span className="inv-petal" style={{ left: "22%", animationDuration: "12s" }} aria-hidden="true" />
      <span className="inv-petal" style={{ left: "64%", animationDuration: "14s", animationDelay: "3s" }} aria-hidden="true" />
      <span className="flex h-16 w-16 items-center justify-center rounded-full border border-blush/50 bg-white/70 shadow-card">
        <Heart size={22} className="text-blush-deep" />
      </span>
      <h1 className="mt-6 font-display text-4xl tracking-tight text-ink">{t("guest.missing.title")}</h1>
      <p className="mt-3 max-w-sm text-body leading-relaxed text-ink-2">{t("guest.missing.body")}</p>
      <Link to="/" className="mt-8 inline-flex items-center gap-2 rounded-full bg-ink px-7 py-3.5 text-small font-bold text-cream transition hover:bg-ink/85 active:scale-[0.97]">
        {t("guest.back")}
      </Link>
    </div>
  );
}

/** The couple hasn't opened their invitation yet (0011): say so, show nothing else. */
function ClosedInvite() {
  useLocale(browserLocale());
  const t = (k: string) => translate(browserLocale(), k);
  return (
    <div className="relative flex min-h-[100svh] flex-col items-center justify-center overflow-hidden bg-cream px-6 text-center">
      <span className="inv-petal" style={{ left: "30%", animationDuration: "13s" }} aria-hidden="true" />
      <span className="flex h-16 w-16 items-center justify-center rounded-full border border-blush/50 bg-white/70 shadow-card">
        <Heart size={22} className="text-blush-deep" />
      </span>
      <h1 className="mt-6 font-display text-4xl tracking-tight text-ink">{t("guest.closed.title")}</h1>
      <p className="mt-3 max-w-sm text-body leading-relaxed text-ink-2">{t("guest.closed.body")}</p>
      <p className="mt-6 max-w-sm text-caption font-semibold text-ink-mute">{t("guest.closed.owner")}</p>
      <Link to="/" className="mt-8 inline-flex items-center gap-2 rounded-full bg-ink px-7 py-3.5 text-small font-bold text-cream transition hover:bg-ink/85 active:scale-[0.97]">
        {t("guest.back")}
      </Link>
    </div>
  );
}

function useCountdown(target: number) {
  const [c, setC] = useState({ d: 0, h: 0, m: 0, s: 0 });
  useEffect(() => {
    const tick = () => {
      const diff = Math.max(0, target - Date.now());
      setC({
        d: Math.floor(diff / 86400000),
        h: Math.floor((diff / 3600000) % 24),
        m: Math.floor((diff / 60000) % 60),
        s: Math.floor((diff / 1000) % 60),
      });
    };
    tick();
    const id = window.setInterval(tick, 1000);
    return () => window.clearInterval(id);
  }, [target]);
  return c;
}

/** how long a pressed Send waits for the check before asking the guest to tick the box */
const CHECK_WAIT_MS = 8000;

export default function GuestInvite() {
  const { db, patch, toast, mode } = useApp();
  const reduced = usePrefersReducedMotion();
  const [params] = useSearchParams();
  const token = params.get("token");
  const srcParam = params.get("src");
  const source: RsvpSource = VALID_SOURCES.includes(srcParam as RsvpSource) ? (srcParam as RsvpSource) : "link";

  /*
   * Cloud mode: the page renders from the couple's PUBLIC record, addressed by
   * slug (open link) or resolved from a per-guest token — so a guest on any
   * device sees the real invitation, not the viewer's own workspace.
   * Demo mode keeps the seeded local playground.
   */
  const [pub, setPub] = useState<PublicInvitation | null>(null);
  const [knownGuest, setKnownGuest] = useState<{ id: string; name: string } | null>(null);
  const [loadState, setLoadState] = useState<"loading" | "ready" | "missing" | "closed">(mode === "cloud" ? "loading" : "ready");

  useEffect(() => {
    if (mode !== "cloud") return;
    let live = true;
    (async () => {
      try {
        let slug = params.get("slug");
        if (token) {
          const g = await getGuestByToken(token);
          if (!live) return;
          if (g) { setKnownGuest({ id: g.id, name: g.name }); slug = slug ?? g.slug; }
        }
        // a signed-in couple landing here with no params previews their own page
        if (!slug && db.wedding.slug) slug = db.wedding.slug;
        if (!slug) { setLoadState("missing"); return; }
        const p = await getPublicInvitation(slug);
        if (!live) return;
        if (!p) { setLoadState("missing"); return; }
        if (p.live === false) { setLoadState("closed"); return; }
        // the couple chose one of the owner's own designs (Block 18): that's a page of its own
        const studio = guestDesign(p.invitation?.template_id, p.plan);
        if (studio) {
          leaveFor(studioInviteUrl(studio, { token, slug: token ? null : slug, src: srcParam }));
          return;
        }
        // show dates & money the way the couple set them, not the visitor's defaults
        configureFormat({ locale: p.locale, currency: p.currency, timeZone: p.timezone });
        setPub(p);
        setLoadState("ready");
      } catch {
        if (live) setLoadState("missing");
      }
    })();
    return () => { live = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [mode, token]);

  const plan = pub ? pub.plan : db.plan;
  const savedCfg: InvitationConfig = pub
    ? {
        templateId: pub.invitation.template_id,
        names: pub.names,
        line1: pub.invitation.line1,
        line2: pub.invitation.line2,
        venueLine: pub.invitation.venue_line,
        rsvp: pub.invitation.collect_rsvp,
        meal: pub.invitation.collect_meal,
        notes: pub.invitation.collect_notes,
        photo: localPhoto(pub.invitation.photo),
        colors: pub.invitation.colors,
        fontSerif: pub.invitation.font_serif,
        motion: pub.invitation.motion,
        music: {
          track: pub.invitation.music.track,
          uploadName: pub.invitation.music.uploadName ?? null,
          uploadUrl: pub.invitation.music.url ?? null,
        },
        designData: pub.invitation.design_data ?? {},
        live: true, // only live invitations return a full payload
      }
    : db.invitation;
  // Meal choices and notes are a Celebration feature. The free plan's
  // invitation defaults to having them switched on, so honour the plan here
  // rather than trusting the saved toggles.
  const cfg: InvitationConfig = {
    ...savedCfg,
    meal: savedCfg.meal && can(plan, "rsvpDetails") && menuOf(savedCfg.designData?.menu).length > 0,
    notes: savedCfg.notes && can(plan, "rsvpDetails"),
  };
  // the couple's extra questions are part of the same feature; "Good to know" is on every plan
  const asks = can(plan, "rsvpDetails") ? questionsOf(cfg.designData?.questions) : null;
  const know = goodToKnowOf(cfg.designData?.goodToKnow);
  const custom: PublicCustom = pub ? pub.custom : db.customTemplates.find((c) => c.id === cfg.templateId) ?? null;
  const names = pub ? pub.names : db.wedding.names;
  // guests read the invitation in the couple's language
  const locale = (pub ? pub.locale : db.wedding.locale) || "en-US";
  useLocale(locale);
  const t = (key: string, vars?: Record<string, string | number>) => translate(locale, key, vars);
  const menu = menuOf(cfg.designData?.menu);
  const mealLabel = (m: string | null) => mealName(m, t);
  const dateIso = pub ? pub.date : db.wedding.date;
  /** the couple's registry, shown under the reply (0021: on every live invitation) */
  const gifts = (pub ? pub.registry ?? [] : db.registry).map((r) => ({
    name: r.name,
    store: r.store ?? "",
    given: !!r.purchased,
    url: r.url && /^https?:\/\//i.test(r.url) ? r.url : null,
  }));

  // a design the couple is only trying (it isn't on their plan yet) never reaches guests: they get the free one
  const chosen = seedTemplates.find((t) => t.id === cfg.templateId);
  const template = (chosen && designOnPlan(plan, chosen) ? chosen : seedTemplates.find((t) => t.id === FREE_DESIGN_ID)) ?? seedTemplates[0];
  // the couple's own colours, lettering and photo: Celebration. Tried on a smaller plan, guests get the design's own
  const ownLook = can(plan, "customize");
  const colors = (ownLook && cfg.colors) || { bg: template.bg, ink: template.ink, accent: template.accent };
  const serif = ownLook && cfg.fontSerif !== null ? cfg.fontSerif : template.serif;
  const shownCfg = ownLook && template.id === cfg.templateId ? cfg : { ...cfg, photo: template.photo ?? null };
  const fontFamily = serif ? "'Playfair Display', Georgia, serif" : "'Nunito Sans', sans-serif";
  const luxe = plan === "luxe";
  const motionCfg = cfg.motion;
  const petalsOn = luxe && motionCfg.petals !== "off" && !reduced;
  const petalCount = motionCfg.petals === "lush" ? 14 : 7;

  const countdown = useCountdown(new Date(dateIso).getTime());

  const musicCfg = cfg.music;
  // an uploaded song is a Luxe feature: it plays only while the plan includes music
  const hasUpload = musicCfg.track === "upload" && !!musicCfg.uploadUrl && can(plan, "music");
  const { playing, start, stop } = useChimeLoop(musicCfg.track === "upload" ? "serene" : musicCfg.track);
  const audioRef = React.useRef<HTMLAudioElement>(null);
  const rsvpRef = React.useRef<HTMLElement | null>(null);
  const [uploadPlaying, setUploadPlaying] = useState(false);

  const toggleMusic = () => {
    if (hasUpload && audioRef.current) {
      if (uploadPlaying) { audioRef.current.pause(); setUploadPlaying(false); }
      else { audioRef.current.currentTime = 0; void audioRef.current.play().catch(() => {}); setUploadPlaying(true); }
      return;
    }
    if (playing) stop(); else start();
  };

  /* ------------------------------ rsvp form ------------------------------ */
  const [name, setName] = useState("");
  const [answer, setAnswer] = useState<"yes" | "no" | null>(null);
  const [meal, setMeal] = useState<string | null>(null); // never chosen for them
  const [note, setNote] = useState("");
  const [plusOne, setPlusOne] = useState("");
  const [plusOneMeal, setPlusOneMeal] = useState<string | null>(null);
  const [asked, setAsked] = useState<AskState>(NO_ANSWERS);
  const [done, setDone] = useState<null | "yes" | "no">(null);
  const [sending, setSending] = useState(false);
  // proof a person is answering; single-use, so reset after every attempt
  const turnstile = useRef<TurnstileHandle>(null);
  const [human, setHuman] = useState<string | null>(null);
  const [checkUnavailable, setCheckUnavailable] = useState(false);
  // Send pressed before Cloudflare's check cleared: the press is kept and the
  // answer goes as soon as it does (studio designs do the same, luma-bridge.js)
  const [waiting, setWaiting] = useState(false);
  const sendNow = useRef<() => void>(() => {});
  useEffect(() => { if (waiting && human) { setWaiting(false); sendNow.current(); } }, [waiting, human]);
  useEffect(() => {
    if (!waiting) return;
    const timer = window.setTimeout(() => { setWaiting(false); askForCheck.current(); }, checkUnavailable ? 0 : CHECK_WAIT_MS);
    return () => window.clearTimeout(timer);
  }, [waiting, checkUnavailable]);
  // an answer changed while waiting isn't sent until they press again
  useEffect(() => { setWaiting(false); }, [name, answer, meal, note, plusOne, plusOneMeal, asked]);

  // personal links pre-fill the invited guest's name
  useEffect(() => { if (knownGuest) setName(knownGuest.name); }, [knownGuest]);

  const suggestions = useMemo(
    () => (pub ? (knownGuest ? [knownGuest.name] : []) : db.guests.map((g) => g.name)),
    [pub, knownGuest, db.guests],
  );

  const askForCheck = useRef<() => void>(() => {});
  askForCheck.current = () => toast(t("guest.t.check"), t("guest.t.checkBody"), "warn");

  const submit = async (e?: React.FormEvent) => {
    e?.preventDefault();
    if (!name.trim()) { toast(t("guest.t.who"), t("guest.t.whoBody"), "warn"); return; }
    if (!answer) { toast(t("guest.t.tap"), t("guest.t.tapBody"), "warn"); return; }

    const po = answer === "yes" && plusOne.trim() ? plusOne.trim() : null;
    const poMeal = po ? plusOneMeal : null;
    const details = answer === "yes" ? answersOf(asked, asks, po ? 2 : 1) : null;

    if (pub) {
      // real submission through api/rsvp.ts: Turnstile, a per-visitor limit,
      // then the database. The guest list is NEVER mutated from here; the
      // couple reviews and syncs.
      if (!human) { setWaiting(true); return; }
      setSending(true);
      try {
        await submitRsvp({ token, slug: pub.slug, name: name.trim(), answer, meal: answer === "yes" ? meal : null, note: note.trim() || null, source, plusOne: po, plusOneMeal: poMeal, details, turnstile: human });
        playChime(answer === "yes" ? "sparkle" : "undo");
        setDone(answer);
      } catch (err) {
        toast(t("guest.t.failed"), t("guest.t.failedBody", { reason: errorText(err, t, t("guest.t.retry")) }), "warn");
        turnstile.current?.reset();
      } finally {
        setSending(false);
      }
      return;
    }

    // demo playground — local only, and even here answers wait in the RSVP
    // tracker for the couple's review step, so the flow is honest everywhere
    const entry = { id: `rv-${Date.now()}`, name: name.trim(), answer, meal: answer === "yes" ? meal : null, note: note.trim(), at: Date.now(), source, plusOne: po, plusOneMeal: poMeal, ...(details ? { details } : {}) };
    patch({ rsvpLog: [entry, ...db.rsvpLog] });
    playChime(answer === "yes" ? "sparkle" : "undo");
    setDone(answer);
  };
  sendNow.current = () => void submit();

  if (mode === "cloud" && loadState === "loading") return <PageSkeleton />;
  if (mode === "cloud" && loadState === "missing") return <MissingInvite />;
  if (mode === "cloud" && loadState === "closed") return <ClosedInvite />;

  return (
    <div className="relative min-h-[100svh] overflow-hidden" style={{ background: colors.bg, color: colors.ink, fontFamily }}>
      {/* ambient atmosphere */}
      <div className="pointer-events-none absolute inset-0" aria-hidden="true" style={{
        background: `radial-gradient(48% 38% at 18% 12%, ${colors.accent}22, transparent 70%), radial-gradient(42% 36% at 84% 28%, #FFB5C22E, transparent 70%), radial-gradient(46% 40% at 50% 96%, #A8C5A026, transparent 70%)`,
      }} />
      {petalsOn && (
        <div className="pointer-events-none absolute inset-0 overflow-hidden" aria-hidden="true">
          {Array.from({ length: petalCount }).map((_, i) => (
            <span key={i} className="inv-petal" style={{ left: `${(i * 83) % 100}%`, animationDuration: `${8 + (i % 5) * 2.1}s`, animationDelay: `${i * 1.15}s` }} />
          ))}
        </div>
      )}

      {/* top bar */}
      <div className="relative z-10 mx-auto flex max-w-3xl items-center justify-between px-5 py-5">
        <Link to="/" aria-label={t("guest.home")}><Logo /></Link>
        <button
          onClick={toggleMusic}
          aria-label={playing || uploadPlaying ? t("guest.music.stop") : t("guest.music.play")}
          className={`inline-flex items-center gap-1.5 rounded-full border px-4 py-2 text-caption font-bold transition cursor-pointer ${playing || uploadPlaying ? "" : "opacity-80 hover:opacity-100"}`}
          style={{ borderColor: `${colors.accent}66`, background: playing || uploadPlaying ? colors.accent : `${colors.accent}14`, color: playing || uploadPlaying ? colors.bg : colors.ink }}
        >
          {playing || uploadPlaying ? <StopCircle size={13} /> : <Play size={13} />}
          {playing || uploadPlaying ? t("guest.music.playing") : hasUpload ? musicCfg.uploadName : t("guest.music")}
        </button>
      </div>
      {hasUpload && <audio ref={audioRef} src={musicCfg.uploadUrl ?? undefined} loop onEnded={() => setUploadPlaying(false)} className="hidden" />}

      <main className="relative z-10 mx-auto max-w-3xl px-5 pb-20">
        {/* the invitation itself */}
        <motion.div
          initial={reduced ? false : { opacity: 0, y: 40, scale: 0.97 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          transition={{ duration: 1, ease: [0.22, 1, 0.36, 1] }}
          className="overflow-hidden rounded-panel shadow-glass"
          style={{ border: `1px solid ${colors.accent}44` }}
        >
          {custom ? (
            custom.html ? (
              <div>
                <DesignFrame html={custom.html} title={`${custom.name} — the invitation`} className="h-[74vh] min-h-[500px] bg-white" />
                <div className="px-7 py-5 text-center sm:px-10">
                  <p className="text-caption font-bold tracking-wide opacity-75">
                    A live invitation. Explore it above, then answer below when you're ready.
                  </p>
                </div>
              </div>
            ) : (
              <div>
                <SafeImg src={custom.dataUrl ?? ""} alt={t("guest.alt", { name: custom.name })} className="w-full" />
                <div className="px-7 py-8 text-center sm:px-10">
                  <p className="font-display text-xl italic" style={{ color: colors.accent }}>{fmtDate(dateIso, { month: "long", day: "numeric", year: "numeric" })}</p>
                  <p className="mt-1.5 text-small font-semibold opacity-80">{cfg.venueLine}</p>
                </div>
              </div>
            )
          ) : (
            <InviteArt template={template} colors={colors} serif={serif} cfg={shownCfg} animated={luxe && !reduced} dateIso={dateIso} />
          )}

          {/* countdown */}
          <div className="border-t px-6 py-7" style={{ borderColor: `${colors.accent}33`, background: `${colors.accent}0A` }}>
            <p className="text-center text-eyebrow font-extrabold uppercase tracking-label-x" style={{ color: colors.accent }}>{t("guest.countdown")}</p>
            <div className="mt-4 flex justify-center gap-2.5 sm:gap-4" aria-label={t("guest.countdown.label")}>
              {[[t("guest.days"), countdown.d], [t("guest.hours"), countdown.h], [t("guest.min"), countdown.m], [t("guest.sec"), countdown.s]].map(([label, v]) => (
                <div key={label as string} className="w-16 rounded-2xl border px-2 py-3 text-center sm:w-[4.6rem]" style={{ borderColor: `${colors.accent}55`, background: colors.bg }}>
                  <p className={`font-display text-2xl tabular-nums sm:text-title-lg ${luxe && motionCfg.shimmer ? "shimmer-text" : ""}`}>{String(v).padStart(2, "0")}</p>
                  <p className="text-eyebrow font-extrabold uppercase tracking-label opacity-55">{label}</p>
                </div>
              ))}
            </div>
          </div>
        </motion.div>

        {/* RSVP */}
        {cfg.rsvp && (
        <motion.section
          ref={rsvpRef}
          initial={reduced ? false : { opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.35, duration: 0.8 }}
          className="mt-8 scroll-mt-6 rounded-panel p-7 text-center sm:p-9"
          style={{ border: `1px solid ${colors.accent}44`, background: `${colors.accent}0D` }}
          aria-label={t("guest.rsvp")}
        >
          <AnimatePresence mode="wait">
            {done === null ? (
              <motion.form key="form" onSubmit={submit} exit={{ opacity: 0, y: -16 }} className="text-left">
                <p className="text-center text-eyebrow font-extrabold uppercase tracking-label-x" style={{ color: colors.accent }}>{t("guest.kindly")}</p>
                <h1 className="mt-2 text-center font-display text-heading leading-tight sm:text-3xl">{t("guest.join")}</h1>
                {knownGuest && (
                  <p className="mt-2 text-center text-small font-semibold opacity-70">
                    {t("guest.answeringAs")} <span className="font-extrabold" style={{ color: colors.accent }}>{knownGuest.name}</span>
                  </p>
                )}

                <label className="mt-6 block">
                  <span className="mb-1.5 block text-caption font-extrabold uppercase tracking-label opacity-60">{t("guest.name")}</span>
                  <input
                    list="guest-names" value={name} onChange={(e) => setName(e.target.value)}
                    placeholder={t("guest.name.ph")}
                    className="w-full rounded-xl border bg-transparent px-4 py-3 text-body placeholder:opacity-40 focus:outline-none focus:ring-2"
                    style={{ borderColor: `${colors.accent}55` }}
                  />
                  <datalist id="guest-names">
                    {suggestions.map((s) => <option key={s} value={s} />)}
                  </datalist>
                </label>

                <div className="mt-4 grid grid-cols-2 gap-2.5">
                  {([["yes", t("guest.yes")], ["no", t("guest.no")]] as const).map(([v, label]) => (
                    <button
                      key={v} type="button" onClick={() => setAnswer(v)} aria-pressed={answer === v}
                      className={`rounded-xl border px-4 py-3.5 text-small font-bold transition-all duration-300 cursor-pointer ${answer === v ? "scale-[1.02] shadow-card" : "opacity-65 hover:opacity-100"}`}
                      style={answer === v ? { background: colors.ink, color: colors.bg, borderColor: colors.ink } : { borderColor: `${colors.accent}55` }}
                    >
                      {label}
                    </button>
                  ))}
                </div>

                {cfg.meal && answer === "yes" && (
                  <motion.div initial={reduced ? false : { opacity: 0, height: 0 }} animate={{ opacity: 1, height: "auto" }} className="overflow-hidden">
                    <p className="mb-1.5 mt-4 text-caption font-extrabold uppercase tracking-label opacity-60">{t("guest.meal")}</p>
                    <div className="flex flex-wrap gap-1.5">
                      {menu.map((m) => (
                        <button key={m} type="button" onClick={() => setMeal(m)} aria-pressed={meal === m}
                          className={`rounded-full border px-3.5 py-1.5 text-caption font-bold transition cursor-pointer ${meal === m ? "" : "opacity-55 hover:opacity-90"}`}
                          style={meal === m ? { background: colors.accent, color: colors.bg, borderColor: colors.accent } : { borderColor: `${colors.accent}55` }}>
                          {mealLabel(m)}
                        </button>
                      ))}
                    </div>
                  </motion.div>
                )}

                {answer === "yes" && (
                  <motion.div initial={reduced ? false : { opacity: 0, height: 0 }} animate={{ opacity: 1, height: "auto" }} className="overflow-hidden">
                    <label className="mt-4 block">
                      <span className="mb-1.5 block text-caption font-extrabold uppercase tracking-label opacity-60">{t("guest.plusOne")} <span className="normal-case opacity-70">{t("guest.plusOne.their")}</span></span>
                      <input
                        value={plusOne} onChange={(e) => setPlusOne(e.target.value)}
                        placeholder={t("guest.plusOne.ph")}
                        className="w-full rounded-xl border bg-transparent px-4 py-3 text-body placeholder:opacity-40 focus:outline-none focus:ring-2"
                        style={{ borderColor: `${colors.accent}55` }}
                      />
                    </label>
                    {plusOne.trim() && cfg.meal && (
                      <div className="mt-3">
                        <p className="mb-1.5 text-caption font-extrabold uppercase tracking-label opacity-60">{t("guest.plusOneMeal", { name: plusOne.trim().split(" ")[0] })}</p>
                        <div className="flex flex-wrap gap-1.5">
                          {menu.map((m) => (
                            <button key={m} type="button" onClick={() => setPlusOneMeal(m)} aria-pressed={plusOneMeal === m}
                              className={`rounded-full border px-3.5 py-1.5 text-caption font-bold transition cursor-pointer ${plusOneMeal === m ? "" : "opacity-55 hover:opacity-90"}`}
                              style={plusOneMeal === m ? { background: colors.ink, color: colors.bg, borderColor: colors.ink } : { borderColor: `${colors.accent}55` }}>
                              {mealLabel(m)}
                            </button>
                          ))}
                        </div>
                      </div>
                    )}
                  </motion.div>
                )}

                {asks && answer === "yes" && <ReplyQuestions asks={asks} value={asked} onChange={setAsked} colors={colors} t={t} />}

                {cfg.notes && (
                  <label className="mt-4 block">
                    <span className="mb-1.5 block text-caption font-extrabold uppercase tracking-label opacity-60">{t("guest.note")}</span>
                    <textarea value={note} onChange={(e) => setNote(e.target.value)} rows={2} placeholder={t("guest.note.ph")}
                      className="w-full rounded-xl border bg-transparent px-4 py-3 text-body placeholder:opacity-40 focus:outline-none focus:ring-2"
                      style={{ borderColor: `${colors.accent}55` }} />
                  </label>
                )}

                {pub && (
                  <div className="mt-6">
                    <Turnstile ref={turnstile} onToken={setHuman} onUnavailable={() => setCheckUnavailable(true)} />
                    {checkUnavailable && (
                      <p role="alert" className="mt-2 text-center text-caption font-semibold opacity-70">
                        {t("guest.check.failed")}
                      </p>
                    )}
                  </div>
                )}

                <button
                  type="submit"
                  disabled={sending || waiting}
                  aria-busy={sending || waiting}
                  className="mt-6 w-full rounded-full py-3.5 text-body font-extrabold transition-all duration-300 hover:brightness-110 active:scale-[0.98] cursor-pointer disabled:cursor-wait disabled:opacity-70 disabled:hover:brightness-100"
                  style={{ background: colors.ink, color: colors.bg }}
                >
                  {sending || waiting ? (
                    <>
                      <Loader2 size={15} className="mr-1.5 inline animate-spin" /> {t("guest.sending")}
                    </>
                  ) : (
                    <>
                      {t("guest.send")} <Heart size={13} className="ml-1 inline" fill="currentColor" />
                    </>
                  )}
                </button>
              </motion.form>
            ) : (
              <motion.div key="done" initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} transition={{ type: "spring", stiffness: 240, damping: 20 }} className="py-6 text-center">
                <motion.span
                  initial={{ scale: 0 }} animate={{ scale: 1 }} transition={{ delay: 0.1, type: "spring", stiffness: 300, damping: 13 }}
                  className="inline-flex h-16 w-16 items-center justify-center rounded-full"
                  style={{ background: `${colors.accent}22` }}
                >
                  {done === "yes" ? <Heart size={30} style={{ color: colors.accent }} fill={colors.accent} /> : <Check size={28} style={{ color: colors.accent }} strokeWidth={2.6} />}
                </motion.span>
                <h2 className="mt-4 font-display text-3xl">{done === "yes" ? t("guest.done.yes") : t("guest.done.no")}</h2>
                <p className="mx-auto mt-2 max-w-sm text-body leading-relaxed opacity-75">
                  {done === "yes"
                    ? [
                        plusOne.trim()
                          ? t("guest.done.seatPlus", { name: name.split(" ")[0], plus: plusOne.trim().split(" ")[0] })
                          : t("guest.done.seat", { name: name.split(" ")[0] }),
                        cfg.meal && meal ? t("guest.done.meal", { meal: mealLabel(meal) }) : "",
                        t("guest.done.moon", { couple: names.split("&")[0]?.trim() ?? "" }),
                      ].filter(Boolean).join(" ")
                    : t("guest.done.noBody")}
                </p>
                <button onClick={() => { setDone(null); setAnswer(null); setNote(""); setPlusOne(""); setPlusOneMeal(null); setAsked(NO_ANSWERS); }} className="mt-5 text-caption font-bold underline-offset-4 hover:underline cursor-pointer" style={{ color: colors.accent }}>
                  {t("guest.change")}
                </button>
              </motion.div>
            )}
          </AnimatePresence>
        </motion.section>
        )}

        {know && <GoodToKnow info={know} colors={colors} serif={serif} t={t} />}

        {gifts.length > 0 && (
          <motion.section
            initial={reduced ? false : { opacity: 0, y: 36 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-60px" }}
            transition={{ duration: 0.9, ease: [0.22, 1, 0.36, 1] }}
            className="mt-12 px-1 text-center"
            aria-label={t("guest.registry")}
          >
            <h2 className="text-[1.9rem] leading-tight sm:text-[2.2rem]" style={{ fontWeight: serif ? 500 : 700 }}>{t("guest.registry")}</h2>
            <p className="mx-auto mt-2 max-w-sm text-body leading-relaxed opacity-70">
              {t("guest.registry.body")}
            </p>
            <ul className="mx-auto mt-6 max-w-md text-left">
              {gifts.map((g, i) => (
                <li key={`${g.name}-${i}`} className="flex items-baseline gap-4 py-3.5" style={{ borderTop: `1px solid ${colors.accent}33`, ...(i === gifts.length - 1 ? { borderBottom: `1px solid ${colors.accent}33` } : {}) }}>
                  <span className={`min-w-0 flex-1 ${g.given ? "opacity-55" : ""}`}>
                    <span className="block text-body">{g.name}</span>
                    {g.store && <span className="block text-caption opacity-60">{g.store}</span>}
                  </span>
                  {g.given ? (
                    <span className="shrink-0 text-caption italic opacity-60">{t("guest.given")}</span>
                  ) : g.url ? (
                    <a href={g.url} target="_blank" rel="noopener noreferrer" aria-label={t("guest.viewItem", { name: g.name })}
                      className="shrink-0 text-caption underline underline-offset-4" style={{ textDecorationColor: colors.accent }}>{t("guest.view")}</a>
                  ) : null}
                </li>
              ))}
            </ul>
          </motion.section>
        )}

        <p className="mt-8 flex items-center justify-center gap-2 text-center text-eyebrow font-bold uppercase tracking-label-x opacity-45">
          <Sparkles size={11} /> {t("guest.made")} · {siteHost()}
        </p>
      </main>
    </div>
  );
}

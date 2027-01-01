/**
 * The invitation as a guest sees it, full screen, from the planner.
 */
import { useEffect, useMemo, useRef, useState } from "react";
import { motion } from "framer-motion";
import { Heart, Monitor, Play, Smartphone, Sparkles, StopCircle, Tablet, X } from "lucide-react";
import { mealName } from "../../lib/menu";
import { fmtDate, seedTemplates } from "../../lib/data";
import { IMAGES } from "../../lib/images";
import { useApp } from "../../lib/store";
import { usePrefersReducedMotion } from "../../lib/hooks";
import { useChimeLoop } from "../../lib/sound";
import { DesignFrame, Pill, SafeImg } from "../ui";
import type { CustomTemplate } from "../../lib/data";
import { useT } from "../../lib/i18n";
import { resolveColors } from "./InviteArt";
import { goodToKnowOf, menuOf, questionsOf } from "../../../api/_lib/guestDetails";
import { GoodToKnow, NO_ANSWERS, ReplyQuestions, type AskState } from "../GuestDetails";
import { can } from "../../lib/plans";

/* ------------------------------ live preview experience ------------------------------ */

export function LivePreview({ onClose }: { onClose: () => void }) {
  const { db } = useApp();
  const { t } = useT();
  const menu = menuOf(db.invitation.designData?.menu);
  const template = seedTemplates.find((x) => x.id === db.invitation.templateId) ?? seedTemplates[0];
  const colors = resolveColors(template, db.invitation.colors);
  const serif = db.invitation.fontSerif ?? template.serif;
  const animated = db.plan === "luxe";
  const reduced = usePrefersReducedMotion();
  const [device, setDevice] = useState<"mobile" | "tablet" | "desktop">("desktop");
  const [rsvpState, setRsvpState] = useState<"idle" | "done">("idle");
  const [attending, setAttending] = useState<"yes" | "no" | null>(null);
  const [meal, setMeal] = useState<string | null>(null);
  const [asked, setAsked] = useState<AskState>(NO_ANSWERS);
  const asks = can(db.plan, "rsvpDetails") ? questionsOf(db.invitation.designData?.questions) : null;
  const know = goodToKnowOf(db.invitation.designData?.goodToKnow);
  const [countdown, setCountdown] = useState({ d: 0, h: 0, m: 0, s: 0 });
  const activeCustom = db.customTemplates.find((c) => c.id === db.invitation.templateId) ?? null;
  const musicCfg = db.invitation.music;
  const hasUpload = musicCfg.track === "upload" && !!musicCfg.uploadUrl;
  const { playing, start, stop } = useChimeLoop(musicCfg.track === "upload" ? "serene" : musicCfg.track);
  const audioRef = useRef<HTMLAudioElement>(null);
  const [uploadPlaying, setUploadPlaying] = useState(false);

  const toggleMusic = () => {
    if (hasUpload && audioRef.current) {
      if (uploadPlaying) { audioRef.current.pause(); setUploadPlaying(false); }
      else { audioRef.current.currentTime = 0; void audioRef.current.play().catch(() => {}); setUploadPlaying(true); }
      return;
    }
    if (playing) stop(); else start();
  };

  const target = useMemo(() => new Date(db.wedding.date).getTime(), [db.wedding.date]);
  useEffect(() => {
    const tick = () => {
      const diff = Math.max(0, target - Date.now());
      setCountdown({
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

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    document.addEventListener("keydown", onKey);
    const prev = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => { document.removeEventListener("keydown", onKey); document.body.style.overflow = prev; };
  }, [onClose]);

  const width = device === "mobile" ? "w-[360px]" : device === "tablet" ? "w-[640px]" : "w-full max-w-[980px]";
  const fontFamily = serif ? "'Playfair Display', Georgia, serif" : "'Nunito Sans', sans-serif";

  return (
    <motion.div
      className="tf-keep fixed inset-0 z-[85] overflow-y-auto bg-ink/80 backdrop-blur-md"
      initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0, pointerEvents: "none" }}
      role="dialog" aria-modal="true" aria-label={t("inv.live")}
    >
      <div className="sticky top-0 z-20 flex items-center justify-center gap-2 border-b border-cream/10 bg-ink/85 px-4 py-3 backdrop-blur">
        <Pill tone="gold"><Sparkles size={11} /> {t("inv.live.badge")}</Pill>
        <div className="mx-2 flex rounded-full bg-cream/10 p-1">
          {([["mobile", Smartphone], ["tablet", Tablet], ["desktop", Monitor]] as const).map(([d, Icon]) => (
            <button key={d} onClick={() => setDevice(d)} aria-label={t(`inv.live.${d}`)} className={`rounded-full p-2 transition cursor-pointer ${device === d ? "bg-cream text-ink" : "text-cream/60 hover:text-cream"}`}>
              <Icon size={14} />
            </button>
          ))}
        </div>
        <button
          onClick={toggleMusic}
          aria-label={playing || uploadPlaying ? t("inv.live.stop") : t("inv.live.play")}
          className={`inline-flex items-center gap-1.5 rounded-full px-3.5 py-2 text-[0.72rem] font-bold transition cursor-pointer ${playing || uploadPlaying ? "bg-blush text-ink" : "bg-cream/10 text-cream hover:bg-cream/20"}`}
        >
          {playing || uploadPlaying ? <StopCircle size={13} /> : <Play size={13} />}
          {playing || uploadPlaying ? t("inv.live.musicOn") : hasUpload ? t("inv.live.playSong", { name: musicCfg.uploadName ?? "" }) : t("inv.live.play")}
        </button>
        <button onClick={onClose} aria-label={t("inv.live.close")} className="ml-2 rounded-full bg-cream/10 p-2 text-cream transition hover:bg-cream/25 cursor-pointer">
          <X size={15} />
        </button>
      </div>

      <div className="flex justify-center px-4 py-8">
        <div className={`${width} transition-all duration-500 overflow-hidden rounded-[1.4rem] shadow-glass`}>
          <div style={{ background: colors.bg, color: colors.ink, fontFamily }}>
            {/* hero reveal */}
            {activeCustom ? (
              <CustomHero custom={activeCustom} colors={colors} countdown={countdown} reduced={reduced} />
            ) : (
            <div className="relative flex min-h-[420px] flex-col items-center justify-center overflow-hidden px-8 py-20 text-center">
              {animated && !reduced && (
                <div className="pointer-events-none absolute inset-0" aria-hidden="true">
                  {[8, 22, 38, 55, 70, 86, 94].map((left, i) => (
                    <span key={left} className="inv-petal" style={{ left: `${left}%`, animationDuration: `${7 + i * 1.6}s`, animationDelay: `${i}s` }} />
                  ))}
                </div>
              )}
              <motion.div initial={reduced ? false : { opacity: 0, scale: 0.7, filter: "blur(8px)" }} animate={{ opacity: 1, scale: 1, filter: "blur(0px)" }} transition={{ duration: 1.1, ease: [0.22, 1, 0.36, 1] }}>
                <p className="text-[0.62rem] font-extrabold uppercase tracking-[0.5em]" style={{ color: colors.accent }}>{t("inv.live.families")}</p>
                <h2 className="mt-5 text-5xl leading-[1.05] sm:text-6xl" style={{ fontWeight: serif ? 600 : 800 }}>
                  {db.invitation.names.split("&")[0]?.trim()} <em style={{ color: colors.accent }}>&</em> {db.invitation.names.split("&")[1]?.trim()}
                </h2>
                <p className="mt-5 text-[0.95rem] tracking-wide opacity-80">{fmtDate(db.wedding.date)} · {db.wedding.venue}</p>
              </motion.div>

              {/* countdown */}
              <motion.div
                initial={reduced ? false : { opacity: 0, y: 24 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.5, duration: 0.8 }}
                className="mt-10 flex gap-3 sm:gap-5"
                aria-label={t("inv.live.countdown")}
              >
                {[[t("inv.cd.days"), countdown.d], [t("inv.cd.hrs"), countdown.h], [t("inv.cd.min"), countdown.m], [t("inv.cd.sec"), countdown.s]].map(([label, v]) => (
                  <div key={label as string} className="w-16 rounded-2xl border px-2 py-3 sm:w-20" style={{ borderColor: `${colors.accent}55`, background: `${colors.accent}0F` }}>
                    <p className="font-display text-2xl tabular-nums sm:text-3xl">{String(v).padStart(2, "0")}</p>
                    <p className="text-[0.58rem] font-extrabold uppercase tracking-[0.2em] opacity-60">{label}</p>
                  </div>
                ))}
              </motion.div>
            </div>
            )}

            {/* slideshow */}
            <div className="grid gap-1 sm:grid-cols-2">
              {[IMAGES.couple, IMAGES.hands].map((src, i) => (
                <motion.div
                  key={src} className="relative h-56 overflow-hidden sm:h-72"
                  initial={reduced ? false : { opacity: 0 }} whileInView={{ opacity: 1 }} viewport={{ once: true }} transition={{ duration: 1, delay: i * 0.25 }}
                >
                  <SafeImg src={src} alt={t("inv.live.photoAlt", { names: db.invitation.names, n: i + 1 })} className="h-full w-full object-cover transition-transform duration-[3s] hover:scale-105" />
                </motion.div>
              ))}
            </div>

            {/* details + rsvp */}
            <div className="grid gap-8 px-8 py-14 text-center sm:grid-cols-2 sm:px-14">
              <motion.div initial={reduced ? false : { opacity: 0, y: 26 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ duration: 0.8 }}>
                <p className="text-[0.62rem] font-extrabold uppercase tracking-[0.35em]" style={{ color: colors.accent }}>{t("inv.live.details")}</p>
                <h3 className="mt-3 font-display text-2xl">{t("inv.live.ceremony")}</h3>
                <p className="mt-2 text-[0.88rem] leading-relaxed opacity-75">{t("inv.live.detailsBody", { place: [db.wedding.venue, db.wedding.location].filter(Boolean).join(" · ") })}</p>
              </motion.div>

              <motion.div initial={reduced ? false : { opacity: 0, y: 26 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ duration: 0.8, delay: 0.15 }}>
                <p className="text-[0.62rem] font-extrabold uppercase tracking-[0.35em]" style={{ color: colors.accent }}>{t("inv.art.rsvp")}</p>
                {rsvpState === "done" ? (
                  <motion.div initial={{ scale: 0.8, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} transition={{ type: "spring", stiffness: 260, damping: 18 }} className="mt-4 rounded-2xl border px-6 py-8" style={{ borderColor: `${colors.accent}66` }}>
                    <motion.span initial={{ scale: 0 }} animate={{ scale: 1 }} transition={{ delay: 0.15, type: "spring", stiffness: 300, damping: 14 }} className="inline-block">
                      <Heart size={34} style={{ color: colors.accent }} fill={colors.accent} />
                    </motion.span>
                    <p className="mt-3 font-display text-xl">{attending === "yes" ? t("guest.done.yes") : t("guest.done.no")}</p>
                    <p className="mt-1 text-[0.8rem] opacity-70">{attending === "yes" && meal ? t("inv.live.saved", { meal: mealName(meal, t) }) : t("inv.live.thanks")}</p>
                  </motion.div>
                ) : (
                  <div className="mt-4 rounded-2xl border px-6 py-6 text-left" style={{ borderColor: `${colors.accent}44`, background: `${colors.accent}0A` }}>
                    <p className="text-[0.82rem] font-bold">{t("guest.join")}</p>
                    <div className="mt-2 flex gap-2">
                      {(["yes", "no"] as const).map((v) => (
                        <button key={v} onClick={() => setAttending(v)} className={`rounded-full border px-4 py-1.5 text-[0.78rem] font-bold transition cursor-pointer ${attending === v ? "" : "opacity-55 hover:opacity-90"}`} style={attending === v ? { background: colors.ink, color: colors.bg, borderColor: colors.ink } : { borderColor: `${colors.accent}66` }}>
                          {v === "yes" ? t("guest.yes") : t("guest.no")}
                        </button>
                      ))}
                    </div>
                    {db.invitation.meal && can(db.plan, "rsvpDetails") && menu.length > 0 && attending === "yes" && (
                      <div className="mt-3">
                        <p className="text-[0.74rem] font-bold opacity-80">{t("guest.meal")}</p>
                        <div className="mt-1.5 flex flex-wrap gap-1.5">
                          {menu.map((m) => (
                            <button key={m} onClick={() => setMeal(m)} className={`rounded-full border px-3 py-1 text-[0.7rem] font-bold transition cursor-pointer ${meal === m ? "" : "opacity-55 hover:opacity-90"}`} style={meal === m ? { background: colors.accent, color: colors.bg, borderColor: colors.accent } : { borderColor: `${colors.accent}55` }}>
                              {mealName(m, t)}
                            </button>
                          ))}
                        </div>
                      </div>
                    )}
                    {asks && attending === "yes" && <ReplyQuestions asks={asks} value={asked} onChange={setAsked} colors={colors} t={t} />}
                    {db.invitation.notes && (
                      <textarea placeholder={t("inv.live.note.ph")} className="mt-3 w-full rounded-xl border bg-transparent px-3 py-2 text-[0.8rem] placeholder:opacity-50 focus:outline-none" style={{ borderColor: `${colors.accent}44` }} aria-label={t("guest.note")} />
                    )}
                    <button
                      disabled={!attending}
                      onClick={() => setRsvpState("done")}
                      className="mt-4 w-full rounded-full py-2.5 text-[0.82rem] font-bold transition disabled:opacity-40 cursor-pointer"
                      style={{ background: colors.ink, color: colors.bg }}
                    >
                      {t("guest.send")}
                    </button>
                  </div>
                )}
              </motion.div>
            </div>

            {know && <div className="-mt-12 px-8 pb-14 sm:px-14"><GoodToKnow info={know} colors={colors} serif={serif} t={t} /></div>}

            <p className="border-t px-8 py-6 text-center text-[0.7rem] tracking-[0.25em] opacity-50" style={{ borderColor: `${colors.accent}33` }}>
              {t("inv.live.madeWith", { host: window.location.host.toUpperCase() })}
            </p>
          </div>
        </div>
      </div>
      {hasUpload && <audio ref={audioRef} src={musicCfg.uploadUrl ?? undefined} loop onEnded={() => setUploadPlaying(false)} className="hidden" />}
    </motion.div>
  );
}

/* ------------------------------ custom hero (live preview) ------------------------------ */

function CustomHero({ custom, colors, countdown, reduced }: {
  custom: CustomTemplate;
  colors: { bg: string; ink: string; accent: string };
  countdown: { d: number; h: number; m: number; s: number };
  reduced: boolean;
}) {
  const { t } = useT();
  const units: [string, number][] = [[t("inv.cd.days"), countdown.d], [t("inv.cd.hrs"), countdown.h], [t("inv.cd.min"), countdown.m], [t("inv.cd.sec"), countdown.s]];
  if (custom.html) {
    return (
      <div>
        <motion.div initial={reduced ? false : { opacity: 0, scale: 0.98 }} animate={{ opacity: 1, scale: 1 }} transition={{ duration: 0.9, ease: [0.22, 1, 0.36, 1] }}>
          <DesignFrame html={custom.html} title={t("inv.live.custom", { name: custom.name })} className="h-[58vh] min-h-[420px] bg-white" />
        </motion.div>
        <div className="flex items-center justify-center gap-2 px-8 py-3 text-center" style={{ background: colors.bg, color: colors.ink }}>
          <Sparkles size={12} style={{ color: colors.accent }} />
          <p className="text-[0.72rem] font-bold tracking-wide opacity-75">{t("inv.live.explore")}</p>
        </div>
        <div className="flex justify-center px-8 py-8" style={{ background: colors.bg, color: colors.ink }}>
          <motion.div initial={reduced ? false : { opacity: 0, y: 24 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.4, duration: 0.8 }} className="flex gap-3 sm:gap-5" aria-label={t("inv.live.countdown")}>
            {units.map(([label, v]) => (
              <div key={label as string} className="w-16 rounded-2xl border px-2 py-3 text-center sm:w-20" style={{ borderColor: `${colors.accent}55`, background: `${colors.accent}0F` }}>
                <p className="font-display text-2xl tabular-nums sm:text-3xl">{String(v).padStart(2, "0")}</p>
                <p className="text-[0.58rem] font-extrabold uppercase tracking-[0.2em] opacity-60">{label}</p>
              </div>
            ))}
          </motion.div>
        </div>
      </div>
    );
  }
  return (
    <div>
      <motion.div initial={reduced ? false : { opacity: 0, scale: 0.98 }} animate={{ opacity: 1, scale: 1 }} transition={{ duration: 0.9, ease: [0.22, 1, 0.36, 1] }}>
        <img src={custom.dataUrl ?? ""} alt={t("inv.live.design", { name: custom.name })} className="w-full" />
      </motion.div>
      <div className="flex justify-center px-8 py-10" style={{ background: colors.bg, color: colors.ink }}>
        <motion.div
          initial={reduced ? false : { opacity: 0, y: 24 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.4, duration: 0.8 }}
          className="flex gap-3 sm:gap-5" aria-label={t("inv.live.countdown")}
        >
          {units.map(([label, v]) => (
            <div key={label as string} className="w-16 rounded-2xl border px-2 py-3 text-center sm:w-20" style={{ borderColor: `${colors.accent}55`, background: `${colors.accent}0F` }}>
              <p className="font-display text-2xl tabular-nums sm:text-3xl">{String(v).padStart(2, "0")}</p>
              <p className="text-[0.58rem] font-extrabold uppercase tracking-[0.2em] opacity-60">{label}</p>
            </div>
          ))}
        </motion.div>
      </div>
    </div>
  );
}

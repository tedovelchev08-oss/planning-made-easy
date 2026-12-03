import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import {
  Check, Compass, Copy, Eye, Heart, Image as ImageIcon, Instagram, LayoutTemplate, Link2, Loader2, Lock, Mail,
  MessageCircle, Monitor, Music, Palette, Play, Send, Share2, Smartphone, Sparkles, StopCircle, Tablet, Trash2, Type,
  UploadCloud, X,
} from "lucide-react";
import { Guest, MEALS, MUSIC_TRACKS, RsvpEntry, TEMPLATE_CATS, Template, bestGuestMatch, fmtDate, seedTemplates, timeAgo } from "../../lib/data";
import { IMAGES } from "../../lib/images";
import { useApp, usePrefersReducedMotion } from "../../lib/store";
import { FEATURES, PLANS, can, designOnPlan, formatPrice, guestLimit, type Feature } from "../../lib/plans";
import { useCurrency } from "../../lib/currency";
import { guestLink } from "../../lib/links";
import { MUSIC_TYPES, deleteMusic, deletePhoto, isUploadedPhoto, musicFileProblem, uploadMusic } from "../../lib/api";
import { PhotoUpload } from "./PhotoUpload";
import { Lining, Panel } from "./Panel";
import { Editable, joinNames, splitNames } from "./Editable";
import { studioEditPatch } from "./studioEdit";
import { gatePlanName, sendGate, sendableNow } from "../../lib/sendGate";
import { GuideField, GuideSwitch, InviteGuide, guideSeen, markGuideSeen, type GuideStep } from "./InviteGuide";
import { playChime, useChimeLoop } from "../../lib/sound";
import { DesignFrame, Field, Modal, Pill, PlanTag, SafeImg, inputCls } from "../ui";
import type { CustomTemplate } from "../../lib/data";
import { STUDIO_DESIGNS, designPath, studioDesignOf, tracksOf } from "../../../api/_lib/studioDesigns";
import { StudioDetails, StudioGallery, openStudioPreview, writePreview } from "./StudioDesigns";
import { track } from "../../lib/report";
import { useT } from "../../lib/i18n";

/* ------------------------------ palette & font presets ------------------------------ */

/** colour presets; names are inv.pal.<id> */
const PALETTES = [
  { id: "champagne", colors: { bg: "#FFF8F0", ink: "#332B31", accent: "#D4AF37" } },
  { id: "blush", colors: { bg: "#FFE7EC", ink: "#5C4F55", accent: "#E98BA0" } },
  { id: "sage", colors: { bg: "#E7F0E3", ink: "#3E4A38", accent: "#74996B" } },
  { id: "lavender", colors: { bg: "#EEE8F9", ink: "#4A4152", accent: "#A78BD4" } },
  { id: "noir", colors: { bg: "#332B31", ink: "#FFF8F0", accent: "#FFB5C2" } },
  { id: "ivory", colors: { bg: "#FFFFFF", ink: "#1E1A1D", accent: "#D4AF37" } },
];

/** built-in photos; names are inv.ph.<id> */
const PHOTO_CHOICES = [
  { id: "garden", src: IMAGES.invGarden },
  { id: "modern", src: IMAGES.invModern },
  { id: "editorial", src: IMAGES.invEditorial },
  { id: "couple", src: IMAGES.couple },
  { id: "hands", src: IMAGES.hands },
];

/* ------------------------------ invite artwork ------------------------------ */

function resolveColors(t: Template, cfgColors: { bg: string; ink: string; accent: string } | null) {
  return cfgColors ?? { bg: t.bg, ink: t.ink, accent: t.accent };
}

function Flourish({ accent, className, rotate = 0 }: { accent: string; className?: string; rotate?: number }) {
  return (
    <svg viewBox="0 0 60 60" className={className} style={{ transform: `rotate(${rotate}deg)` }} aria-hidden="true">
      <path d="M4 56 C 10 30, 30 10, 56 4" fill="none" stroke={accent} strokeWidth="1.4" />
      <path d="M14 52 C 20 34, 34 20, 52 14" fill="none" stroke={accent} strokeWidth="0.8" opacity="0.6" />
      <circle cx="56" cy="4" r="2" fill={accent} />
    </svg>
  );
}

/** what the planner passes to make the invitation editable in place */
export type InviteEdit = {
  set: (p: { names?: string; line1?: string; line2?: string; venueLine?: string }) => void;
  onDate: (isoDay: string) => void;
  onPhoto: () => void;
  onReplies: () => void;
  onAddReplies: () => void;
};

export function InviteArt({
  template, colors, serif, cfg, animated, dateIso, rsvpSlot, compact = false, edit,
}: {
  template: Template;
  colors: { bg: string; ink: string; accent: string };
  serif: boolean;
  cfg: { names: string; line1: string; line2: string; venueLine: string; rsvp: boolean; meal: boolean; notes: boolean; photo: string | null };
  animated: boolean;
  dateIso: string;
  rsvpSlot?: React.ReactNode;
  compact?: boolean;
  /** the planner's stage: words become editable, photo and replies open their sheets */
  edit?: InviteEdit;
}) {
  const { t } = useT();
  const [nameA, nameB] = splitNames(cfg.names);
  const fontFamily = serif ? "'Playfair Display', Georgia, serif" : "'Nunito Sans', sans-serif";
  const wrap = (children: React.ReactNode, delay = 0) =>
    animated ? (
      <motion.div initial={{ opacity: 0, y: 22 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.9, delay, ease: [0.22, 1, 0.36, 1] }}>
        {children}
      </motion.div>
    ) : (
      children
    );

  return (
    <div className="relative w-full overflow-hidden" style={{ background: colors.bg, color: colors.ink, fontFamily }}>
      {animated && (
        <div className="pointer-events-none absolute inset-0 overflow-hidden" aria-hidden="true">
          {[10, 25, 42, 60, 78, 90].map((left, i) => (
            <span key={left} className="inv-petal" style={{ left: `${left}%`, animationDuration: `${8 + i * 1.8}s`, animationDelay: `${i * 1.3}s` }} />
          ))}
        </div>
      )}

      <Flourish accent={colors.accent} className="absolute left-4 top-4 h-12 w-12 opacity-70" />
      <Flourish accent={colors.accent} className="absolute bottom-4 right-4 h-12 w-12 opacity-70" rotate={180} />

      <div className={`relative flex flex-col items-center px-8 text-center ${compact ? "py-10" : "py-14"}`}>
        {template.photo && cfg.photo ? (
          wrap(
            edit ? (
              <button type="button" onClick={edit.onPhoto} aria-label={t("inv.art.changePhoto")} className="pl-edit-photo mb-7 h-44 w-full max-w-[300px] overflow-hidden rounded-t-[999px] shadow-lg sm:h-56">
                <SafeImg src={cfg.photo} alt="" className="h-full w-full object-cover" />
                <span className="pl-edit-photo-tag">{t("inv.art.changePhoto.tag")}</span>
              </button>
            ) : (
              <div className="mb-7 h-44 w-full max-w-[300px] overflow-hidden rounded-t-[999px] shadow-lg sm:h-56">
                <SafeImg src={cfg.photo} alt={t("inv.art.photoAlt")} className="h-full w-full object-cover" />
              </div>
            ),
            0.05,
          )
        ) : template.photo && edit ? (
          <button type="button" onClick={edit.onPhoto} className="pl-add mb-7 h-44 w-full max-w-[300px] rounded-t-[999px] sm:h-56">{t("inv.art.addPhoto")}</button>
        ) : (
          wrap(
            <motion.span animate={animated ? { scale: [1, 1.12, 1] } : {}} transition={{ duration: 3.2, repeat: animated ? Infinity : 0 }} aria-hidden="true">
              <Heart size={compact ? 22 : 28} style={{ color: colors.accent }} fill={colors.accent} fillOpacity={0.25} />
            </motion.span>,
            0.05,
          )
        )}

        {wrap(<p className="text-[0.6rem] font-extrabold uppercase tracking-[0.4em]" style={{ color: colors.accent }}>{t("inv.art.weddingOf")}</p>, 0.15)}
        {wrap(
          <h3 data-guide="names" className={`mt-3 leading-[1.06] ${compact ? "text-3xl" : "text-4xl sm:text-[2.9rem]"}`} style={{ fontWeight: serif ? 600 : 800 }}>
            {edit ? <Editable value={nameA} onChange={(v) => edit.set({ names: joinNames(v, nameB) })} label={t("inv.art.firstName")} placeholder={t("inv.art.firstName")} /> : nameA}
            <span className="mx-2 inline-block align-middle font-display italic" style={{ color: colors.accent }}>&</span>
            {edit ? <Editable value={nameB} onChange={(v) => edit.set({ names: joinNames(nameA, v) })} label={t("inv.art.secondName")} placeholder={t("inv.art.secondName")} /> : nameB}
          </h3>,
          0.25,
        )}
        {wrap(<p data-guide="lines" className="mt-4 text-[0.82rem] tracking-wide opacity-80">{edit ? <Editable value={cfg.line1} onChange={(v) => edit.set({ line1: v })} label={t("inv.art.opening")} placeholder={t("inv.art.opening.ph")} /> : cfg.line1}</p>, 0.35)}
        {wrap(<p data-guide="lines" className="text-[0.82rem] tracking-wide opacity-80">{edit ? <Editable value={cfg.line2} onChange={(v) => edit.set({ line2: v })} label={t("inv.art.line")} placeholder={t("inv.art.line.ph")} /> : cfg.line2}</p>, 0.4)}

        {wrap(
          <div className="my-6 flex w-full max-w-[320px] items-center gap-4" aria-hidden="true">
            <span className="h-px flex-1" style={{ background: colors.accent, opacity: 0.5 }} />
            <span className="text-[0.68rem] font-extrabold tracking-[0.3em]" style={{ color: colors.accent }}>{t("inv.art.saveDate")}</span>
            <span className="h-px flex-1" style={{ background: colors.accent, opacity: 0.5 }} />
          </div>,
          0.5,
        )}

        {wrap(
          <p data-guide="day" className="font-display text-xl sm:text-2xl" style={{ fontStyle: "italic" }}>
            {edit ? (
              <label className="pl-edit-date">
                {fmtDate(dateIso, { month: "long", day: "numeric", year: "numeric" })}
                <input type="date" aria-label={t("inv.art.date")} value={dateIso.slice(0, 10)} onChange={(e) => e.target.value && edit.onDate(e.target.value)} />
              </label>
            ) : fmtDate(dateIso, { month: "long", day: "numeric", year: "numeric" })}
          </p>,
          0.58,
        )}
        {wrap(<p data-guide="day" className="mt-2 text-[0.85rem] font-semibold opacity-85">{edit ? <Editable value={cfg.venueLine} onChange={(v) => edit.set({ venueLine: v })} label={t("inv.art.venue")} placeholder={t("inv.art.venue.ph")} /> : cfg.venueLine}</p>, 0.64)}

        {edit && !cfg.rsvp && !rsvpSlot && (
          <button type="button" data-guide="rsvp" onClick={edit.onAddReplies} className="pl-add mt-8 w-full max-w-[380px] px-6 py-5">{t("inv.art.addReplies")}<small>{t("inv.art.addReplies.sub")}</small></button>
        )}
        {(cfg.rsvp || rsvpSlot) && (
          <div data-guide="rsvp" className="mt-8 w-full max-w-[380px]">
            {rsvpSlot ?? (
              wrap(
                <div
                  className={`rounded-2xl border px-6 py-5 ${edit ? "pl-edit-block" : ""}`}
                  style={{ borderColor: `${colors.accent}55`, background: `${colors.accent}0F` }}
                  {...(edit ? { role: "button", tabIndex: 0, "aria-label": t("inv.art.replySettings"), onClick: edit.onReplies, onKeyDown: (e: React.KeyboardEvent) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); edit.onReplies(); } } } : {})}
                >
                  <p className="text-[0.66rem] font-extrabold uppercase tracking-[0.26em]" style={{ color: colors.accent }}>{t("inv.art.kindlyReply")}</p>
                  <p className="mt-1.5 text-[0.8rem] opacity-75">{t("inv.art.replyBody")}</p>
                  <span className="mt-3 inline-flex cursor-pointer items-center gap-2 rounded-full px-5 py-2 text-[0.8rem] font-bold" style={{ background: colors.ink, color: colors.bg }}>
                    {t("inv.art.rsvp")} <Heart size={11} fill="currentColor" />
                  </span>
                  {cfg.meal && <p className="mt-2 text-[0.64rem] opacity-60">{t("inv.art.mealIncluded")}</p>}
                </div>,
                0.72,
              )
            )}
          </div>
        )}
      </div>
    </div>
  );
}

/* ------------------------------ live preview experience ------------------------------ */

function LivePreview({ onClose }: { onClose: () => void }) {
  const { db } = useApp();
  const { t } = useT();
  const mealName = (m: string) => (MEALS.includes(m) ? t(`meal.${MEALS.indexOf(m)}`) : m);
  const template = seedTemplates.find((x) => x.id === db.invitation.templateId) ?? seedTemplates[0];
  const colors = resolveColors(template, db.invitation.colors);
  const serif = db.invitation.fontSerif ?? template.serif;
  const animated = db.plan === "luxe";
  const reduced = usePrefersReducedMotion();
  const [device, setDevice] = useState<"mobile" | "tablet" | "desktop">("desktop");
  const [rsvpState, setRsvpState] = useState<"idle" | "done">("idle");
  const [attending, setAttending] = useState<"yes" | "no" | null>(null);
  const [meal, setMeal] = useState(MEALS[0]);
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
      className="fixed inset-0 z-[85] overflow-y-auto bg-ink/80 backdrop-blur-md"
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
                    <p className="mt-1 text-[0.8rem] opacity-70">{attending === "yes" ? t("inv.live.saved", { meal: mealName(meal) }) : t("inv.live.thanks")}</p>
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
                    {db.invitation.meal && attending === "yes" && (
                      <div className="mt-3">
                        <p className="text-[0.74rem] font-bold opacity-80">{t("guest.meal")}</p>
                        <div className="mt-1.5 flex flex-wrap gap-1.5">
                          {MEALS.map((m) => (
                            <button key={m} onClick={() => setMeal(m)} className={`rounded-full border px-3 py-1 text-[0.7rem] font-bold transition cursor-pointer ${meal === m ? "" : "opacity-55 hover:opacity-90"}`} style={meal === m ? { background: colors.accent, color: colors.bg, borderColor: colors.accent } : { borderColor: `${colors.accent}55` }}>
                              {mealName(m)}
                            </button>
                          ))}
                        </div>
                      </div>
                    )}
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

/* ------------------------------ main module ------------------------------ */

export default function Invitations() {
  const { db, patch, toast, openUpgrade, mode, weddingId } = useApp();
  /** t names a template here, so translation is tr */
  const { t: tr } = useT();
  const [cat, setCat] = useState<string>("all");
  const [device, setDevice] = useState<"desktop" | "tablet" | "mobile">("desktop");
  const [live, setLive] = useState(false);
  const [importOpen, setImportOpen] = useState(false);
  const reduced = usePrefersReducedMotion();

  const cfg = db.invitation;
  const activeCustom = db.customTemplates.find((c) => c.id === cfg.templateId) ?? null;
  const isHtmlDesign = !!activeCustom?.html;
  /** one of the owner's own designs (Block 18): a page of its own, previewed in its own tab */
  const studio = studioDesignOf(cfg.templateId);

  // an open preview tab follows the couple's edits (luma-bridge.js reloads on change)
  useEffect(() => { if (studio) writePreview(db, studio); }, [studio, db]);
  const template = seedTemplates.find((t) => t.id === cfg.templateId) ?? seedTemplates[0];
  const colors = resolveColors(template, cfg.colors);
  const serif = cfg.fontSerif ?? template.serif;
  const isLuxeTemplate = !!template.luxe;
  const luxeUnlocked = can(db.plan, "premiumDesigns");
  // every design can be tried, moving, with the couple's own details; guests see it once it's on their plan
  const animated = isLuxeTemplate;
  /** a design that isn't on this plan yet: it can be tried, not sent */
  const designLocked = (t: Template) => !designOnPlan(db.plan, t);
  /** what's on the invitation that the plan doesn't send yet (a design, own colours or photo) */
  const gate = sendGate(db);
  const gateWhat = gate ? (gate.design ? tr("inv.gate.design", { name: gate.design }) : tr("inv.gate.look")) : "";

  const setCfg = (p: Partial<typeof cfg>) => patch({ invitation: { ...cfg, ...p } });
  /** a change only paid plans make: applies it, or explains the upgrade */
  const setPaid = (feature: Feature, p: Partial<typeof cfg>) => (can(db.plan, feature) ? setCfg(p) : openUpgrade(feature));

  const templates = useMemo(() => seedTemplates.filter((t) => cat === "all" || t.cat === cat), [cat]);

  const choose = (t: Template) => {
    // an uploaded photo is kept across designs (its file would otherwise be orphaned)
    const own = isUploadedPhoto(cfg.photo) ? cfg.photo : null;
    setCfg({ templateId: t.id, colors: null, fontSerif: null, photo: t.photo ? cfg.photo ?? t.photo : own });
    toast(tr("inv.toast.design", { name: t.name }), designLocked(t) ? tr("inv.toast.tryIt", { plan: t.luxe ? PLANS.luxe.name : PLANS.celebration.name }) : tr("inv.toast.clickWords"));
  };


  const [sheet, setSheet] = useState<string | null>(null);

  /* a studio design on the stage is edited on the design itself: luma-bridge.js
     posts each change here, from this page's own frame only */
  const stageFrame = useRef<HTMLIFrameElement>(null);
  const latest = useRef({ db, studio });
  latest.current = { db, studio };
  useEffect(() => {
    const onMessage = (e: MessageEvent) => {
      if (e.origin !== window.location.origin || e.source !== stageFrame.current?.contentWindow) return;
      const msg = e.data as { type?: string; key?: string; value?: unknown } | null;
      const { db: now, studio: design } = latest.current;
      if (!msg || msg.type !== "twofold:edit" || typeof msg.key !== "string" || !design) return;
      const change = studioEditPatch(now, design, msg.key, msg.value);
      if (change) patch(change);
    };
    window.addEventListener("message", onMessage);
    return () => window.removeEventListener("message", onMessage);
  }, [patch]);

  /* editing on the invitation itself: the same fields as the Wording sheet */
  const inviteEdit: InviteEdit = {
    set: (p) => setCfg(p),
    onDate: (day) => {
      // keep the time of day; only the day changes
      const time = db.wedding.date.length > 10 ? db.wedding.date.slice(10) : "";
      patch({ wedding: { ...db.wedding, date: day + time } });
    },
    onPhoto: () => setSheet("photo"),
    onReplies: () => setSheet("replies"),
    onAddReplies: () => setCfg({ rsvp: true }),
  };

  /* the first-time walk-through (A + C, step 4): offered once per wedding on
     this device, for the designs the couple can write on; "Guide me" in the
     bar opens it again */
  const guidable = !activeCustom;
  const [guiding, setGuiding] = useState(() => guidable && !guideSeen(weddingId));
  const stageFloor = useRef<HTMLDivElement>(null);
  const pointing = useRef<string[]>([]);
  const closeGuide = useCallback(() => {
    markGuideSeen(weddingId);
    setGuiding(false);
  }, [weddingId]);
  const point = useCallback((keys: string[], smooth = true) => {
    pointing.current = keys;
    const isStudio = !!latest.current.studio;
    // a studio design is pointed at by the bridge inside its frame
    stageFrame.current?.contentWindow?.postMessage({ type: "twofold:guide", keys, smooth }, window.location.origin);
    const floor = stageFloor.current;
    if (!floor) return;
    floor.classList.toggle("pl-guiding", keys.length > 0 && !isStudio);
    let firstHere: HTMLElement | null = null;
    floor.querySelectorAll<HTMLElement>("[data-guide]").forEach((el) => {
      const here = keys.includes(el.dataset.guide ?? "");
      el.classList.toggle("pl-guide-here", here);
      if (here && !firstHere) firstHere = el;
    });
    const target = isStudio ? floor : firstHere;
    if (target && keys.length) {
      const narrow = window.innerWidth < 1024;
      (target as HTMLElement).scrollIntoView({ block: narrow || isStudio ? "start" : "center", behavior: smooth && !reduced ? "smooth" : "auto" });
    }
  }, [reduced]);
  useEffect(() => { if (!guiding) point([]); }, [guiding, point]);
  // the frame reloads as the couple types: point again once it's back
  useEffect(() => {
    const onReady = (e: MessageEvent) => {
      if (e.origin !== window.location.origin || e.source !== stageFrame.current?.contentWindow) return;
      if ((e.data as { type?: string } | null)?.type === "twofold:ready" && pointing.current.length) {
        stageFrame.current?.contentWindow?.postMessage({ type: "twofold:guide", keys: pointing.current, smooth: false }, window.location.origin);
      }
    };
    window.addEventListener("message", onReady);
    return () => window.removeEventListener("message", onReady);
  }, []);

  const studioSet = (key: string) => (v: string) => {
    if (!studio) return;
    const change = studioEditPatch(db, studio, key, v);
    if (change) patch(change);
  };
  const [nameA, nameB] = studio ? [db.wedding.partnerA ?? "", db.wedding.partnerB ?? ""] : splitNames(cfg.names);
  const guideSteps: GuideStep[] = [
    {
      id: "names",
      question: tr("inv.g.names.q"),
      help: tr("inv.g.names.help"),
      point: studio ? ["partner1", "partner2"] : ["names"],
      body: (
        <>
          <GuideField label={tr("inv.art.firstName")} value={nameA} maxLength={40} onChange={studio ? studioSet("partner1") : (v) => setCfg({ names: joinNames(v, nameB) })} />
          <GuideField label={tr("inv.art.secondName")} value={nameB} maxLength={40} onChange={studio ? studioSet("partner2") : (v) => setCfg({ names: joinNames(nameA, v) })} />
        </>
      ),
    },
    ...(studio ? [] : [{
      id: "lines",
      question: tr("inv.g.lines.q"),
      help: tr("inv.g.lines.help"),
      point: ["lines"],
      body: (
        <>
          <GuideField label={tr("inv.art.opening")} value={cfg.line1} placeholder={tr("inv.art.opening.ph")} onChange={(v) => setCfg({ line1: v })} />
          <GuideField label={tr("inv.art.line")} value={cfg.line2} placeholder={tr("inv.art.line.ph")} onChange={(v) => setCfg({ line2: v })} />
        </>
      ),
    }]),
    {
      id: "day",
      question: tr("inv.g.day.q"),
      help: studio ? tr("inv.g.day.helpStudio") : tr("inv.g.day.help"),
      point: studio ? ["venueName", "venueAddress"] : ["day"],
      body: (
        <>
          <GuideField label={tr("inv.f.date")} type="date" value={db.wedding.date.slice(0, 10)} onChange={inviteEdit.onDate} />
          {studio ? (
            <>
              <GuideField label={tr("inv.art.venue")} value={db.wedding.venue ?? ""} placeholder="Villa Cimbrone" onChange={studioSet("venueName")} />
              <GuideField label={tr("inv.f.address")} value={db.wedding.location ?? ""} placeholder="Via Santa Chiara 26, Ravello" onChange={studioSet("venueAddress")} />
            </>
          ) : (
            <GuideField label={tr("inv.art.venue")} value={cfg.venueLine} placeholder={tr("inv.art.venue.ph")} onChange={(v) => setCfg({ venueLine: v })} />
          )}
        </>
      ),
    },
    ...(studio ? [{
      id: "story",
      question: tr("inv.g.story.q"),
      help: tr("inv.g.story.help"),
      point: ["story1", "story", "storyHeadline"],
      body: <GuideField label={tr("inv.f.story")} multiline value={cfg.designData?.story1 ?? ""} placeholder={tr("inv.f.story.ph")} onChange={studioSet("story1")} />,
    }] : []),
    {
      id: "replies",
      question: tr("inv.g.replies.q"),
      help: tr("inv.g.replies.help"),
      point: ["rsvp"],
      body: <GuideSwitch label={studio ? tr("inv.replyForm") : tr("inv.replyButton")} on={cfg.rsvp} onToggle={() => setCfg({ rsvp: !cfg.rsvp })} />,
    },
    {
      id: "share",
      question: tr("inv.g.share.q"),
      help: tr("inv.g.share.help"),
      point: [],
    },
  ];

  /* what each tool in the floating bar opens */
  const wordingBody = studio ? <StudioDetails cfg={cfg} setCfg={setCfg} design={studio} /> : isHtmlDesign ? (
            <Panel title={tr("inv.own.title")}>
              <p className="text-[14px] leading-relaxed text-[var(--pl-ink-2)]">
                {tr("inv.own.body")}
              </p>
            </Panel>
  ) : (
          <Panel title={tr("inv.wording")}>
            <div className="space-y-3.5">
              <Field label={tr("inv.f.names")}><input className={inputCls} value={cfg.names} onChange={(e) => setCfg({ names: e.target.value })} /></Field>
              <Field label={tr("inv.art.opening")}><input className={inputCls} value={cfg.line1} onChange={(e) => setCfg({ line1: e.target.value })} /></Field>
              <Field label={tr("inv.art.line")}><input className={inputCls} value={cfg.line2} onChange={(e) => setCfg({ line2: e.target.value })} /></Field>
              <Field label={tr("inv.f.venueLine")}><input className={inputCls} value={cfg.venueLine} onChange={(e) => setCfg({ venueLine: e.target.value })} /></Field>
            </div>
          </Panel>
  );
  const coloursBody = studio || isHtmlDesign ? null : (
          <Panel title={tr("inv.colours.title")} aside={!can(db.plan, "customize") ? <PlanTag plan="celebration" /> : undefined}>
            <div className="flex flex-wrap gap-3">
              <button onClick={() => setCfg({ colors: null })} aria-label={tr("inv.colours.own")} aria-pressed={cfg.colors === null}
                className={`h-9 w-9 rounded-full transition cursor-pointer ${cfg.colors === null ? "ring-2 ring-[var(--pl-bronze)] ring-offset-2 ring-offset-[var(--pl-card)]" : "ring-1 ring-[var(--pl-line)] hover:ring-[rgb(28_26_23/.35)]"}`}
                style={{ background: `linear-gradient(135deg, ${template.bg} 50%, ${template.accent} 50%)` }} />
              {PALETTES.map(({ id, colors: p }) => {
                const on = !!cfg.colors && cfg.colors.bg === p.bg && cfg.colors.accent === p.accent;
                const name = tr(`inv.pal.${id}`);
                return (
                  <button key={id} onClick={() => setCfg({ colors: p })} aria-label={tr("inv.colours.named", { name })} aria-pressed={on} title={name}
                    className={`h-9 w-9 rounded-full transition cursor-pointer ${on ? "ring-2 ring-[var(--pl-bronze)] ring-offset-2 ring-offset-[var(--pl-card)]" : "ring-1 ring-[var(--pl-line)] hover:ring-[rgb(28_26_23/.35)]"}`}
                    style={{ background: `linear-gradient(135deg, ${p.bg} 45%, ${p.accent} 45%)` }} />
                );
              })}
            </div>
            <div className="pl-seg mt-5 flex w-full" role="group" aria-label={tr("inv.lettering")}>
              <button onClick={() => setCfg({ fontSerif: true })} aria-pressed={serif} className="flex-1">{tr("inv.serif")}</button>
              <button onClick={() => setCfg({ fontSerif: false })} aria-pressed={!serif} className="flex-1">{tr("inv.sans")}</button>
            </div>
          </Panel>
  );
  const repliesBody = (
          <Panel title={tr("inv.replies")}>
            <div className="-my-1.5">
              {/* studio designs ask for names, party size and notes in their own form */}
              {(studio ? [["rsvp", tr("inv.replyForm")]] as const : [["rsvp", tr("inv.replyButton")], ["meal", tr("inv.mealChoice")], ["notes", tr("inv.noteToYou")]] as const).map(([key, label]) => {
                // what guests will actually see: meal and notes need Celebration
                const paid = key !== "rsvp";
                const on = cfg[key] && (!paid || can(db.plan, "rsvpDetails"));
                return (
                  <button key={key}
                    onClick={() => (paid ? setPaid("rsvpDetails", { [key]: !on } as Partial<typeof cfg>) : setCfg({ rsvp: !cfg.rsvp }))}
                    aria-pressed={on}
                    className="pl-row flex min-h-[48px] w-full items-center justify-between gap-3 py-2 text-left text-[14.5px] cursor-pointer">
                    <span className="flex flex-wrap items-center gap-x-3 gap-y-1">{label} {paid && !can(db.plan, "rsvpDetails") && <PlanTag plan="celebration" />}</span>
                    <span className="pl-switch" aria-hidden="true" />
                  </button>
                );
              })}
            </div>
          </Panel>
  );
  // a studio design without music (no player) has no song to upload either
  const musicBody = !studio || tracksOf(studio).length > 0 ? <LuxeStudio cfg={cfg} setCfg={setCfg} unlocked={luxeUnlocked} songOnly={!!studio} /> : null;
  const photoBody = !studio && template.photo ? (
            <Panel title={tr("inv.photo")} aside={!can(db.plan, "customize") ? <PlanTag plan="celebration" /> : undefined}>
              <div className="grid grid-cols-3 gap-2">
                {PHOTO_CHOICES.map((p) => (
                  <button key={p.id} onClick={() => {
                    // a built-in photo replaces an uploaded one, whose file is then removed
                    if (isUploadedPhoto(cfg.photo) && mode === "cloud" && weddingId) void deletePhoto(weddingId, cfg.photo).catch(() => {});
                    setCfg({ photo: p.src });
                  }} aria-label={tr("inv.photo.use", { name: tr(`inv.ph.${p.id}`) })} aria-pressed={cfg.photo === p.src} title={tr(`inv.ph.${p.id}`)}
                    className={`overflow-hidden rounded-[2px] transition cursor-pointer ${cfg.photo === p.src ? "ring-2 ring-[var(--pl-gold)] ring-offset-2 ring-offset-[var(--pl-card)]" : "opacity-85 hover:opacity-100"}`}>
                    <img src={p.src} alt="" className="h-14 w-full object-cover" loading="lazy" />
                  </button>
                ))}
              </div>
              <div className="mt-4">
                <PhotoUpload photo={cfg.photo} onChange={(photo) => setCfg({ photo: photo ?? template.photo ?? null })} />
              </div>
            </Panel>
  ) : null;
  const designsBody = (
      <section aria-label={tr("inv.designs.aria")} className="space-y-5 pt-2">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <h2 className="font-display text-[32px] leading-none">{tr("inv.designs")}</h2>
            <p className="mt-2 text-[14px] text-[var(--pl-ink-2)]">{tr("inv.designs.count", { n: seedTemplates.length + STUDIO_DESIGNS.length + db.customTemplates.length })}</p>
          </div>
          <button onClick={() => (can(db.plan, "customDesigns") ? setImportOpen(true) : openUpgrade("customDesigns"))} className="pl-quiet">
            <UploadCloud size={14} strokeWidth={1.6} /> {tr("inv.useOwn")}
          </button>
        </div>

        <StudioGallery cfg={cfg} setCfg={setCfg} />

        {db.customTemplates.length > 0 && (
          <div>
            <h3 className="font-display text-[22px] leading-none">{tr("inv.ownDesigns")}</h3>
            <p className="mt-1.5 text-[13px] text-[var(--pl-ink-2)]">{tr(can(db.plan, "customDesigns") ? "inv.ownDesigns.part" : "inv.ownDesigns.partLocked", { plan: PLANS[FEATURES.customDesigns.plan].name })}</p>
            <div className="no-scrollbar -mx-4 mt-3 flex gap-3 overflow-x-auto px-4 pb-2 pt-1 sm:mx-0 sm:px-0">
              {db.customTemplates.map((c) => {
                const active = c.id === cfg.templateId;
                const locked = !can(db.plan, "customDesigns");
                return (
                  <div key={c.id} className={`group relative w-36 shrink-0 overflow-hidden rounded-[3px] bg-[var(--pl-card)] shadow-[0_14px_30px_-24px_rgb(60_40_15/.6)] transition ${active ? "ring-2 ring-[var(--pl-gold)] ring-offset-2 ring-offset-[var(--pl-paper)]" : "ring-1 ring-[var(--pl-line)]"}`}>
                    <button
                      onClick={() => {
                        if (locked) { openUpgrade("customDesigns"); return; }
                        setCfg({ templateId: c.id, colors: null, fontSerif: null });
                        playChime("place");
                        toast(tr("inv.toast.design", { name: c.name }), tr("inv.toast.ownChosen"));
                      }}
                      aria-pressed={active}
                      className="block w-full text-left cursor-pointer"
                    >
                      <span className="relative block">
                        {c.html ? (
                          <div className={`aspect-[4/5] w-full ${locked ? "opacity-80 saturate-[0.55]" : ""}`}>
                            <DesignFrame html={c.html} title={tr("inv.preview", { name: c.name })} interactive={false} thumbWidth={144} thumbHeight={180} />
                          </div>
                        ) : (
                          <img src={c.dataUrl ?? ""} alt="" className={`aspect-[4/5] w-full object-cover ${locked ? "opacity-80 saturate-[0.55]" : ""}`} />
                        )}
                        {locked && (
                          <span className="absolute inset-0 flex items-center justify-center bg-[rgb(15_14_13/.25)]">
                            <span className="flex h-8 w-8 items-center justify-center rounded-full bg-[var(--pl-card)] text-[var(--pl-bronze)]"><Lock size={13} strokeWidth={1.8} /></span>
                          </span>
                        )}
                      </span>
                      <span className="flex items-center justify-between gap-2 px-2.5 py-2">
                        <span className="truncate text-[13px]">{c.name}</span>
                        {active && <Check size={13} strokeWidth={2} className="shrink-0 text-[var(--pl-bronze)]" aria-label={tr("inv.chosen")} />}
                      </span>
                    </button>
                    <button
                      onClick={() => {
                        const remaining = db.customTemplates.filter((x) => x.id !== c.id);
                        patch({ customTemplates: remaining, invitation: cfg.templateId === c.id ? { ...cfg, templateId: seedTemplates[0].id } : cfg });
                        toast(tr("inv.removed", { name: c.name }), undefined, "info");
                      }}
                      aria-label={tr("inv.remove", { name: c.name })}
                      className="absolute right-1.5 top-1.5 flex h-8 w-8 items-center justify-center rounded-full bg-[rgb(15_14_13/.8)] text-[var(--pl-ivory)] opacity-0 transition group-hover:opacity-100 focus:opacity-100 hover:bg-[#a53d28] cursor-pointer"
                    >
                      <Trash2 size={13} strokeWidth={1.6} />
                    </button>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        <div>
          <div className="flex flex-wrap items-end justify-between gap-3">
            <h3 className="font-display text-[22px] leading-none">{tr("inv.classic")}</h3>
          </div>
          <div className="no-scrollbar -mx-4 mt-3 flex gap-1.5 overflow-x-auto px-4 sm:mx-0 sm:flex-wrap sm:px-0" role="group" aria-label={tr("inv.showDesigns")}>
            {["all", ...TEMPLATE_CATS].map((c) => (
              <button key={c} onClick={() => setCat(c)} aria-pressed={cat === c}
                className={`h-10 shrink-0 rounded-full px-4 text-[13.5px] capitalize transition cursor-pointer ${cat === c ? "bg-[var(--pl-onyx)] text-[var(--pl-ivory)]" : "border border-[var(--pl-line)] bg-[var(--pl-card)] hover:border-[rgb(28_26_23/.3)]"}`}>
                {tr(`inv.cat.${c}`)}
              </button>
            ))}
          </div>

          <div className="no-scrollbar -mx-4 mt-4 flex gap-3 overflow-x-auto px-4 pb-2 pt-1 sm:mx-0 sm:grid sm:grid-cols-3 sm:gap-4 sm:overflow-visible sm:px-0 sm:pb-0 lg:grid-cols-4 xl:grid-cols-6">
            {templates.map((t) => {
              const c = resolveColors(t, null);
              const active = t.id === cfg.templateId;
              const locked = designLocked(t);
              return (
                <button
                  key={t.id}
                  onClick={() => choose(t)}
                  aria-pressed={active}
                  className={`group relative w-36 shrink-0 overflow-hidden rounded-[3px] bg-[var(--pl-card)] text-left shadow-[0_14px_30px_-24px_rgb(60_40_15/.6)] transition sm:w-auto cursor-pointer ${active ? "ring-2 ring-[var(--pl-gold)] ring-offset-2 ring-offset-[var(--pl-paper)]" : "ring-1 ring-[var(--pl-line)] hover:ring-[rgb(28_26_23/.3)]"}`}
                >
                  <div className="aspect-[4/5] w-full overflow-hidden" style={{ background: c.bg, color: c.ink }}>
                    {t.photo ? (
                      <img src={t.photo} alt="" className="h-full w-full object-cover transition-transform duration-700 group-hover:scale-[1.04]" loading="lazy" />
                    ) : (
                      <div className="flex h-full flex-col items-center justify-center gap-1.5 p-4 text-center">
                        <span className="h-6 w-10 rounded-t-full border-t-2" style={{ borderColor: c.accent }} aria-hidden="true" />
                        <span className="text-lg leading-tight" style={{ fontFamily: t.serif ? "'Playfair Display', serif" : "'Nunito Sans', sans-serif", fontWeight: t.serif ? 600 : 800 }}>M <em style={{ color: c.accent }}>&</em> T</span>
                        <span className="text-[0.5rem] uppercase tracking-[0.3em]" style={{ color: c.accent }}>{tr("inv.card.saveDate")}</span>
                      </div>
                    )}
                  </div>
                  <div className="flex items-center justify-between gap-2 px-3 py-2.5">
                    <span className="truncate text-[13px]">{t.name}</span>
                    {active ? (
                      <Check size={13} strokeWidth={2} className="shrink-0 text-[var(--pl-bronze)]" aria-label={tr("inv.chosen")} />
                    ) : locked ? (
                      <span className="shrink-0 text-[11px] uppercase tracking-[0.12em] text-[var(--pl-bronze)]">{t.luxe ? PLANS.luxe.name : PLANS.celebration.name}</span>
                    ) : null}
                  </div>
                </button>
              );
            })}
          </div>
        </div>
      </section>
  );
  const tools = [
    { id: "design", label: tr("inv.tool.design"), icon: LayoutTemplate, body: designsBody },
    { id: "words", label: studio ? tr("inv.tool.details") : tr("inv.wording"), icon: Type, body: wordingBody },
    { id: "colours", label: tr("inv.tool.colours"), icon: Palette, body: coloursBody },
    { id: "photo", label: tr("inv.photo"), icon: ImageIcon, body: photoBody },
    { id: "replies", label: tr("inv.replies"), icon: MessageCircle, body: repliesBody },
    { id: "music", label: tr("inv.tool.music"), icon: Music, body: musicBody },
  ].filter((t) => t.body !== null);

  return (
    <div className="space-y-6">
      {gate && (
        <div role="note" className="pl-card flex flex-wrap items-center gap-x-4 gap-y-3 px-5 py-4 shadow-[inset_3px_0_0_var(--pl-gold),0_18px_40px_-30px_rgb(60_40_15/.55)]">
          <Sparkles size={15} strokeWidth={1.6} className="shrink-0 text-[var(--pl-bronze)]" aria-hidden="true" />
          <p className="min-w-0 flex-1 text-[14.5px]">{tr("inv.gate.trying", { what: gateWhat, plan: gatePlanName(gate) })}</p>
          <button onClick={() => openUpgrade(gate.feature)} className="pl-quiet">{tr("inv.gate.see", { plan: gatePlanName(gate) })}</button>
        </div>
      )}

      <section aria-label={tr("inv.stage")} className="pl-stage">
        <div className="flex flex-wrap items-baseline justify-between gap-3 px-1 pb-3">
          <h2 className="min-w-0 font-display text-[26px] leading-none">
            <Lining text={studio ? studio.name : activeCustom ? activeCustom.name : template.name} />{" "}
            <span className="font-accent text-[18px] italic text-[var(--pl-bronze)]">{studio ? tr("inv.kind.studio") : activeCustom ? tr("inv.kind.own") : tr(`inv.cat.${template.cat}`)}</span>
          </h2>
          {animated && !gate && <span className="inline-flex items-center gap-1.5 text-[13px] text-[var(--pl-ink-2)]"><Sparkles size={13} strokeWidth={1.6} className="text-[var(--pl-bronze)]" /> {tr("inv.animated")}</span>}
        </div>

        {!studio && !activeCustom && (
          <p className="px-1 pb-3 text-[13.5px] text-[var(--pl-ink-2)]">{tr("inv.hint.classic")}</p>
        )}
        {studio && (
          <p className="px-1 pb-3 text-[13.5px] text-[var(--pl-ink-2)]">{tr("inv.hint.studio")}</p>
        )}
        {/* the invitation, as large as the screen allows; the walk-through beside it */}
        <div className={`pl-guide-layout ${guiding && guidable ? "is-on" : ""}`}>
        {guiding && guidable && (
          <InviteGuide steps={guideSteps} onPoint={point} onClose={closeGuide} onShare={() => { closeGuide(); setSheet("share"); }} />
        )}
        <div ref={stageFloor} className="pl-stage-floor">
          <div className={`mx-auto overflow-hidden rounded-[3px] bg-white shadow-[0_30px_60px_-34px_rgb(0_0_0/.55)] ring-1 ring-[var(--pl-line)] transition-[max-width] duration-500 ${device === "mobile" ? "max-w-[390px]" : device === "tablet" ? "max-w-[768px]" : "max-w-full"}`}>
            {studio ? (
              <iframe
                ref={stageFrame}
                key={studio.id}
                src={`${designPath(studio)}?preview=1&quiet=1&edit=1`}
                title={tr("inv.frame", { name: studio.name })}
                className="block w-full border-0"
                style={{ height: device === "mobile" ? 780 : "min(86vh, 1000px)" }}
              />
            ) : activeCustom ? (
              activeCustom.html ? (
                <DesignFrame html={activeCustom.html} title={tr("inv.frame", { name: activeCustom.name })} className="h-[min(86vh,1000px)] bg-white" />
              ) : (
                <img src={activeCustom.dataUrl ?? ""} alt={tr("inv.frame.img", { name: activeCustom.name })} className="w-full" />
              )
            ) : (
              <InviteArt key={template.id + device} template={template} colors={colors} serif={serif} cfg={cfg} animated={animated && !reduced} dateIso={db.wedding.date} edit={inviteEdit} />
            )}
          </div>
          {activeCustom && (
            <p className="mx-auto mt-4 max-w-xl text-center text-[13px] text-[var(--pl-ink-2)]">
              {activeCustom.html ? tr("inv.own.html") : tr("inv.own.img")} {tr("inv.own.below")}
            </p>
          )}
        </div>
        </div>

        {/* the floating bar: everything about the invitation, one tap away */}
        <div className={`pl-bar-wrap ${guiding && guidable ? "is-guiding" : ""}`}>
          <div className="pl-bar no-scrollbar" role="toolbar" aria-label={tr("inv.tools")}>
            {tools.map((t) => (
              <button key={t.id} type="button" onClick={() => setSheet(t.id)} aria-haspopup="dialog" aria-expanded={sheet === t.id}>
                <t.icon size={15} strokeWidth={1.6} aria-hidden="true" /> {t.label}
              </button>
            ))}
            <span className="pl-bar-sep" aria-hidden="true" />
            {([["desktop", Monitor], ["tablet", Tablet], ["mobile", Smartphone]] as const).map(([d, Icon]) => (
              <button key={d} type="button" onClick={() => setDevice(d)} aria-pressed={device === d} aria-label={tr(`inv.size.${d}`)} className="pl-bar-icon">
                <Icon size={15} strokeWidth={1.6} />
              </button>
            ))}
            <span className="pl-bar-sep" aria-hidden="true" />
            <button type="button" onClick={() => (studio ? openStudioPreview(db, studio) : setLive(true))}>
              <Eye size={15} strokeWidth={1.6} aria-hidden="true" /> {tr("inv.asGuest")}
            </button>
            <button type="button" onClick={() => setSheet("share")} aria-haspopup="dialog" aria-expanded={sheet === "share"} className="pl-bar-gold">
              <Share2 size={15} strokeWidth={1.6} aria-hidden="true" /> {tr("inv.share")}
            </button>
            {guidable && !guiding && (
              <button type="button" onClick={() => setGuiding(true)}>
                <Compass size={15} strokeWidth={1.6} aria-hidden="true" /> {tr("inv.guideMe")}
              </button>
            )}
          </div>
        </div>
      </section>

      <AnimatePresence>
        {sheet && (
          <Sheet key={sheet} wide={sheet === "design"} label={sheet === "share" ? tr("inv.share") : tools.find((t) => t.id === sheet)?.label ?? ""} onClose={() => setSheet(null)} reduced={reduced}>
            {sheet === "share" ? <ShareCard /> : tools.find((t) => t.id === sheet)?.body}
          </Sheet>
        )}
      </AnimatePresence>

      <ImportDesignsModal open={importOpen} onClose={() => setImportOpen(false)} />
      <AnimatePresence>{live && <LivePreview onClose={() => setLive(false)} />}</AnimatePresence>
    </div>
  );
}


/* ------------------------------ a sheet beside the stage ------------------------------ */

/** a tool's settings: a panel from the right on a laptop, from the bottom on a phone; "wide" spans the screen */
function Sheet({ wide, label, onClose, reduced, children }: {
  wide?: boolean; label: string; onClose: () => void; reduced: boolean; children: React.ReactNode;
}) {
  const { t } = useT();
  const panel = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    document.addEventListener("keydown", onKey);
    panel.current?.focus();
    return () => document.removeEventListener("keydown", onKey);
  }, [onClose]);
  return (
    <div className="fixed inset-0 z-[80]">
      <motion.button type="button" aria-label={t("inv.close")} onClick={onClose} className="absolute inset-0 bg-[rgb(15_14_13/.38)] cursor-default"
        initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} />
      <motion.div
        ref={panel} tabIndex={-1} role="dialog" aria-modal="true" aria-label={label}
        className={`pl-sheet ${wide ? "pl-sheet-wide" : ""}`}
        initial={reduced ? { opacity: 0 } : wide ? { y: 40, opacity: 0 } : { x: 40, opacity: 0 }}
        animate={{ x: 0, y: 0, opacity: 1 }}
        exit={reduced ? { opacity: 0 } : wide ? { y: 40, opacity: 0 } : { x: 40, opacity: 0 }}
        transition={{ duration: 0.28, ease: [0.16, 1, 0.3, 1] }}
      >
        <button type="button" onClick={onClose} aria-label={t("inv.closeX", { name: label })} className="pl-sheet-close"><X size={16} strokeWidth={1.6} /></button>
        <div className="space-y-5">{children}</div>
      </motion.div>
    </div>
  );
}

/* ------------------------------ share link card ------------------------------ */

export function ShareCard() {
  const { db, patch, toast, openUpgrade, mode, weddingId } = useApp();
  const { t } = useT();
  const shareKit = can(db.plan, "shareKit");
  const [copied, setCopied] = useState(false);
  // cloud links carry the real slug so any device lands on this couple's page;
  // demo has no slug, so its link opens the local sample guest page
  const slug = db.wedding.slug;
  const link = guestLink({ slug });
  const dateStr = fmtDate(db.wedding.date, { month: "long", day: "numeric", year: "numeric" });
  const messageFor = (src: string) =>
    t("inv.msg", { names: db.wedding.names, date: dateStr, venue: db.wedding.venue, link: guestLink({ slug, src }) });
  const message = messageFor("link");

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(link);
      setCopied(true);
      track("share_link");
      playChime("place");
      toast(t("inv.copied"), t("inv.copied.body"));
      setTimeout(() => setCopied(false), 2200);
    } catch {
      toast(t("inv.copyThis"), link, "info");
    }
  };

  const nativeShare = async () => {
    if (!navigator.share) { copy(); return; }
    try { await navigator.share({ title: t("inv.invited", { names: db.wedding.names }), text: message, url: link }); }
    catch { /* dismissed */ }
  };

  const channels = [
    { label: "WhatsApp", icon: MessageCircle, href: `https://wa.me/?text=${encodeURIComponent(messageFor("whatsapp"))}` },
    { label: "Instagram", icon: Instagram, href: "https://www.instagram.com/", copyFirst: true },
    { label: "Messenger", icon: Send, href: `https://www.facebook.com/dialog/send?link=${encodeURIComponent(guestLink({ slug, src: "messenger" }))}&app_id=140586622674265&redirect_uri=${encodeURIComponent(link)}` },
    { label: t("inv.ch.text"), icon: MessageCircle, href: `sms:?&body=${encodeURIComponent(messageFor("link"))}` },
    { label: t("inv.ch.email"), icon: Mail, href: `mailto:?subject=${encodeURIComponent(t("inv.invitedMail", { names: db.wedding.names }))}&body=${encodeURIComponent(messageFor("email"))}` },
  ];

  const open = db.invitation.live;
  // something the plan doesn't include yet is on the invitation: it isn't sent until it is
  const gate = sendGate(db);
  const sendWhatsIncluded = () => {
    const next = sendableNow(db);
    // an uploaded photo the plan doesn't show goes with it, so its file isn't left behind
    if (next.photo !== undefined && isUploadedPhoto(db.invitation.photo) && next.photo !== db.invitation.photo && mode === "cloud" && weddingId) {
      void deletePhoto(weddingId, db.invitation.photo).catch(() => {});
    }
    patch({ invitation: { ...db.invitation, ...next } });
    toast(t("inv.toast.ready"), t("inv.toast.ready.body"));
  };
  const toggleOpen = () => {
    if (gate && !open) { openUpgrade(gate.feature); return; }
    patch({ invitation: { ...db.invitation, live: !open } });
    toast(open ? t("inv.toast.closed") : t("inv.open"),
      open ? t("inv.toast.closed.body") : t("inv.toast.open.body"));
  };

  return (
    <section aria-label={t("inv.share.aria")} className="pl-share relative overflow-hidden rounded-[3px] bg-[var(--pl-onyx)] text-[var(--pl-ivory)] shadow-[0_24px_50px_-30px_rgb(0_0_0/.6)]">
      {/* one column: it lives in the 440px sheet, whatever the screen (a laptop two-column grid left the words 0px wide) */}
      <div className="relative grid gap-7 p-6 sm:p-8">
        <div className="min-w-0">
          <h2 className="font-display text-[28px] leading-[1.05] sm:text-[34px]">{t("inv.share.title")}</h2>
          <p className="mt-3 max-w-md text-[15px] leading-relaxed text-[rgb(237_227_207/.72)]">
            {t("inv.share.body")}
          </p>
          {/* 0011: an invitation is closed until the couple opens it, so a
              guessed address shows nothing of a wedding not yet shared */}
          <button type="button" role="switch" aria-checked={open} onClick={toggleOpen}
            className="mt-6 flex w-full max-w-md items-center gap-4 rounded-[2px] border border-[rgb(237_227_207/.16)] px-4 py-3.5 text-left transition hover:border-[rgb(237_227_207/.32)] cursor-pointer">
            <span className="pl-switch on-dark" aria-hidden="true" />
            <span className="min-w-0">
              <span className="block text-[15px]">{t("inv.open")}</span>
              <span className="mt-0.5 block text-[13px] leading-snug text-[rgb(237_227_207/.62)]">
                {open ? t("inv.open.on") : t("inv.open.off")}
              </span>
            </span>
          </button>
        </div>

        {gate ? (
        <div role="note" className="min-w-0 self-end rounded-[2px] border border-[rgb(201_168_106/.45)] p-5">
          <p className="font-display text-[24px] leading-tight">{t("inv.gate.ready")}</p>
          <p className="mt-2 text-[14.5px] leading-relaxed text-[rgb(237_227_207/.78)]">
            {t("inv.gate.uses", { what: gate.design ? t("inv.gate.design", { name: gate.design }) : t("inv.gate.look"), plan: gatePlanName(gate) })}
          </p>
          {open && <p className="mt-2 text-[13px] leading-snug text-[rgb(237_227_207/.62)]">{t("inv.gate.already")}</p>}
          <div className="mt-4 flex flex-wrap gap-2">
            <button type="button" onClick={() => openUpgrade(gate.feature)}
              className="inline-flex h-10 items-center rounded-[2px] bg-[var(--pl-gold)] px-4 text-[12px] font-medium uppercase tracking-[0.14em] text-[var(--pl-onyx)] transition hover:bg-[#d8b97c] cursor-pointer">
              {t("inv.gate.see", { plan: gatePlanName(gate) })}
            </button>
            <button type="button" onClick={sendWhatsIncluded}
              className="inline-flex h-10 items-center rounded-[2px] border border-[rgb(237_227_207/.3)] px-4 text-[13px] text-[var(--pl-ivory)] transition hover:border-[rgb(237_227_207/.55)] cursor-pointer">
              {t("inv.gate.useIncluded")}
            </button>
          </div>
        </div>
        ) : (
        <div className="min-w-0 self-end">
          <div className="flex items-center gap-2 rounded-[2px] border border-[rgb(237_227_207/.2)] bg-[rgb(237_227_207/.05)] p-1.5 pl-3.5">
            <Link2 size={14} strokeWidth={1.6} className="shrink-0 text-[var(--pl-gold)]" aria-hidden="true" />
            <span className="min-w-0 flex-1 truncate text-[14px] text-[rgb(237_227_207/.9)]" title={link}>{link.replace(/^https?:\/\//, "")}</span>
            <button onClick={copy}
              className="inline-flex h-10 shrink-0 items-center gap-1.5 rounded-[2px] bg-[var(--pl-gold)] px-4 text-[12px] font-medium uppercase tracking-[0.14em] text-[var(--pl-onyx)] transition hover:bg-[#d8b97c] cursor-pointer">
              {copied ? <Check size={14} strokeWidth={2} /> : <Copy size={14} strokeWidth={1.8} />} {copied ? t("inv.copiedShort") : t("inv.copy")}
            </button>
          </div>
          <div className="mt-3 flex flex-wrap gap-1.5">
            {channels.map((c) => (
              <a
                key={c.label}
                href={c.href}
                target={c.href.startsWith("http") ? "_blank" : undefined}
                rel="noreferrer"
                onClick={(e) => {
                  // the copy-link button stays free; channel sharing is the share kit
                  if (!shareKit) { e.preventDefault(); openUpgrade("shareKit"); return; }
                  if (c.copyFirst) copy();
                }}
                className="inline-flex h-10 items-center gap-1.5 rounded-full border border-[rgb(237_227_207/.2)] px-3.5 text-[13px] text-[rgb(237_227_207/.85)] transition hover:border-[rgb(237_227_207/.45)] hover:text-[var(--pl-ivory)]"
              >
                <c.icon size={14} strokeWidth={1.6} /> {c.label}
              </a>
            ))}
            {!shareKit && <span className="inline-flex h-10 items-center gap-1 px-1 text-[12.5px] text-[var(--pl-gold)]"><Lock size={11} strokeWidth={1.8} aria-hidden="true" /> {PLANS.celebration.name}</span>}
          </div>
          <button onClick={nativeShare} className="mt-3 text-[13.5px] text-[rgb(237_227_207/.75)] underline underline-offset-4 transition hover:text-[var(--pl-ivory)] cursor-pointer">
            {t("inv.shareSheet")}
          </button>
        </div>
        )}
      </div>
    </section>
  );
}

/* ------------------------------ RSVP tracker ------------------------------ */

/** where an answer came from; link and email are translated (inv.src.link, inv.ch.email), the rest are names */
const SOURCE_META: Record<string, { icon: typeof Link2; label: string }> = {
  link: { icon: Link2, label: "inv.src.link" },
  whatsapp: { icon: MessageCircle, label: "WhatsApp" },
  instagram: { icon: Instagram, label: "Instagram" },
  messenger: { icon: Send, label: "Messenger" },
  email: { icon: Mail, label: "inv.ch.email" },
};

/** Copies a guest's personal invite link — their name arrives pre-filled. */
function PersonalLinkButton({ guest, token }: { guest: string; token: string }) {
  const { toast, db, openUpgrade } = useApp();
  const { t } = useT();
  const [copied, setCopied] = useState(false);
  return (
    <button
      onClick={async () => {
        if (!can(db.plan, "personalLinks")) { openUpgrade("personalLinks"); return; }
        const gate = sendGate(db);
        if (gate) { openUpgrade(gate.feature); return; }
        const url = guestLink({ token });
        try {
          await navigator.clipboard.writeText(url);
          setCopied(true);
          playChime("place");
          toast(t("inv.pl.copied", { name: guest }), t("inv.pl.copied.body"));
          setTimeout(() => setCopied(false), 1800);
        } catch {
          toast(t("inv.pl.link", { name: guest }), url, "info");
        }
      }}
      aria-label={t("inv.pl.aria", { name: guest })}
      className="pl-quiet !h-9 shrink-0"
    >
      {copied ? <Check size={13} strokeWidth={2} /> : <Copy size={13} strokeWidth={1.6} />} {copied ? t("inv.copiedShort") : t("inv.copyLink")}
    </button>
  );
}

export function RsvpTracker() {
  const { db, patch, toast, openUpgrade, booting } = useApp();
  const { t } = useT();
  const mealName = (m: string) => (MEALS.includes(m) ? t(`meal.${MEALS.indexOf(m)}`) : m);
  /** an RSVP that would push the list past the plan's guest limit waits, unsynced */
  const fits = (next: Guest[]) => {
    if (next.length <= db.guests.length || next.length <= guestLimit(db.plan)) return true;
    openUpgrade("unlimitedGuests");
    return false;
  };
  const log = [...db.rsvpLog].sort((a, b) => b.at - a.at);
  const confirmed = db.guests.filter((g) => g.rsvp === "confirmed").length;
  const declined = db.guests.filter((g) => g.rsvp === "declined").length;
  const waiting = db.guests.filter((g) => g.rsvp === "pending").length;

  /** fuzzy resolution: exact → fuzzy (≥ floor) → brand-new */
  const matchFor = useCallback((e: RsvpEntry): { guest: Guest | null; score: number; exact: boolean } => {
    const exact = db.guests.find((g) => g.name.toLowerCase() === e.name.toLowerCase());
    if (exact) return { guest: exact, score: 1, exact: true };
    const m = bestGuestMatch(e.name, db.guests.filter((g) => !g.plusOneOf));
    if (m) return { guest: m.guest, score: m.score, exact: false };
    return { guest: null, score: 0, exact: false };
  }, [db.guests]);

  const unsynced = log.filter((e) => !e.synced && matchFor(e).guest !== null);

  /** the guest records an entry produces when synced: host update + optional linked plus-one */
  const buildSync = useCallback((guests: Guest[], entry: RsvpEntry, host: Guest): Guest[] => {
    const updatedHost: Guest = {
      ...host,
      rsvp: entry.answer === "yes" ? "confirmed" : "declined",
      meal: entry.meal ?? host.meal,
      notes: entry.note ? `${host.notes ? host.notes + " · " : ""}${t("inv.note.rsvp", { note: entry.note })}` : host.notes,
    };
    let out = guests.map((g) => (g.id === host.id ? updatedHost : g));
    if (entry.answer === "yes" && entry.plusOne?.trim()) {
      const poName = entry.plusOne.trim();
      if (!out.some((g) => g.plusOneOf === host.id)) {
        out = [...out, {
          id: `g-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
          name: poName, party: host.party, rsvp: "confirmed",
          meal: entry.plusOneMeal ?? null, table: host.table, seat: null,
          plusOneOf: host.id, dietary: null,
          notes: t("inv.note.plusOneRsvp", { name: host.name.split(" ")[0] }),
        }];
      }
    }
    return out;
  }, [t]);

  const apply = (entryId: string, targetId?: string) => {
    const entry = db.rsvpLog.find((e) => e.id === entryId);
    if (!entry) return;
    const host = targetId ? db.guests.find((g) => g.id === targetId) : matchFor(entry).guest;
    if (!host) return;
    const next = buildSync(db.guests, entry, host);
    if (!fits(next)) return;
    patch({
      guests: next,
      rsvpLog: db.rsvpLog.map((e) => (e.id === entryId ? { ...e, synced: true } : e)),
    });
    playChime("done");
    const po = entry.answer === "yes" && entry.plusOne?.trim() ? ` + ${entry.plusOne.trim()}` : "";
    toast(t("inv.t.counted", { name: `${entry.name}${po}` }), t("inv.t.counted.body"));
  };

  /** genuinely unknown name → create a real guest (plus their plus-one) */
  const addAsNewGuest = (entryId: string) => {
    const entry = db.rsvpLog.find((e) => e.id === entryId);
    if (!entry) return;
    const host: Guest = {
      id: `g-${Date.now()}`,
      name: entry.name.trim(), party: "S",
      rsvp: entry.answer === "yes" ? "confirmed" : "declined",
      meal: entry.meal, table: null, seat: null, plusOneOf: null, dietary: null,
      notes: entry.note ? t("inv.note.addedWith", { note: entry.note }) : t("inv.note.added"),
    };
    let guests: Guest[] = [host, ...db.guests];
    if (entry.answer === "yes" && entry.plusOne?.trim()) {
      guests = [{
        id: `g-${Date.now()}-po`,
        name: entry.plusOne.trim(), party: "S", rsvp: "confirmed",
        meal: entry.plusOneMeal ?? null, table: null, seat: null,
        plusOneOf: host.id, dietary: null,
        notes: t("inv.note.plusOne", { name: host.name.split(" ")[0] }),
      }, ...guests];
    }
    if (!fits(guests)) return;
    patch({
      guests,
      rsvpLog: db.rsvpLog.map((e) => (e.id === entryId ? { ...e, synced: true } : e)),
    });
    playChime("place");
    toast(t("inv.t.joined", { name: entry.name }), entry.plusOne ? t("inv.t.joined.po") : undefined);
  };

  /** auto-sync only confident (exact) matches; fuzzy + new wait for review */
  const syncAll = () => {
    let guests = db.guests;
    let applied = 0;
    const syncedIds: string[] = [];
    for (const e of db.rsvpLog) {
      if (e.synced) continue;
      const m = matchFor(e);
      if (!m.guest || !m.exact) continue;
      guests = buildSync(guests, e, m.guest);
      applied++;
      syncedIds.push(e.id);
    }
    if (!applied) {
      toast(t("inv.t.nothing"), t("inv.t.nothing.body"), "info");
      return;
    }
    if (!fits(guests)) return;
    patch({ guests, rsvpLog: db.rsvpLog.map((e) => (syncedIds.includes(e.id) ? { ...e, synced: true } : e)) });
    playChime("sparkle");
    toast(t("inv.t.added"), t(applied === 1 ? "inv.t.added1" : "inv.t.addedN", { n: applied }));
  };

  /** a ready-to-paste reminder — Twofold doesn't send it, the couple does */
  const remind = async () => {
    const gate = sendGate(db);
    if (gate) { openUpgrade(gate.feature); return; }
    const when = fmtDate(db.wedding.date, { month: "long", day: "numeric", year: "numeric" });
    const text = t("inv.reminder", { names: db.wedding.names, date: when, link: guestLink({ slug: db.wedding.slug, src: "link" }) });
    try {
      await navigator.clipboard.writeText(text);
      toast(t("inv.t.reminder"), t(waiting === 1 ? "inv.t.reminder1" : "inv.t.reminderN", { n: waiting }));
    } catch {
      toast(t("inv.t.copyReminder"), text, "info");
    }
  };

  const total = Math.max(1, db.guests.length);
  const pendingWithToken = db.guests.filter((g) => g.rsvp === "pending" && g.token);

  return (
    <section aria-label={t("inv.replies")} className="space-y-5">
      {/* while the planner loads, the list is this device's last copy: say so, not as if it were final */}
      {booting ? (
        <p role="status" className="flex items-center gap-2 text-[14px] text-[var(--pl-ink-2)]">
          <Loader2 size={14} className="animate-spin" aria-hidden="true" /> {t("inv.checking")}
        </p>
      ) : (
        <p className="text-[14px] text-[var(--pl-ink-2)]">{t("inv.every")}</p>
      )}

      <div className="pl-card px-5 py-5 sm:px-6">
        <div className="grid grid-cols-3 gap-4">
          {[
            { label: t("inv.coming"), value: confirmed, dot: "bg-[#7aa06a]" },
            { label: t("inv.waiting"), value: waiting, dot: "bg-[var(--pl-gold)]" },
            { label: t("inv.cant"), value: declined, dot: "bg-[#b55a45]" },
          ].map((s) => (
            <div key={s.label} className="min-w-0">
              <p className="text-[34px] font-light leading-none tabular-nums sm:text-[40px]">{s.value}</p>
              <p className="mt-2 flex items-center gap-2 text-[13.5px] text-[var(--pl-ink-2)]"><span className={`h-2 w-2 shrink-0 rounded-full ${s.dot}`} aria-hidden="true" />{s.label}</p>
            </div>
          ))}
        </div>
        <div className="pl-meter" aria-hidden="true">
          <span className="bg-[#7aa06a]" style={{ width: `${(confirmed / total) * 100}%` }} />
          <span className="bg-[var(--pl-gold)]" style={{ width: `${(waiting / total) * 100}%` }} />
          <span className="bg-[#b55a45]" style={{ width: `${(declined / total) * 100}%` }} />
        </div>
        <div className="mt-5 flex flex-wrap gap-3">
          {unsynced.length > 0 && (
            <button onClick={syncAll} className="pl-act">{t("inv.addN", { n: unsynced.length })}</button>
          )}
          <button onClick={() => void remind()} disabled={waiting === 0} className="pl-quiet">
            <Copy size={14} strokeWidth={1.6} /> <span>{t("inv.remind", { n: waiting })}</span>
          </button>
        </div>
      </div>

      {/* per-guest personal links: the fastest way to hear from the undecided */}
      {pendingWithToken.length > 0 && (
        <section className="pl-card" aria-label={t("inv.personal")}>
          <div className="pl-card-h">
            <h3>{t("inv.links")}</h3>
            <small>{t("inv.links.sub")}</small>
          </div>
          <ul className="grid sm:grid-cols-2">
            {pendingWithToken.slice(0, 6).map((g) => (
              <li key={g.id} className="flex items-center gap-3 border-b border-[var(--pl-line)] px-5 py-2.5 sm:px-6 sm:odd:border-r">
                <span className="min-w-0 flex-1 truncate text-[14.5px]">{g.name}</span>
                <PersonalLinkButton guest={g.name} token={g.token ?? ""} />
              </li>
            ))}
          </ul>
          {pendingWithToken.length > 6 && (
            <p className="px-5 py-3 text-[13px] text-[var(--pl-ink-2)] sm:px-6">{t("inv.links.more", { n: pendingWithToken.length - 6 })}</p>
          )}
        </section>
      )}

      {log.length === 0 ? (
        <div className="rounded-[3px] border border-dashed border-[rgb(28_26_23/.2)] px-8 py-14 text-center">
          <p className="font-display text-[24px]">{t("inv.none")}</p>
          <p className="mx-auto mt-2 max-w-sm text-[15px] text-[var(--pl-ink-2)]">{t("inv.none.body")}</p>
        </div>
      ) : (
        <section className="pl-card" aria-label={t("inv.everyAnswer")}>
          <div className="pl-card-h">
            <h3>{t("inv.everyAnswer")}</h3>
            <small className="tabular-nums">{log.length}</small>
          </div>
          <ul>
            {log.map((e) => {
              const source = SOURCE_META[e.source] ?? SOURCE_META.link;
              const Icon = source.icon;
              const m = matchFor(e);
              const yes = e.answer === "yes";
              return (
                <li key={e.id} className="pl-row flex flex-wrap items-center gap-x-4 gap-y-2 px-5 py-3.5 sm:flex-nowrap sm:px-6">
                  <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-[#e4d6bb] text-[12px] tracking-[0.04em]" aria-hidden="true">
                    {e.name.split(" ").map((w) => w[0]).slice(0, 2).join("")}
                  </span>
                  <div className="min-w-0 flex-1">
                    <p className="flex flex-wrap items-center gap-x-3 gap-y-0.5 text-[15px]">
                      <span className="truncate">{e.name}</span>
                      <span className="inline-flex items-center gap-1.5 text-[13px] text-[var(--pl-ink-2)]"><span className={`h-[7px] w-[7px] rounded-full ${yes ? "bg-[#7aa06a]" : "bg-[#b55a45]"}`} aria-hidden="true" />{yes ? t("inv.one.coming") : t("inv.one.cant")}</span>
                      {e.meal && <span className="text-[13px] text-[var(--pl-ink-2)]">{mealName(e.meal)}</span>}
                      {yes && e.plusOne && <span className="pl-who !text-[15px]">{t("inv.with", { name: e.plusOne })}</span>}
                    </p>
                    {e.note && <p className="mt-0.5 truncate font-accent text-[16px] italic text-[var(--pl-ink-2)]">“{e.note}”</p>}
                    <p className="mt-0.5 flex items-center gap-1.5 text-[12.5px] text-[var(--pl-ink-2)]"><Icon size={12} strokeWidth={1.6} aria-hidden="true" /> {source.label.startsWith("inv.") ? t(source.label) : source.label} · {timeAgo(e.at)}</p>
                  </div>
                  <div className="flex shrink-0 items-center gap-2">
                    {e.synced ? (
                      <span className="inline-flex items-center gap-1.5 text-[13px] text-[#4f7a43]"><Check size={14} strokeWidth={2} aria-hidden="true" /> {t("inv.inList")}</span>
                    ) : m.guest && m.exact ? (
                      <button onClick={() => apply(e.id)} className="pl-quiet !h-9">{t("inv.addToList")}</button>
                    ) : m.guest ? (
                      <>
                        <span className="max-w-[150px] truncate text-[13px] text-[var(--pl-ink-2)]" title={t("inv.like", { pct: Math.round(m.score * 100), name: m.guest.name })}>{t("inv.isThis", { name: m.guest.name })}</span>
                        <button onClick={() => apply(e.id, m.guest!.id)} className="pl-quiet !h-9">{t("inv.yes")}</button>
                        <button onClick={() => addAsNewGuest(e.id)} className="pl-link !text-[13px]">{t("inv.newGuest")}</button>
                      </>
                    ) : (
                      <button onClick={() => addAsNewGuest(e.id)} className="pl-quiet !h-9">{t("inv.addAsGuest")}</button>
                    )}
                  </div>
                </li>
              );
            })}
          </ul>
        </section>
      )}
    </section>
  );
}

/* ------------------------------ luxe studio ------------------------------ */

function LuxeStudio({ cfg, setCfg, unlocked, songOnly = false }: {
  cfg: ReturnType<typeof useApp>["db"]["invitation"];
  setCfg: (p: Partial<ReturnType<typeof useApp>["db"]["invitation"]>) => void;
  unlocked: boolean;
  /** a studio design brings its own motion and tracks: only the couple's own song applies */
  songOnly?: boolean;
}) {
  const { toast, openUpgrade, mode, weddingId } = useApp();
  const { t } = useT();
  const [currency] = useCurrency();
  const fileRef = useRef<HTMLInputElement>(null);
  const motion = cfg.motion;
  const music = cfg.music;

  const [uploading, setUploading] = useState(false);
  const songName = (file: File) => file.name.replace(/\.[^.]+$/, "");

  /**
   * The song is stored as a file: media/<wedding>/music/<random>.<ext>. It used
   * to be held as a data URL and dropped on save (uploadUrl: null), so couples
   * heard it in preview and their guests never did.
   */
  const uploadTrack = async (file: File) => {
    const problem = musicFileProblem(file);
    if (problem) { toast(t("inv.cantUse"), problem, "warn"); return; }

    if (mode !== "cloud" || !weddingId) {
      // demo: nothing to store it in; play it here, and say it won't last
      setCfg({ music: { track: "upload", uploadName: songName(file), uploadUrl: URL.createObjectURL(file) } });
      toast(t("inv.song.demo"), t("inv.song.demo.body"), "info");
      return;
    }

    setUploading(true);
    const previous = music.uploadUrl;
    try {
      const url = await uploadMusic(weddingId, file);
      setCfg({ music: { track: "upload", uploadName: songName(file), uploadUrl: url } });
      playChime("sparkle");
      toast(t("inv.song.in"), t("inv.song.in.body", { name: songName(file) }));
      // the replaced song is no longer referenced anywhere: remove it
      if (previous && previous !== url) void deleteMusic(weddingId, previous).catch(() => {});
    } catch (err) {
      toast(t("inv.song.fail"), err instanceof Error ? err.message : t("inv.tryAgain"), "warn");
    } finally {
      setUploading(false);
    }
  };

  const removeTrack = async () => {
    const previous = music.uploadUrl;
    setCfg({ music: { track: "serene", uploadName: null, uploadUrl: null } });
    toast(t("inv.song.removed"), songOnly ? t("inv.song.removed.studio") : t("inv.song.removed.serene"), "info");
    if (mode === "cloud" && weddingId && previous) {
      await deleteMusic(weddingId, previous).catch(() => {
        toast(t("inv.song.old"), t("inv.song.old.body"), "warn");
      });
    }
  };

  const option = (on: boolean) =>
    `flex w-full items-center gap-3 rounded-[2px] border px-3.5 py-2.5 text-left transition disabled:cursor-not-allowed cursor-pointer ${on ? "border-[var(--pl-gold)] bg-[rgb(201_168_106/.12)]" : "border-[var(--pl-line)] hover:border-[rgb(28_26_23/.3)]"}`;

  const body = (
    <>
      {!songOnly && (
      <div>
        <p className="text-[13px] text-[rgb(28_26_23/.7)]">{t("inv.petals")}</p>
        <div className="pl-seg mt-2 flex w-full" role="group" aria-label={t("inv.petals")}>
          {(["off", "gentle", "lush"] as const).map((p) => (
            <button key={p} disabled={!unlocked} aria-pressed={motion.petals === p} onClick={() => { setCfg({ motion: { ...motion, petals: p } }); if (p !== "off") playChime("place"); }}
              className="flex-1 capitalize disabled:cursor-not-allowed">
              {t(`inv.petals.${p}`)}
            </button>
          ))}
        </div>
        <div className="mt-2">
          {([["shimmer", t("inv.shimmer")], ["type", t("inv.typeAnim")]] as const).map(([key, label]) => (
            <button key={key} disabled={!unlocked} onClick={() => setCfg({ motion: { ...motion, [key]: !motion[key] } })} aria-pressed={motion[key]}
              className="pl-row flex min-h-[46px] w-full items-center justify-between gap-3 py-2 text-left text-[14.5px] disabled:cursor-not-allowed cursor-pointer">
              {label}
              <span className="pl-switch" aria-hidden="true" />
            </button>
          ))}
        </div>
      </div>
      )}

      <div className={songOnly ? "" : "mt-5"}>
        <p className="text-[13px] text-[rgb(28_26_23/.7)]">{songOnly ? t("inv.ownSong") : t("inv.tool.music")}</p>
        <div className="mt-2 space-y-2">
          {!songOnly && MUSIC_TRACKS.map((tk) => (
            <button key={tk.id} disabled={!unlocked} aria-pressed={music.track === tk.id} onClick={() => { setCfg({ music: { ...music, track: tk.id } }); playChime("place"); }}
              className={option(music.track === tk.id)}>
              <Music size={15} strokeWidth={1.6} className={music.track === tk.id ? "text-[var(--pl-bronze)]" : "text-[var(--pl-ink-2)]"} aria-hidden="true" />
              <span className="min-w-0 flex-1">
                <span className="block text-[14.5px]">{tk.name}</span>
                <span className="block font-accent text-[15px] italic text-[var(--pl-ink-2)]">{t(`inv.mood.${tk.id}`)}</span>
              </span>
              {music.track === tk.id && <Check size={14} strokeWidth={2} className="text-[var(--pl-bronze)]" aria-hidden="true" />}
            </button>
          ))}
          <button disabled={!unlocked || uploading} aria-busy={uploading} onClick={() => fileRef.current?.click()}
            className={`${option(music.track === "upload")} border-dashed`}>
            <UploadCloud size={15} strokeWidth={1.6} className="text-[var(--pl-bronze)]" aria-hidden="true" />
            <span className="min-w-0 flex-1">
              <span className="block truncate text-[14.5px]">
                {uploading ? t("inv.uploading") : music.uploadUrl && music.uploadName ? `“${music.uploadName}”` : t("inv.uploadSong")}
              </span>
              <span className="block text-[12.5px] text-[var(--pl-ink-2)]">
                {music.uploadUrl ? t("inv.replaceSong") : t("inv.songTypes")}
              </span>
            </span>
          </button>
          {music.uploadUrl && (
            <button disabled={!unlocked || uploading} onClick={() => void removeTrack()} className="pl-link !text-[13px] disabled:cursor-not-allowed">
              {t("inv.removeSong")}
            </button>
          )}
          <input ref={fileRef} type="file" accept={Object.keys(MUSIC_TYPES).join(",")} className="hidden" aria-label={t("inv.uploadTrack")}
            onChange={(e) => { const f = e.target.files?.[0]; if (f) void uploadTrack(f); e.target.value = ""; }} />
        </div>
      </div>
    </>
  );

  return (
    <Panel title={songOnly ? t("inv.ownSong") : t("inv.musicMotion")} aside={unlocked ? undefined : <PlanTag plan="luxe" />}>
      <div className={unlocked ? "" : "pointer-events-none opacity-55"} aria-disabled={!unlocked || undefined}>{body}</div>
      {!unlocked ? (
        <div className="mt-5 border-t border-[var(--pl-line)] pt-4">
          <p className="text-[14px] leading-snug">{t("inv.luxeBody", { plan: PLANS.luxe.name })}</p>
          <button onClick={() => openUpgrade("motion")} className="pl-act mt-3 w-full">
            {t("inv.once", { plan: PLANS.luxe.name, price: formatPrice(PLANS.luxe.price, currency) })}
          </button>
        </div>
      ) : (
        <p className="mt-4 text-[13px] text-[var(--pl-ink-2)]">{t("inv.heard")}</p>
      )}
    </Panel>
  );
}

/* ------------------------------ import designs ------------------------------ */

function compressImage(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const url = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => {
      const max = 1400;
      const scale = Math.min(1, max / Math.max(img.width, img.height));
      const canvas = document.createElement("canvas");
      canvas.width = Math.round(img.width * scale);
      canvas.height = Math.round(img.height * scale);
      const c = canvas.getContext("2d");
      if (!c) { URL.revokeObjectURL(url); reject(new Error("no canvas")); return; }
      c.drawImage(img, 0, 0, canvas.width, canvas.height);
      URL.revokeObjectURL(url);
      resolve(canvas.toDataURL("image/jpeg", 0.85));
    };
    img.onerror = () => { URL.revokeObjectURL(url); reject(new Error("bad image")); };
    img.src = url;
  });
}

function ImportDesignsModal({ open, onClose }: { open: boolean; onClose: () => void }) {
  const { db, patch, toast } = useApp();
  const { t } = useT();
  const [dragOver, setDragOver] = useState(false);
  const [busy, setBusy] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const importFiles = async (files: FileList | File[]) => {
    const list = Array.from(files).filter((f) => f.type.startsWith("image/"));
    if (!list.length) { toast(t("inv.i.onlyImg"), t("inv.i.onlyImg.body"), "warn"); return; }
    setBusy(true);
    let used = db.customTemplates.reduce((s, c) => s + (c.dataUrl?.length ?? c.html?.length ?? 0), 0);
    const added: typeof db.customTemplates = [];
    for (const f of list) {
      if (used > 4 * 1024 * 1024) { toast(t("inv.i.full"), t("inv.i.full.body"), "warn"); break; }
      const pretty = f.name.replace(/\.[^.]+$/, "").replace(/[-_]+/g, " ").replace(/\b\w/g, (ch: string) => ch.toUpperCase()) || t("inv.i.myDesign");
      try {
        const dataUrl = await compressImage(f);
        used += dataUrl.length;
        added.push({ id: `ct-${Date.now()}-${added.length}`, name: pretty, dataUrl, html: null, addedAt: Date.now() });
      } catch { toast(t("inv.i.cantRead", { name: f.name }), undefined, "warn"); }
    }
    if (added.length) {
      patch({ customTemplates: [...added, ...db.customTemplates] });
      playChime("sparkle");
      toast(
        added.length === 1 ? t("inv.i.added1", { name: added[0].name }) : t("inv.i.addedN", { n: added.length }),
        t("inv.i.added.body"),
      );
    }
    setBusy(false);
  };

  return (
    <Modal open={open} onClose={onClose} label={t("inv.i.label")}>
      <div className="p-7 sm:p-8">
        <h2 className="font-display text-[30px] leading-none">{t("inv.useOwn")}</h2>
        <p className="mt-3 text-[14.5px] leading-relaxed text-[var(--pl-ink-2)]">
          {t("inv.i.body", { plan: PLANS[FEATURES.customDesigns.plan].name })}
        </p>

        <button
          onClick={() => inputRef.current?.click()}
          onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
          onDragLeave={() => setDragOver(false)}
          onDrop={(e) => { e.preventDefault(); setDragOver(false); void importFiles(e.dataTransfer.files); }}
          className={`mt-6 flex w-full cursor-pointer flex-col items-center gap-2.5 rounded-[3px] border border-dashed px-6 py-10 text-center transition ${dragOver ? "border-[var(--pl-gold)] bg-[rgb(201_168_106/.14)]" : "border-[rgb(28_26_23/.25)] hover:border-[var(--pl-bronze)]"}`}
        >
          <UploadCloud size={22} strokeWidth={1.4} className="text-[var(--pl-bronze)]" aria-hidden="true" />
          <span className="text-[15px]">{busy ? t("inv.i.reading") : dragOver ? t("inv.i.letGo") : t("inv.i.drop")}</span>
          <span className="text-[12.5px] text-[var(--pl-ink-2)]">{t("inv.i.types")}</span>
        </button>
        <input ref={inputRef} type="file" accept="image/*" multiple className="hidden" aria-label={t("inv.i.choose")}
          onChange={(e) => { if (e.target.files?.length) void importFiles(e.target.files); e.target.value = ""; }} />

        {db.customTemplates.length > 0 && (
          <p className="mt-4 text-center text-[13px] text-[var(--pl-ink-2)]">
            {t(db.customTemplates.length === 1 ? "inv.i.count1" : "inv.i.countN", { n: db.customTemplates.length })}
          </p>
        )}

        <div className="mt-7 flex justify-end">
          <button onClick={onClose} className="pl-act">{t("inv.done")}</button>
        </div>
      </div>
    </Modal>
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

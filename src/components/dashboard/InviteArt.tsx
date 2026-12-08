/**
 * The built-in invitation artwork, for the planner and for guests (GuestInvite).
 * Its own file so a guest's page never downloads the invitation editor.
 */
import React from "react";
import { motion } from "framer-motion";
import { Heart } from "lucide-react";
import { Template, fmtDate } from "../../lib/data";
import { Editable, joinNames, splitNames } from "./Editable";
import { SafeImg } from "../ui";
import { useT } from "../../lib/i18n";

/* ------------------------------ invite artwork ------------------------------ */

export function resolveColors(t: Template, cfgColors: { bg: string; ink: string; accent: string } | null) {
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

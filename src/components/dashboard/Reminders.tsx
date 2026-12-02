import { useEffect, useMemo, useRef, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { AnimatePresence, motion } from "framer-motion";
import { AlertTriangle, Bell, CalendarClock, Heart, Lightbulb, X } from "lucide-react";
import { useApp, usePrefersReducedMotion } from "../../lib/store";
import { toDayKey } from "../../lib/data";
import {
  type Nudge, type NudgeState, hideNudge, loadNudgeState, nudgesFor, saveNudgeState, visibleNudges,
} from "../../lib/nudges";
import { useT } from "../../lib/i18n";

/**
 * Reminders in the planner (Block 22): a bell with a count, a panel listing
 * what needs attention, and once a day a small card with the most
 * important one. Built from the couple's own plan (lib/nudges.ts); what
 * they hide is remembered on this device.
 */
const TONE: Record<Nudge["tone"], { icon: React.ReactNode; ring: string }> = {
  urgent: { icon: <AlertTriangle size={15} />, ring: "bg-blush-soft text-blush-deep" },
  attention: { icon: <CalendarClock size={15} />, ring: "bg-gold-soft text-gold-deep" },
  celebrate: { icon: <Heart size={15} />, ring: "bg-sage-soft text-sage-deep" },
  tip: { icon: <Lightbulb size={15} />, ring: "bg-lav-soft text-lav-deep" },
};

const today = () => toDayKey(new Date().toISOString());

function NudgeRow({ n, onGo, onHide }: { n: Nudge; onGo: () => void; onHide: () => void }) {
  const { t } = useT();
  return (
    <li className="flex gap-3 px-4 py-3.5">
      <span className={`mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-full ${TONE[n.tone].ring}`} aria-hidden="true">{TONE[n.tone].icon}</span>
      <div className="min-w-0 flex-1">
        <p className="text-[0.88rem] font-medium leading-snug text-ink">{n.title}</p>
        <p className="mt-0.5 text-[0.8rem] leading-snug text-ink-2">{n.body}</p>
        <div className="mt-2 flex flex-wrap items-center gap-3">
          {n.action && (
            <button onClick={onGo} className="text-[0.78rem] font-medium text-ink underline underline-offset-4 cursor-pointer">{n.action.label}</button>
          )}
          <button onClick={onHide} className="text-[0.78rem] font-medium text-ink-mute transition hover:text-ink cursor-pointer">
            {n.once ? t("rm.dismiss") : t("rm.hide")}
          </button>
        </div>
      </div>
    </li>
  );
}

export default function Reminders() {
  const { db, weddingId } = useApp();
  const { t } = useT();
  const reduced = usePrefersReducedMotion();
  const navigate = useNavigate();
  const [state, setState] = useState<NudgeState>(() => loadNudgeState(weddingId));
  const [open, setOpen] = useState(false);
  const [popped, setPopup] = useState<Nudge | null>(null);
  const day = today();

  useEffect(() => { setState(loadNudgeState(weddingId)); }, [weddingId]);

  const all = useMemo(() => nudgesFor(db, day, t), [db, day, t]);
  const shown = visibleNudges(all, state, day);
  // the card as the plan says it now: the couple's language may arrive after it opened
  const popup = popped && (all.find((n) => n.id === popped.id) ?? popped);

  const update = (next: NudgeState) => { setState(next); saveNudgeState(weddingId, next); };
  const hide = (n: Nudge) => { update(hideNudge(state, n, day)); if (popup?.id === n.id) setPopup(null); };
  const go = (n: Nudge) => { setOpen(false); setPopup(null); if (n.action) navigate(n.action.to); };

  // once a day, the most important reminder gets a small card of its own
  const top = shown.find((n) => n.tone !== "tip");
  useEffect(() => {
    if (!top || state.popupDay === day) return;
    const timer = window.setTimeout(() => {
      setPopup(top);
      update({ ...state, popupDay: day });
    }, 1200);
    return () => window.clearTimeout(timer);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [top?.id, state.popupDay, day]);

  // the card says its piece and goes: it used to stay over the top of every
  // page until closed. The bell keeps the full list.
  const { pathname } = useLocation();
  const shownOn = useRef(pathname);
  useEffect(() => {
    if (!popped) return;
    shownOn.current = pathname;
    const timer = window.setTimeout(() => setPopup(null), 9000);
    return () => window.clearTimeout(timer);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [popped]);
  useEffect(() => { if (pathname !== shownOn.current) setPopup(null); }, [pathname]);

  return (
    <div className="relative">
      <button
        onClick={() => { setOpen((o) => !o); setPopup(null); }}
        aria-label={shown.length ? t("rm.titleN", { n: shown.length }) : t("rm.title")} aria-expanded={open}
        className="relative flex h-10 w-10 items-center justify-center rounded-full transition hover:bg-[color-mix(in_srgb,currentColor_8%,transparent)] cursor-pointer"
      >
        <Bell size={18} strokeWidth={1.6} />
        {shown.length > 0 && (
          <span className="absolute right-0.5 top-0.5 flex h-[17px] min-w-[17px] items-center justify-center rounded-full bg-[#c9a86a] px-1 text-[10.5px] font-medium text-[#0f0e0d]" aria-hidden="true">
            {shown.length > 9 ? "9+" : shown.length}
          </span>
        )}
      </button>

      {/* on a phone the bell sits in from the edge: hung from it, the panel and the card had
          their left side off screen, so there they hang from the top bar */}
      <AnimatePresence>
        {open && (
          <>
            <motion.button className="fixed inset-0 z-40 cursor-default" exit={{ pointerEvents: "none" }} onClick={() => setOpen(false)} aria-label={t("rm.close")} />
            <motion.div
              role="dialog" aria-label={t("rm.title")}
              initial={reduced ? false : { opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: 6 }}
              transition={{ duration: 0.18 }}
              className="absolute right-0 top-12 z-50 w-[22rem] max-sm:fixed max-sm:inset-x-4 max-sm:top-16 max-sm:w-auto overflow-hidden rounded-2xl border border-ink/10 bg-cream shadow-glass"
            >
              <div className="flex items-center justify-between border-b border-ink/8 px-4 py-3">
                <p className="text-[0.86rem] font-medium text-ink">{t("rm.title")}</p>
                <button onClick={() => setOpen(false)} aria-label={t("rm.x")} className="rounded-full p-1 text-ink-mute hover:text-ink cursor-pointer"><X size={15} /></button>
              </div>
              {shown.length ? (
                <ul className="max-h-[min(60vh,calc(100dvh-13rem))] divide-y divide-ink/8 overflow-y-auto">
                  {shown.map((n) => <NudgeRow key={n.id} n={n} onGo={() => go(n)} onHide={() => hide(n)} />)}
                </ul>
              ) : (
                <p className="px-4 py-6 text-center text-[0.84rem] text-ink-2">{t("rm.none")}</p>
              )}
            </motion.div>
          </>
        )}
      </AnimatePresence>

      <AnimatePresence>
        {popup && !open && (
          <motion.aside
            role="status" aria-label={t("rm.one")}
            initial={reduced ? false : { opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }} exit={reduced ? undefined : { opacity: 0, y: -6 }}
            transition={{ duration: 0.25 }}
            className="absolute right-0 top-12 z-30 w-[20rem] max-sm:fixed max-sm:inset-x-4 max-sm:top-16 max-sm:w-auto rounded-2xl border border-ink/10 bg-cream p-1 shadow-glass"
          >
            <ul><NudgeRow n={popup} onGo={() => go(popup)} onHide={() => hide(popup)} /></ul>
            {shown.length > 1 && (
              <button onClick={() => { setPopup(null); setOpen(true); }} className="w-full border-t border-ink/8 px-4 py-2.5 text-left text-[0.78rem] font-medium text-ink-2 hover:text-ink cursor-pointer">
                {t("rm.all", { n: shown.length })}
              </button>
            )}
            <button onClick={() => setPopup(null)} aria-label={t("rm.closeOne")} className="absolute right-2 top-2 rounded-full p-1 text-ink-mute hover:text-ink cursor-pointer"><X size={14} /></button>
          </motion.aside>
        )}
      </AnimatePresence>
    </div>
  );
}

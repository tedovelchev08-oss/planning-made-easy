import { useMemo, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { ChevronLeft, ChevronRight, Clock3, Heart, Inbox } from "lucide-react";
import { Task, toDayKey } from "../../lib/data";
import { useApp } from "../../lib/store";
import { usePrefersReducedMotion } from "../../lib/hooks";
import { playChime } from "../../lib/sound";
import { useT } from "../../lib/i18n";

const dayKeyOf = (d: Date) => toDayKey(d.toISOString());

/** "Mo".."Su" in the couple's language (1 January 2024 was a Monday) */
const weekdays = (locale: string) =>
  Array.from({ length: 7 }, (_, i) => new Date(2024, 0, 1 + i).toLocaleDateString(locale, { weekday: "short" }).slice(0, 2));

interface DayInfo {
  tasks: Task[];
  wedding: boolean;
  deadline: boolean;
}

/**
 * The interactive planning calendar — every task with a due date, the RSVP
 * deadline and the wedding day itself are marked. Tap any day to see what
 * the plan holds for it, and tick tasks off right from here.
 */
export default function CalendarCard() {
  const { db, patch } = useApp();
  const { t: tr, locale } = useT();
  const reduced = usePrefersReducedMotion();
  const today = new Date();
  const todayIso = dayKeyOf(today);

  const [month, setMonth] = useState(() => new Date(today.getFullYear(), today.getMonth(), 1));
  const [selected, setSelected] = useState(todayIso);

  const deadlineIso = useMemo(() => {
    const d = new Date(db.wedding.date);
    d.setDate(d.getDate() - 30);
    return dayKeyOf(d);
  }, [db.wedding.date]);

  const byDay = useMemo(() => {
    const m = new Map<string, DayInfo>();
    const get = (k: string) => {
      let e = m.get(k);
      if (!e) { e = { tasks: [], wedding: false, deadline: false }; m.set(k, e); }
      return e;
    };
    db.tasks.forEach((t) => { if (t.due) get(toDayKey(t.due)).tasks.push(t); });
    get(toDayKey(db.wedding.date)).wedding = true;
    get(deadlineIso).deadline = true;
    return m;
  }, [db.tasks, db.wedding.date, deadlineIso]);

  const cells = useMemo(() => {
    const first = new Date(month.getFullYear(), month.getMonth(), 1);
    const offset = (first.getDay() + 6) % 7; // Monday-first
    const daysIn = new Date(month.getFullYear(), month.getMonth() + 1, 0).getDate();
    const arr: (string | null)[] = Array.from({ length: offset }, () => null);
    for (let d = 1; d <= daysIn; d++) arr.push(dayKeyOf(new Date(month.getFullYear(), month.getMonth(), d)));
    return arr;
  }, [month]);

  const shiftMonth = (n: number) =>
    setMonth((m) => new Date(m.getFullYear(), m.getMonth() + n, 1));

  const isCurrentMonth = month.getFullYear() === today.getFullYear() && month.getMonth() === today.getMonth();

  const sel = byDay.get(selected);
  const selDate = new Date(`${selected}T12:00:00`);
  const selLabel = selDate.toLocaleDateString(locale, { weekday: "long", month: "long", day: "numeric" });

  const toggle = (t: Task) => {
    playChime(t.done ? "undo" : "done");
    patch({ tasks: db.tasks.map((x) => (x.id === t.id ? { ...x, done: !x.done } : x)) });
  };

  const who = (t: Task) =>
    t.assignee === "A" ? db.wedding.partnerA : t.assignee === "T" ? db.wedding.partnerB : tr("pl.together");

  const hasAnything = (info?: DayInfo) => !!info && (info.tasks.length > 0 || info.wedding || info.deadline);

  return (
    <section className="pl-card p-6" aria-label={tr("cal.label")}>
      <div className="flex items-center justify-between gap-2">
        <h3 className="font-display text-[26px] leading-none text-ink">{tr("cal.title")}</h3>
        <div className="flex items-center gap-1.5">
          {!isCurrentMonth && (
            <button
              onClick={() => { setMonth(new Date(today.getFullYear(), today.getMonth(), 1)); setSelected(todayIso); }}
              className="rounded-full border border-[rgb(122_92_40/.35)] px-3 py-1.5 text-[12px] font-medium text-[#7a5c28] transition hover:bg-[rgb(122_92_40/.08)] cursor-pointer"
            >
              {tr("cal.today")}
            </button>
          )}
          <button onClick={() => shiftMonth(-1)} aria-label={tr("cal.prev")} className="rounded-full p-1.5 text-ink-mute transition hover:bg-ink/5 hover:text-ink cursor-pointer"><ChevronLeft size={16} /></button>
          <span className="min-w-[7.5rem] text-center text-[0.85rem] font-medium text-ink">
            {month.toLocaleDateString(locale, { month: "long", year: "numeric" })}
          </span>
          <button onClick={() => shiftMonth(1)} aria-label={tr("cal.next")} className="rounded-full p-1.5 text-ink-mute transition hover:bg-ink/5 hover:text-ink cursor-pointer"><ChevronRight size={16} /></button>
        </div>
      </div>

      <div className="mt-4 grid grid-cols-7 gap-1 text-center" role="grid" aria-label={month.toLocaleDateString(locale, { month: "long", year: "numeric" })}>
        {weekdays(locale).map((d) => (
          <span key={d} className="pb-1 text-[0.6rem] font-medium uppercase tracking-[0.14em] text-ink-mute">{d}</span>
        ))}
        {cells.map((dayIso, i) => {
          if (!dayIso) return <span key={`x${i}`} aria-hidden="true" />;
          const info = byDay.get(dayIso);
          const isSel = dayIso === selected;
          const isToday = dayIso === todayIso;
          const marked = hasAnything(info);
          const n = dayIso.slice(8);
          const spoken = new Date(`${dayIso}T12:00:00`).toLocaleDateString(locale, { month: "long", day: "numeric" });
          return (
            <button
              key={dayIso}
              role="gridcell"
              onClick={() => setSelected(dayIso)}
              aria-label={marked ? tr("cal.has", { date: spoken }) : spoken}
              aria-pressed={isSel}
              className={`relative flex aspect-square flex-col items-center justify-center rounded-xl text-[0.8rem] font-medium transition-all duration-200 cursor-pointer ${
                isSel
                  ? "bg-ink text-cream shadow-card scale-[1.04]"
                  : marked
                  ? "bg-white/80 text-ink hover:bg-white hover:shadow-sm"
                  : "text-ink-2 hover:bg-white/70"
              } ${isToday && !isSel ? "ring-2 ring-gold/70" : ""}`}
            >
              {n}
              <span className="mt-0.5 flex h-1.5 items-center gap-[3px]">
                {info?.wedding && <Heart size={7} fill={isSel ? "#e3cfa5" : "#9a7a3f"} className={isSel ? "text-blush" : "text-blush-deep"} />}
                {info?.deadline && !info.wedding && <span className={`h-1.5 w-1.5 rounded-full ${isSel ? "bg-lav" : "bg-lav-deep"}`} />}
                {info && info.tasks.filter((t) => !t.done).slice(0, 2).map((t) => (
                  <span key={t.id} className={`h-1.5 w-1.5 rounded-full ${isSel ? "bg-gold" : "bg-gold-deep"}`} />
                ))}
                {info && info.tasks.some((t) => t.done) && info.tasks.every((t) => t.done) && (
                  <span className={`h-1.5 w-1.5 rounded-full ${isSel ? "bg-sage" : "bg-sage-deep/70"}`} />
                )}
              </span>
            </button>
          );
        })}
      </div>

      {/* selected day */}
      <AnimatePresence mode="wait">
        <motion.div
          key={selected}
          initial={reduced ? false : { opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          exit={reduced ? undefined : { opacity: 0, y: -6 }}
          transition={{ duration: 0.28, ease: [0.22, 1, 0.36, 1] }}
          className="mt-4 rounded-2xl border border-ink/8 bg-cream/70 p-4"
          aria-live="polite"
        >
          <div className="flex items-baseline justify-between gap-2">
            <p className="font-display text-[1.02rem] text-ink">{selLabel}</p>
            {selected === db.wedding.date && <span className="rounded-full bg-blush-soft px-2.5 py-1 text-[0.6rem] font-medium uppercase tracking-wide text-blush-deep">{tr("cal.theDay")}</span>}
            {selected === deadlineIso && <span className="rounded-full bg-lav-soft px-2.5 py-1 text-[0.6rem] font-medium uppercase tracking-wide text-lav-deep">{tr("cal.deadline")}</span>}
          </div>

          {!sel || !hasAnything(sel) ? (
            <p className="mt-3 text-[0.85rem] font-medium text-ink-mute">
              {tr("cal.quiet")} <span className="font-display italic text-ink-2">{tr("cal.quiet.more")}</span>
            </p>
          ) : (
            <ul className="mt-3 space-y-2">
              {sel.wedding && (
                <li className="flex items-center gap-3 rounded-xl bg-blush-soft/70 px-3.5 py-2.5">
                  <Heart size={15} fill="#9a7a3f" className="text-blush-deep" />
                  <span className="flex-1 text-[0.88rem] font-medium text-ink">{tr("cal.wedding")}</span>
                  <span className="font-display text-[0.8rem] italic text-blush-deep">{tr("cal.atLast")}</span>
                </li>
              )}
              {sel.deadline && (
                <li className="flex items-center gap-3 rounded-xl bg-lav-soft/70 px-3.5 py-2.5">
                  <Inbox size={15} className="text-lav-deep" />
                  <span className="flex-1 text-[0.88rem] font-medium text-ink">{tr("cal.deadline")}</span>
                  <span className="text-[0.68rem] font-medium text-lav-deep">{tr("cal.30")}</span>
                </li>
              )}
              {sel.tasks.map((t) => (
                <li key={t.id}>
                  <button
                    onClick={() => toggle(t)}
                    aria-pressed={t.done}
                    className={`group flex w-full items-center gap-3 rounded-xl border px-3.5 py-2.5 text-left transition-all duration-300 cursor-pointer ${
                      t.done ? "border-sage/50 bg-sage-soft/50" : "border-ink/10 bg-white/80 hover:border-gold/60 hover:shadow-sm"
                    }`}
                  >
                    <span className={`flex h-5 w-5 shrink-0 items-center justify-center rounded-full border-2 transition-all ${t.done ? "border-sage-deep bg-sage-deep" : "border-ink/25 group-hover:border-gold"}`}>
                      {t.done && (
                        <svg viewBox="0 0 24 24" width="11" height="11" fill="none" stroke="#f7f2e8" strokeWidth="3.4" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                          <path d="M4.5 12.5l5 5 10-11" className="check-draw" />
                        </svg>
                      )}
                    </span>
                    <span className="min-w-0 flex-1">
                      <span className={`block truncate text-[0.86rem] font-medium ${t.done ? "text-ink-mute line-through decoration-sage-deep/50" : "text-ink"}`}>{t.title}</span>
                      <span className="text-[0.66rem] font-medium text-ink-mute">{tr(`tl.${t.phase}`)} · {who(t)}</span>
                    </span>
                    {selected === todayIso && !t.done && (
                      <span className="flex items-center gap-1 rounded-full bg-gold-soft px-2 py-0.5 text-[0.58rem] font-medium uppercase tracking-wide text-gold-deep"><Clock3 size={9} /> {tr("cal.todayTag")}</span>
                    )}
                  </button>
                </li>
              ))}
            </ul>
          )}
        </motion.div>
      </AnimatePresence>

      <div className="mt-3.5 flex flex-wrap items-center gap-x-4 gap-y-1 text-[0.62rem] font-medium text-ink-mute">
        <span className="flex items-center gap-1.5"><span className="h-1.5 w-1.5 rounded-full bg-gold-deep" /> {tr("cal.k.task")}</span>
        <span className="flex items-center gap-1.5"><span className="h-1.5 w-1.5 rounded-full bg-sage-deep/70" /> {tr("cal.k.done")}</span>
        <span className="flex items-center gap-1.5"><span className="h-1.5 w-1.5 rounded-full bg-lav-deep" /> {tr("cal.deadline")}</span>
        <span className="flex items-center gap-1.5"><Heart size={8} fill="#9a7a3f" className="text-blush-deep" /> {tr("cal.k.wedding")}</span>
      </div>
    </section>
  );
}

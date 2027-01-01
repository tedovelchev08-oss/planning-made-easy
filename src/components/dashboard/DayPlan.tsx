/**
 * The wedding day, hour by hour: what happens, where, and who does it. Written
 * once, then printed or sent to the people who work that day. Guests never
 * see it: their hours are on the invitation.
 */
import { useMemo, useState } from "react";
import { Plus, Printer, Send, Trash2 } from "lucide-react";
import type { RunStep } from "../../lib/data";
import { RUN_LIMITS, hourOf, inOrder, runText, usualDay } from "../../lib/runSheet";
import { useApp } from "../../lib/store";
import { useT } from "../../lib/i18n";
import { can } from "../../lib/plans";
import { newId } from "../../lib/api";
import { putBack } from "../../lib/storeData";
import { fmtDate } from "../../lib/data";
import { Field, Modal, btn, inputCls } from "../ui";
import DaySheet from "./DaySheet";

const quiet = "inline-flex min-h-11 items-center gap-2 rounded-[2px] border border-[var(--pl-line)] bg-[var(--pl-card)] px-3.5 text-[13.5px] transition hover:border-tint/30 sm:min-h-10 cursor-pointer";

export function DayPlan() {
  const { db, setDb, toast, openUpgrade } = useApp();
  const { t } = useT();
  const steps = useMemo(() => inOrder(db.wedding.runSheet ?? []), [db.wedding.runSheet]);
  const [editing, setEditing] = useState<RunStep | null>(null);
  const isNew = !!editing && !steps.some((s) => s.id === editing.id);
  const change = (to: (now: RunStep[]) => RunStep[]) => setDb((d) => ({ ...d, wedding: { ...d.wedding, runSheet: to(d.wedding.runSheet ?? []) } }));

  const people = [...new Set([...db.vendors.filter((v) => v.status === "Booked").map((v) => v.company), db.wedding.partnerA, db.wedding.partnerB].filter(Boolean))];
  const add = () => {
    if (steps.length >= RUN_LIMITS.steps) { toast(t("dy.full", { n: RUN_LIMITS.steps }), undefined, "warn"); return; }
    setEditing({ id: newId(), time: "", title: "", place: "", who: "" });
  };
  const start = () => { change(() => usualDay(db.invitation.designData?.schedule, db.vendors, t, newId)); toast(t("dy.started"), t("dy.started.body")); };
  const save = () => {
    if (!editing) return;
    if (!editing.title.trim()) { toast(t("dy.needTitle"), undefined, "warn"); return; }
    const step = { ...editing, title: editing.title.trim(), place: editing.place.trim(), who: editing.who.trim() };
    change((now) => (now.some((s) => s.id === step.id) ? now.map((s) => (s.id === step.id ? step : s)) : [...now, step]));
    setEditing(null);
  };
  const remove = (id: string) => {
    const before = db.wedding.runSheet ?? [];
    change((now) => now.filter((s) => s.id !== id));
    setEditing(null);
    toast(t("dy.removed"), before.find((s) => s.id === id)?.title, "info", { label: t("se.undo"), run: () => change((now) => putBack(now, before, new Set([id]))) });
  };
  const send = async () => {
    const day = fmtDate(db.wedding.date, { weekday: "long", day: "numeric", month: "long", year: "numeric" });
    const text = runText([db.wedding.names, day, [db.wedding.venue, db.wedding.location].filter(Boolean).join(", ")].filter(Boolean).join("\n"), steps);
    // a phone has its own sheet to send from; a computer copies
    if (navigator.share && window.matchMedia?.("(pointer: coarse)").matches) { try { await navigator.share({ text }); } catch { /* dismissed */ } return; }
    try { await navigator.clipboard.writeText(text); toast(t("dy.copied"), t("dy.copied.body")); } catch { toast(t("dy.noCopy"), undefined, "warn"); }
  };
  const print = () => (can(db.plan, "exports") ? window.print() : openUpgrade("exports"));

  return (
    <>
      <section className="pl-card" aria-label={t("dy.title")}>
        {steps.length === 0 ? (
          <div className="px-6 py-14 text-center">
            <p className="font-display text-[28px] leading-tight">{t("dy.empty")}</p>
            <p className="mx-auto mt-2 max-w-md text-[15px] text-[var(--pl-ink-2)]">{t("dy.empty.body")}</p>
            <div className="mt-6 flex flex-wrap justify-center gap-2">
              <button onClick={start} className={btn.ink}>{t("dy.start")}</button>
              <button onClick={add} className={btn.ghost}>{t("dy.blank")}</button>
            </div>
          </div>
        ) : (
          <>
            <div className="flex flex-wrap items-center gap-2 border-b border-[var(--pl-line)] px-4 py-3 sm:px-6">
              <p className="mr-auto basis-full text-[13.5px] text-[var(--pl-ink-2)] sm:basis-auto">{t("dy.note")}</p>
              <button onClick={send} className={quiet}><Send size={15} strokeWidth={1.6} /> {t("dy.send")}</button>
              <button onClick={print} className={quiet}><Printer size={15} strokeWidth={1.6} /> {t("dy.print")}</button>
            </div>
            <ol>
              {steps.map((s) => (
                <li key={s.id} className="pl-row">
                  <button onClick={() => setEditing({ ...s })} aria-label={t("dy.edit", { title: s.title })}
                    className="grid w-full grid-cols-[84px_minmax(0,1fr)] gap-x-4 px-4 py-3.5 text-left transition hover:bg-tint/[2.5%] sm:grid-cols-[110px_minmax(0,1.3fr)_minmax(0,1fr)] sm:px-6 cursor-pointer">
                    <span className="font-display text-[21px] leading-tight tabular-nums">{s.time ? hourOf(s.time) : "—"}</span>
                    <span className="min-w-0">
                      <span className="block text-[15.5px] leading-snug">{s.title}</span>
                      {s.place && <span className="block text-[13px] text-[var(--pl-ink-2)]">{s.place}</span>}
                    </span>
                    {s.who && <span className="col-start-2 text-[13.5px] text-[var(--pl-ink-2)] sm:col-start-3 sm:self-center">{s.who}</span>}
                  </button>
                </li>
              ))}
            </ol>
            <div className="border-t border-[var(--pl-line)] px-4 py-3 sm:px-6">
              <button onClick={add} className="inline-flex min-h-11 items-center gap-2 text-[14.5px] text-bronze underline underline-offset-4 cursor-pointer"><Plus size={15} strokeWidth={1.8} /> {t("dy.add")}</button>
            </div>
          </>
        )}
      </section>

      <Modal guard open={!!editing} onClose={() => setEditing(null)} onEnter={save} label={t(isNew ? "dy.add" : "dy.change")}>
        {editing && (
          <div className="p-7 sm:p-8">
            <h2 className="pr-8 font-display text-2xl text-ink">{t(isNew ? "dy.add" : "dy.change")}</h2>
            <div className="mt-6 grid gap-4 sm:grid-cols-[140px_minmax(0,1fr)]">
              <Field label={t("dy.f.time")}><input type="time" className={inputCls} value={editing.time} onChange={(e) => setEditing({ ...editing, time: e.target.value })} /></Field>
              <Field label={t("dy.f.what")}><input className={inputCls} maxLength={RUN_LIMITS.title} value={editing.title} onChange={(e) => setEditing({ ...editing, title: e.target.value })} placeholder={t("dy.f.what.ph")} autoFocus={isNew} /></Field>
              <div className="sm:col-span-2"><Field label={t("dy.f.where")}><input className={inputCls} maxLength={RUN_LIMITS.place} value={editing.place} onChange={(e) => setEditing({ ...editing, place: e.target.value })} placeholder={t("dy.f.where.ph")} /></Field></div>
              <div className="sm:col-span-2"><Field label={t("dy.f.who")}><input className={inputCls} list="day-people" maxLength={RUN_LIMITS.who} value={editing.who} onChange={(e) => setEditing({ ...editing, who: e.target.value })} placeholder={t("dy.f.who.ph")} /></Field></div>
              <datalist id="day-people">{people.map((p) => <option key={p} value={p} />)}</datalist>
            </div>
            <div className="mt-7 flex flex-wrap items-center justify-end gap-3">
              {!isNew && <button onClick={() => remove(editing.id)} className="mr-auto inline-flex min-h-11 items-center gap-1.5 text-[14px] text-no underline underline-offset-4 cursor-pointer"><Trash2 size={15} strokeWidth={1.6} /> {t("dy.remove")}</button>}
              <button onClick={() => setEditing(null)} className={btn.ghost}>{t("pl.cancel")}</button>
              <button onClick={save} className={btn.ink}>{t("gu.save")}</button>
            </div>
          </div>
        )}
      </Modal>
      <DaySheet steps={steps} />
    </>
  );
}

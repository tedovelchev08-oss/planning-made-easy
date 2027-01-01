/**
 * The couple's menu: their own dishes, in their words. The planner offers
 * them for each guest, and the invitation asks guests to choose one.
 * Renaming a dish here renames it for everyone who already has it.
 */
import { useEffect, useRef, useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import { MENU_LIMITS, menuOf } from "../../../api/_lib/guestDetails";
import { useApp } from "../../lib/store";
import { useT } from "../../lib/i18n";
import { can } from "../../lib/plans";
import { mealName, renameDishes } from "../../lib/menu";
import { Modal, PlanTag, btn, inputCls } from "../ui";

type Row = { key: number; was: string | null; text: string };

export function MenuWindow({ open, onClose }: { open: boolean; onClose: () => void }) {
  const { db, setDb, toast, openUpgrade } = useApp();
  const { t } = useT();
  const [rows, setRows] = useState<Row[]>([]);
  const [ask, setAsk] = useState(true);
  const [changed, setChanged] = useState(false);
  const next = useRef(0);
  const included = can(db.plan, "rsvpDetails");
  const row = (was: string | null): Row => ({ key: next.current++, was, text: mealName(was, t) });

  useEffect(() => {
    if (!open) return;
    const menu = menuOf(db.invitation.designData?.menu);
    setRows(menu.length ? menu.map(row) : [row(null), row(null)]);
    setAsk(db.invitation.meal);
    setChanged(false);
    // read once as it opens: a partner's edit meanwhile must not wipe what is being typed
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open]);

  const edit = (change: (r: Row[]) => Row[]) => { setRows(change); setChanged(true); };
  const save = () => {
    // a dish left as it was shown keeps what is stored
    const now = rows.map((r) => ({ was: r.was, now: r.was && r.text.trim() === mealName(r.was, t) ? r.was : r.text.trim() }));
    const menu = menuOf(now.map((r) => r.now));
    setDb((d) => ({
      ...d,
      guests: renameDishes(d.guests, now),
      invitation: { ...d.invitation, meal: included ? ask : d.invitation.meal, designData: { ...(d.invitation.designData ?? {}), menu } },
    }));
    toast(t("mn.saved"), menu.length && included && ask ? t("mn.saved.ask") : undefined);
    onClose();
  };
  const chose = (r: Row) => (r.was ? db.guests.filter((g) => g.meal === r.was).length : 0);

  return (
    <Modal open={open} onClose={onClose} onEnter={save} label={t("mn.title")} unsaved={changed}>
      <div className="p-7 sm:p-8">
        <h2 className="font-display text-[28px] leading-none text-ink">{t("mn.title")}</h2>
        <p className="mt-2 text-[14px] text-ink-2">{t("mn.body")}</p>
        <ul className="mt-5 space-y-2.5">
          {rows.map((r, i) => (
            <li key={r.key}>
              <div className="flex items-center gap-2">
                <input className={inputCls} value={r.text} maxLength={MENU_LIMITS.dish} autoFocus={i === 0 && !r.was}
                  aria-label={t("mn.dish", { n: i + 1 })} placeholder={t(i === 0 ? "mn.dish.ph" : "mn.dish.ph2")}
                  onChange={(e) => edit((all) => all.map((x) => (x.key === r.key ? { ...x, text: e.target.value } : x)))} />
                <button type="button" onClick={() => edit((all) => all.filter((x) => x.key !== r.key))} aria-label={t("mn.remove", { name: r.text || t("mn.dish", { n: i + 1 }) })}
                  className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full text-ink-2 transition hover:bg-tint/5 hover:text-no cursor-pointer"><Trash2 size={15} strokeWidth={1.6} /></button>
              </div>
              {chose(r) > 0 && <p className="mt-1 text-[12.5px] text-ink-2">{t("mn.chose", { n: chose(r) })}</p>}
            </li>
          ))}
        </ul>
        {rows.length < MENU_LIMITS.dishes && (
          <button type="button" onClick={() => edit((all) => [...all, row(null)])} className="mt-3 inline-flex min-h-11 items-center gap-1.5 text-[14px] text-bronze underline underline-offset-4 cursor-pointer"><Plus size={15} strokeWidth={1.6} /> {t("mn.add")}</button>
        )}
        <button type="button" aria-pressed={ask && included} onClick={() => { if (!included) { openUpgrade("rsvpDetails"); return; } setAsk(!ask); setChanged(true); }}
          className="pl-row mt-4 flex min-h-[52px] w-full items-center justify-between gap-3 border-t border-[var(--pl-line)] py-3 text-left cursor-pointer">
          <span>
            <span className="flex flex-wrap items-center gap-x-3 gap-y-1 text-[14.5px]">{t("mn.ask")} {!included && <PlanTag plan="celebration" />}</span>
            <span className="block text-[12.5px] text-ink-2">{t("mn.ask.help")}</span>
          </span>
          <span className="pl-switch shrink-0" aria-hidden="true" />
        </button>
        <div className="mt-6 flex justify-end gap-3">
          <button type="button" onClick={onClose} className={btn.ghost}>{t("pl.cancel")}</button>
          <button type="button" onClick={save} className={btn.ink}>{t("mn.save")}</button>
        </div>
      </div>
    </Modal>
  );
}

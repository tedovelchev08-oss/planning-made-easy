import { useState } from "react";
import { motion } from "framer-motion";
import { Pencil, Plus, Trash2 } from "lucide-react";
import { BudgetCategory, Vendor, catCommitted, catPaid, fmtMoney } from "../../lib/data";
import { useApp } from "../../lib/store";
import { useCountUp } from "../../lib/hooks";
import { Field, Modal, btn, inputCls } from "../ui";
import { useT } from "../../lib/i18n";
import { putBack } from "../../lib/storeData";
import { Payments } from "./Payments";

const PALETTE = ["#c9a86a", "#b8964f", "#8c826f", "#66704f", "#e3cfa5", "#cfc6b4", "#b4b99f", "#4a443b"];

/** committed minus what the category's own vendors already account for */
const vendorCommittedFor = (c: BudgetCategory, vendors: Vendor[]) =>
  vendors.filter((v) => v.budgetId === c.id && v.status === "Booked").reduce((s, v) => s + v.price, 0);

const vendorPaidFor = (c: BudgetCategory, vendors: Vendor[]) =>
  vendors.filter((v) => v.budgetId === c.id && v.status === "Booked").reduce((s, v) => s + v.payments.filter((p) => p.paid).reduce((a, p) => a + p.amount, 0), 0);

export default function Budget() {
  const { db, setDb, toast } = useApp();
  const { t } = useT();
  const [editing, setEditing] = useState<BudgetCategory | null>(null);
  const [adding, setAdding] = useState(false);
  const [newCat, setNewCat] = useState({ name: "", budget: "" });

  // the whole picture now reconciles: committed & paid are derived from
  // booked vendor schedules plus each category's manual amounts
  const total = db.budget.reduce((s, c) => s + c.budget, 0);
  const committed = db.budget.reduce((s, c) => s + catCommitted(c, db.vendors), 0);
  const paid = db.budget.reduce((s, c) => s + catPaid(c, db.vendors), 0);
  const remaining = total - committed;

  const shownCommitted = useCountUp(committed);
  const shownPaid = useCountUp(paid);
  const shownRemaining = useCountUp(remaining);

  const saveEditing = () => {
    if (!editing) return;
    // money already paid was promised too: "still to pay" can't go below nothing
    const next = { ...editing, manualCommitted: Math.max(editing.manualCommitted, editing.manualPaid) };
    setDb((d) => ({ ...d, budget: d.budget.map((c) => (c.id === next.id ? next : c)) }));
    toast(t("bu.updated"), t("bu.updated.body", { name: editing.name }));
    setEditing(null);
  };

  const addCategory = () => {
    const b = Number(newCat.budget);
    if (!newCat.name.trim() || !b || b <= 0) { toast(t("bu.needBoth"), t("bu.needBoth.body"), "warn"); return; }
    setDb((d) => ({
      ...d,
      budget: [...d.budget, { id: `b-${Date.now()}`, name: newCat.name.trim(), budget: b, manualCommitted: 0, manualPaid: 0, color: PALETTE[d.budget.length % PALETTE.length] }],
    }));
    toast(t("bu.added"), t("bu.added.body", { name: newCat.name.trim() }));
    setAdding(false);
    setNewCat({ name: "", budget: "" });
  };

  const removeCategory = (c: BudgetCategory) => {
    const before = db.budget;
    const linked = new Set(db.vendors.filter((v) => v.budgetId === c.id).map((v) => v.id));
    setDb((d) => ({ ...d, budget: d.budget.filter((x) => x.id !== c.id), vendors: d.vendors.map((v) => (v.budgetId === c.id ? { ...v, budgetId: null } : v)) }));
    toast(
      t("bu.removed", { name: c.name }),
      linked.size ? (linked.size === 1 ? t("bu.unlinkedOne") : t("bu.unlinked", { n: linked.size })) : undefined,
      "info",
      {
        label: t("se.undo"),
        run: () => setDb((d) => ({
          ...d,
          budget: putBack(d.budget, before, new Set([c.id])),
          vendors: d.vendors.map((v) => (linked.has(v.id) && !v.budgetId ? { ...v, budgetId: c.id } : v)),
        })),
      },
    );
  };

  const share = (part: number) => `${total > 0 ? Math.max(0, Math.min(100, (part / total) * 100)) : 0}%`;

  return (
    <div className="space-y-6">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="font-display text-[40px] leading-none sm:text-[46px]">{t("bu.title")}</h1>
          <p className="mt-2 text-[15px] text-[var(--pl-ink-2)]">
            {t("bu.sub", { total: fmtMoney(total) })}
          </p>
        </div>
        <button onClick={() => setAdding(true)} className="inline-flex h-10 items-center gap-2 rounded-[2px] bg-act px-4 text-[12px] font-medium uppercase tracking-[0.14em] text-on-act transition hover:bg-act-2 cursor-pointer">
          <Plus size={15} strokeWidth={1.8} /> {t("bu.add")}
        </button>
      </header>

      {/* where the money is */}
      <section className="pl-card px-6 py-6 sm:px-8" aria-label={t("bu.where")}>
        <div className="grid grid-cols-3 gap-4">
          {[
            [t("bu.paid"), shownPaid, "bg-[var(--pl-ink)]"],
            [t("bu.toPay"), shownCommitted - shownPaid, "bg-[var(--pl-gold)]"],
            [t("bu.toCommit"), shownRemaining, "bg-tint/12"],
          ].map(([label, value, dot]) => (
            <div key={label as string} className="flex flex-col justify-between">
              <p className="flex items-center gap-2 text-[13px] text-[var(--pl-ink-2)]"><span className={`h-2 w-2 rounded-full ${dot}`} aria-hidden="true" />{label}</p>
              <p className={`mt-1.5 font-display text-[24px] leading-none tabular-nums sm:text-[34px] ${(value as number) < 0 ? "text-no" : ""}`}>{fmtMoney(value as number)}</p>
            </div>
          ))}
        </div>
        <div className="mt-6 flex h-[6px] overflow-hidden rounded-full bg-tint/10" aria-hidden="true">
          <motion.span initial={{ width: 0 }} animate={{ width: share(paid) }} transition={{ duration: 1.2, ease: [0.22, 1, 0.36, 1] }} className="bg-[var(--pl-ink)]" />
          <motion.span initial={{ width: 0 }} animate={{ width: share(committed - paid) }} transition={{ duration: 1.2, delay: 0.15, ease: [0.22, 1, 0.36, 1] }} className="bg-[var(--pl-gold)]" />
        </div>
        {remaining < 0 && <p className="mt-3 text-[14px] text-no">{t("bu.over", { amount: fmtMoney(-remaining) })}</p>}
      </section>

      <Payments />

      {/* categories */}
      <section className="pl-card" aria-labelledby="cats-h">
        <div className="pl-card-h"><h2 id="cats-h">{t("bu.cats")}</h2><small>{db.budget.length}</small></div>
        {db.budget.length === 0 ? (
          <p className="px-6 py-6 text-[15px] text-[var(--pl-ink-2)]">{t("bu.empty")}</p>
        ) : (
          <ul>
            {db.budget.map((c) => {
              const cCommitted = catCommitted(c, db.vendors);
              const cPaid = catPaid(c, db.vendors);
              const over = cCommitted > c.budget;
              const linked = db.vendors.filter((v) => v.budgetId === c.id);
              const booked = linked.filter((v) => v.status === "Booked");
              const proposed = linked.filter((v) => v.status === "Proposal");
              const of = (n: number) => `${c.budget > 0 ? Math.min(100, (n / c.budget) * 100) : 0}%`;
              const from = [
                ...booked.map((v) => `${v.company} ${fmtMoney(v.price)}`),
                ...proposed.map((v) => t("bu.proposal", { company: v.company })),
                ...(c.manualCommitted > 0 ? [t("bu.other", { amount: fmtMoney(c.manualCommitted) })] : []),
              ];
              return (
                <li key={c.id} className="pl-row group px-6 py-4">
                  <div className="grid grid-cols-[minmax(0,1fr)_auto_auto] items-center gap-x-5 gap-y-2 md:grid-cols-[200px_minmax(0,1fr)_170px_120px_76px]">
                    <div className="flex min-w-0 items-baseline gap-3">
                      <span className="h-2.5 w-2.5 shrink-0 translate-y-[-1px] rounded-full ring-1 ring-dot" style={{ background: c.color }} aria-hidden="true" />
                      <span className="truncate text-[15.5px]">{c.name}</span>
                    </div>
                    <div className="order-last col-span-3 md:order-none md:col-span-1">
                      <div className="flex h-[5px] overflow-hidden rounded-full bg-tint/10" aria-hidden="true">
                        <span className="bg-[var(--pl-ink)]" style={{ width: of(cPaid) }} />
                        <span className={over ? "bg-no-dot" : "bg-[var(--pl-gold)]"} style={{ width: of(Math.max(0, cCommitted - cPaid)) }} />
                      </div>
                    </div>
                    <span className="hidden text-right text-[14px] tabular-nums text-[var(--pl-ink-2)] md:block">{fmtMoney(cCommitted)} <span className="text-[13px]">{t("pl.of")}</span> {fmtMoney(c.budget)}</span>
                    <span className={`text-right text-[14px] tabular-nums ${over ? "text-no" : ""}`}>
                      {over ? t("bu.overBy", { amount: fmtMoney(cCommitted - c.budget) }) : t("bu.leftAmt", { amount: fmtMoney(c.budget - cCommitted) })}
                    </span>
                    <span className="flex justify-end gap-0.5 md:opacity-0 md:transition-opacity md:group-hover:opacity-100 md:focus-within:opacity-100">
                      <button onClick={() => setEditing({ ...c })} aria-label={t("bu.adjustX", { name: c.name })} className="flex h-11 w-11 items-center justify-center rounded-full text-[var(--pl-ink-2)] transition hover:bg-tint/6 hover:text-[var(--pl-ink)] md:h-9 md:w-9 cursor-pointer"><Pencil size={15} strokeWidth={1.6} /></button>
                      <button
                        onClick={() => removeCategory(c)}
                        aria-label={t("bu.removeX", { name: c.name })} className="hidden h-9 w-9 items-center justify-center rounded-full text-[var(--pl-ink-2)] transition hover:bg-no-dot/12 hover:text-no md:flex cursor-pointer"
                      >
                        <Trash2 size={15} strokeWidth={1.6} />
                      </button>
                    </span>
                  </div>
                  <p className="mt-1.5 pl-[22px] text-[13px] text-[var(--pl-ink-2)]">
                    <span className="md:hidden">{fmtMoney(cCommitted)} {t("pl.of")} {fmtMoney(c.budget)} · </span>
                    {from.length ? from.join(" · ") : t("bu.nothing")}
                  </p>
                </li>
              );
            })}
          </ul>
        )}
      </section>

      <p className="text-[13px] leading-relaxed text-[var(--pl-ink-2)]">
        {t("bu.help")}
      </p>

      {/* edit modal — manual amounts only; vendor money is edited in Vendors */}
      <Modal guard open={!!editing} onClose={() => setEditing(null)} onEnter={saveEditing} label={t("bu.adjust")}>
        {editing && (() => {
          const fromVendorsC = vendorCommittedFor(editing, db.vendors);
          const fromVendorsP = vendorPaidFor(editing, db.vendors);
          return (
            <div className="p-7 sm:p-8">
              <h2 className="font-display text-2xl text-ink">{t("bu.adjustX", { name: editing.name })}</h2>
              <div className="mt-6 grid gap-4 sm:grid-cols-3">
                <Field label={t("bu.budget")}><input type="number" min={0} className={inputCls} inputMode="decimal" placeholder="0" value={editing.budget || ""} onChange={(e) => setEditing({ ...editing, budget: Math.max(0, Number(e.target.value) || 0) })} /></Field>
                <Field label={t("bu.manualCommitted")}><input type="number" min={0} className={inputCls} inputMode="decimal" placeholder="0" value={editing.manualCommitted || ""} onChange={(e) => setEditing({ ...editing, manualCommitted: Math.max(0, Number(e.target.value) || 0) })} /></Field>
                <Field label={t("bu.manualPaid")}><input type="number" min={0} className={inputCls} inputMode="decimal" placeholder="0" value={editing.manualPaid || ""} onChange={(e) => setEditing({ ...editing, manualPaid: Math.max(0, Number(e.target.value) || 0) })} /></Field>
              </div>
              <p className="mt-4 rounded-[3px] border border-ink/10 px-4 py-3 text-[0.82rem] leading-relaxed text-ink-2">
                {t("bu.fromVendors", { committed: fmtMoney(fromVendorsC), paid: fmtMoney(fromVendorsP) })}
              </p>
              <div className="mt-7 flex flex-wrap items-center justify-end gap-3">
                <button onClick={() => { removeCategory(editing); setEditing(null); }} className="mr-auto inline-flex min-h-11 items-center gap-1.5 text-[14px] text-no underline underline-offset-4 cursor-pointer"><Trash2 size={15} strokeWidth={1.6} /> {t("bu.remove")}</button>
                <button onClick={() => setEditing(null)} className={btn.ghost}>{t("pl.cancel")}</button>
                <button onClick={saveEditing} className={btn.ink}>{t("bu.save")}</button>
              </div>
            </div>
          );
        })()}
      </Modal>

      {/* add modal */}
      <Modal guard open={adding} onClose={() => setAdding(false)} onEnter={addCategory} label={t("bu.addCat")}>
        <div className="p-7 sm:p-8">
          <h2 className="font-display text-2xl text-ink">{t("bu.new")}</h2>
          <div className="mt-6 grid gap-4 sm:grid-cols-2">
            <Field label={t("bu.name")}><input className={inputCls} value={newCat.name} onChange={(e) => setNewCat({ ...newCat, name: e.target.value })} placeholder={t("bu.name.ph")} autoFocus /></Field>
            <Field label={t("bu.budget")}><input type="number" min={0} className={inputCls} value={newCat.budget} onChange={(e) => setNewCat({ ...newCat, budget: e.target.value })} placeholder="600" /></Field>
          </div>
          <div className="mt-7 flex justify-end gap-3">
            <button onClick={() => setAdding(false)} className={btn.ghost}>{t("pl.cancel")}</button>
            <button onClick={addCategory} className={btn.ink}><Plus size={14} /> {t("bu.addCat")}</button>
          </div>
        </div>
      </Modal>

    </div>
  );
}

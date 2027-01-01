import { useEffect, useMemo, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { Check, ChevronDown, FileText, Mail, Phone, Plus, X } from "lucide-react";
import { Vendor, VendorStatus, VENDOR_CATEGORIES, fmtDate, fmtMoney, toDayKey, vendorKinds } from "../../lib/data";
import { useApp } from "../../lib/store";
import { Field, Modal, btn, inputCls, selectCls } from "../ui";
import { useT } from "../../lib/i18n";
import { putBack } from "../../lib/storeData";

const STATUSES: VendorStatus[] = ["Inquiry", "Proposal", "Booked", "Declined"];

/** the choice that opens a line to type a kind in */
const OWN = "\u0000own";

const blank = (): Vendor => ({
  id: "", category: VENDOR_CATEGORIES[0], company: "", contact: "", email: "", phone: "",
  price: 0, status: "Inquiry", contract: false, notes: "", budgetId: null, payments: [],
});

export default function Vendors() {
  const { db, setDb, toast } = useApp();
  const { t } = useT();
  /** a status, a kind of vendor: shown in the couple's language, stored in English */
  const statusName = (st: VendorStatus) => t(`vn.st.${st}`);
  const catName = (c: string) => (VENDOR_CATEGORIES.includes(c) ? t(`vc.${VENDOR_CATEGORIES.indexOf(c)}`) : c);
  const [statusFilter, setStatusFilter] = useState<"all" | VendorStatus>("all");
  const [catFilter, setCatFilter] = useState("all");
  const [editing, setEditing] = useState<Vendor | null>(null);
  const [isNew, setIsNew] = useState(false);
  /** the couple is typing a kind of their own */
  const [ownKind, setOwnKind] = useState(false);
  const kinds = vendorKinds(db.vendors);
  const edit = (v: Vendor, fresh: boolean) => { setIsNew(fresh); setOwnKind(false); setEditing(v); };
  const [menuFor, setMenuFor] = useState<string | null>(null);
  const [flash, setFlash] = useState<string | null>(null);

  // ⌘K palette / quick actions: flash & scroll to a vendor card
  useEffect(() => {
    const on = (e: Event) => {
      const company = (e as CustomEvent).detail as string;
      const v = db.vendors.find((x: Vendor) => x.company === company);
      if (!v) return;
      setFlash(v.id);
      requestAnimationFrame(() =>
        document.getElementById(`vendor-${v.id}`)?.scrollIntoView({ behavior: "smooth", block: "center" }),
      );
      window.setTimeout(() => setFlash(null), 1800);
    };
    window.addEventListener("luma:vendor-focus", on);
    return () => window.removeEventListener("luma:vendor-focus", on);
  }, [db.vendors]);

  const rows = useMemo(
    () => db.vendors.filter((v) => (statusFilter === "all" || v.status === statusFilter) && (catFilter === "all" || v.category === catFilter)),
    [db.vendors, statusFilter, catFilter],
  );

  const bookedSpend = db.vendors.filter((v) => v.status === "Booked").reduce((s, v) => s + v.price, 0);
  const proposals = db.vendors.filter((v) => v.status === "Proposal").length;

  const update = (v: Vendor) => setDb((d) => ({ ...d, vendors: d.vendors.map((x) => (x.id === v.id ? v : x)) }));

  const save = () => {
    if (!editing) return;
    if (!editing.company.trim()) { toast(t("vn.needCompany"), t("vn.needCompany.body"), "warn"); return; }
    const typed = editing.category.trim();
    if (!typed) { toast(t("vn.needKind"), undefined, "warn"); return; }
    // typed by hand, but one we know: keep ours, so it reads in any language
    const next = { ...editing, category: kinds.find((c) => [c, catName(c)].some((x) => x.toLowerCase() === typed.toLowerCase())) ?? typed };
    if (isNew) {
      setDb((d) => ({ ...d, vendors: [{ ...next, id: `v-${Date.now()}` }, ...d.vendors] }));
      toast(t("vn.added", { name: editing.company }), t("vn.added.body"));
    } else {
      update(next);
      toast(t("vn.updated"));
    }
    setEditing(null);
  };

  // what needs a decision comes first, then what's settled, then the rest
  const ORDER: Record<VendorStatus, number> = { Proposal: 0, Booked: 1, Inquiry: 2, Declined: 3 };
  const sorted = [...rows].sort((a, b) => ORDER[a.status] - ORDER[b.status]);
  const STATUS_DOT: Record<VendorStatus, string> = {
    Proposal: "bg-[var(--pl-gold)]", Booked: "bg-yes-dot", Inquiry: "bg-tint/30", Declined: "bg-no-dot",
  };
  const fmtDue = (d: string) => fmtDate(d, { day: "numeric", month: "short", year: "numeric" });

  return (
    <div className="space-y-6">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="font-display text-[40px] leading-none sm:text-[46px]">{t("vn.title")}</h1>
          <p className="mt-2 text-[15px] text-[var(--pl-ink-2)]">
            {t("vn.sub", { amount: fmtMoney(bookedSpend) })}{proposals > 0 && <> · {proposals === 1 ? t("vn.waitOne") : t("vn.wait", { n: proposals })}</>}
          </p>
        </div>
        <button onClick={() => edit(blank(), true)} className="inline-flex h-10 items-center gap-2 rounded-[2px] bg-act px-4 text-[12px] font-medium uppercase tracking-[0.14em] text-on-act transition hover:bg-act-2 cursor-pointer">
          <Plus size={15} strokeWidth={1.8} /> {t("vn.add")}
        </button>
      </header>

      <div className="flex flex-wrap items-center gap-3">
        <div className="no-scrollbar -mx-4 flex gap-1.5 overflow-x-auto px-4 sm:mx-0 sm:px-0" role="tablist" aria-label={t("vn.filter")}>
          {(["all", ...STATUSES] as const).map((st) => (
            <button key={st} role="tab" aria-selected={statusFilter === st} onClick={() => setStatusFilter(st)}
              className={`h-10 shrink-0 rounded-full px-4 text-[13.5px] transition cursor-pointer ${statusFilter === st ? "bg-act text-on-act" : "border border-[var(--pl-line)] bg-[var(--pl-card)] hover:border-tint/30"}`}>
              {st === "all" ? t("vn.everyone") : st === "Proposal" ? t("vn.st.Proposals") : statusName(st)}
            </button>
          ))}
        </div>
        <select value={catFilter} onChange={(e) => setCatFilter(e.target.value)} className="h-10 rounded-[2px] border border-[var(--pl-line)] bg-[var(--pl-card)] px-3 text-[13.5px] sm:ml-auto cursor-pointer" aria-label={t("vn.cat.filter")}>
          <option value="all">{t("vn.cat.all")}</option>
          {kinds.map((c) => <option key={c} value={c}>{catName(c)}</option>)}
        </select>
      </div>

      {sorted.length === 0 ? (
        <div className="rounded-[3px] border border-dashed border-tint/20 px-8 py-14 text-center">
          <p className="font-display text-[24px]">{t("vn.none")}</p>
          <p className="mt-2 text-[15px] text-[var(--pl-ink-2)]">{t("vn.none.body")}</p>
        </div>
      ) : (
        <ul className="pl-card">
          {sorted.map((v) => {
            const paidSum = v.payments.filter((p) => p.paid).reduce((sum, p) => sum + p.amount, 0);
            const next = v.payments.find((p) => !p.paid);
            return (
              <li key={v.id} id={`vendor-${v.id}`} className={`pl-row px-5 py-4 transition-colors sm:px-6 ${flash === v.id ? "bg-[rgb(201_168_106/.18)]" : ""}`}>
                <div className="grid gap-x-6 gap-y-2 md:grid-cols-[minmax(0,1.5fr)_150px_minmax(0,1.4fr)_220px] md:items-center">
                  {/* who */}
                  <div className="min-w-0">
                    <button onClick={() => edit({ ...v }, false)} className="block max-w-full truncate text-left font-display text-[22px] leading-tight hover:underline hover:decoration-tint/30 hover:underline-offset-4 cursor-pointer" aria-label={t("vn.edit", { name: v.company })}>
                      {v.company}
                    </button>
                    <p className="mt-0.5 truncate text-[13px] text-[var(--pl-ink-2)]">{[catName(v.category), v.contact].filter(Boolean).join(" · ")}</p>
                  </div>

                  {/* where it stands */}
                  <div className="relative">
                    <button onClick={() => setMenuFor(menuFor === v.id ? null : v.id)} aria-label={t("vn.status", { name: v.company })} aria-expanded={menuFor === v.id}
                      className="inline-flex h-11 items-center gap-2 rounded-full border border-[var(--pl-line)] px-3.5 md:h-9 md:px-3 text-[13px] transition hover:border-tint/30 cursor-pointer">
                      <span className={`h-[7px] w-[7px] rounded-full ${STATUS_DOT[v.status]}`} aria-hidden="true" />
                      {statusName(v.status)}
                      <ChevronDown size={13} strokeWidth={1.6} className="text-[var(--pl-ink-2)]" />
                    </button>
                    <AnimatePresence>
                      {menuFor === v.id && (
                        <>
                          <motion.button className="fixed inset-0 z-20 cursor-default" exit={{ pointerEvents: "none" }} aria-label={t("pl.menu.close")} onClick={() => setMenuFor(null)} />
                          <motion.div initial={{ opacity: 0, y: -4 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -4 }}
                            className="absolute left-0 z-30 mt-1.5 w-40 overflow-hidden rounded-[3px] bg-[var(--pl-card)] shadow-[0_18px_40px_-16px_rgb(0_0_0/.45)] ring-1 ring-[var(--pl-line)]">
                            {STATUSES.map((st) => (
                              <button key={st} onClick={() => { update({ ...v, status: st }); setMenuFor(null); toast(t("vn.statusSet", { name: v.company, status: statusName(st) })); }}
                                className={`flex w-full items-center gap-2.5 px-4 py-2.5 text-left text-[14px] transition hover:bg-tint/5 cursor-pointer ${v.status === st ? "text-bronze" : ""}`}>
                                <span className={`h-[7px] w-[7px] rounded-full ${STATUS_DOT[st]}`} aria-hidden="true" />
                                {statusName(st)}
                              </button>
                            ))}
                          </motion.div>
                        </>
                      )}
                    </AnimatePresence>
                  </div>

                  {/* the money */}
                  <div className="min-w-0">
                    <p className="font-display text-[22px] leading-tight tabular-nums">{fmtMoney(v.price)}</p>
                    <p className="text-[13px] text-[var(--pl-ink-2)]">
                      {v.payments.length === 0
                        ? (v.status === "Booked" ? t("vn.noPayments") : v.notes ? v.notes : "—")
                        : next
                          ? t("vn.next", { paid: fmtMoney(paidSum), amount: fmtMoney(next.amount), date: fmtDue(next.due) })
                          : t("vn.paidFull")}
                    </p>
                    {v.payments.length > 0 && (
                      <div className="mt-2 flex h-[3px] max-w-[260px] overflow-hidden rounded-full bg-tint/10" aria-hidden="true">
                        <span className="bg-[var(--pl-ink)]" style={{ width: `${v.price ? Math.min(100, (paidSum / v.price) * 100) : 0}%` }} />
                      </div>
                    )}
                  </div>

                  {/* contract and contact */}
                  <div className="flex items-center gap-1 md:justify-end">
                    <button
                      onClick={() => { update({ ...v, contract: !v.contract }); toast(v.contract ? t("vn.unsigned") : t("vn.signed"), v.contract ? undefined : t("vn.signed.body")); }}
                      aria-pressed={v.contract}
                      className={`inline-flex h-11 items-center gap-1.5 rounded-full px-3 text-[13px] transition md:h-9 cursor-pointer ${v.contract ? "text-yes" : "border border-dashed border-tint/25 text-[var(--pl-ink-2)] hover:border-bronze"}`}
                    >
                      {v.contract ? <Check size={14} strokeWidth={2} /> : <FileText size={14} strokeWidth={1.6} />}
                      {v.contract ? t("vn.signedShort") : t("vn.noContract")}
                    </button>
                    {v.email && <a href={`mailto:${v.email}`} aria-label={t("vn.email", { name: v.company })} className="flex h-11 w-11 items-center justify-center rounded-full text-[var(--pl-ink-2)] transition hover:bg-tint/6 hover:text-[var(--pl-ink)]"><Mail size={15} strokeWidth={1.6} /></a>}
                    {v.phone && <a href={`tel:${v.phone}`} aria-label={t("vn.call", { name: v.company })} className="flex h-11 w-11 items-center justify-center rounded-full text-[var(--pl-ink-2)] transition hover:bg-tint/6 hover:text-[var(--pl-ink)]"><Phone size={15} strokeWidth={1.6} /></a>}
                  </div>
                </div>
              </li>
            );
          })}
        </ul>
      )}

      <Modal guard unsaved={!!editing && !isNew && JSON.stringify(editing) !== JSON.stringify(db.vendors.find((v) => v.id === editing.id))} open={!!editing} onClose={() => setEditing(null)} label={isNew ? t("vn.addModal") : t("vn.editModal")}>
        {editing && (
          <div className="p-7 sm:p-8">
            <h2 className="font-display text-2xl text-ink">{isNew ? t("vn.add") : t("vn.edit", { name: editing.company })}</h2>
            <div className="mt-6 grid gap-4 sm:grid-cols-2">
              <Field label={t("vn.category")}>
                <select className={`${selectCls} w-full`} value={ownKind ? OWN : editing.category} onChange={(e) => { const own = e.target.value === OWN; setOwnKind(own); setEditing({ ...editing, category: own ? "" : e.target.value }); }}>
                  {kinds.map((c) => <option key={c} value={c}>{catName(c)}</option>)}
                  <option value={OWN}>{t("vn.ownKind")}</option>
                </select>
              </Field>
              {ownKind && <Field label={t("vn.kind")}><input className={inputCls} maxLength={60} value={editing.category} onChange={(e) => setEditing({ ...editing, category: e.target.value })} placeholder={t("vn.kind.ph")} autoFocus /></Field>}
              <Field label={t("vn.company")}><input className={inputCls} value={editing.company} onChange={(e) => setEditing({ ...editing, company: e.target.value })} placeholder="Aria Studio" autoFocus /></Field>
              <Field label={t("vn.contact")}><input className={inputCls} value={editing.contact} onChange={(e) => setEditing({ ...editing, contact: e.target.value })} placeholder="June Park" /></Field>
              <Field label={t("vn.price")}><input type="number" min={0} className={inputCls} value={editing.price || ""} onChange={(e) => setEditing({ ...editing, price: Math.max(0, Number(e.target.value) || 0) })} placeholder="4800" /></Field>
              <Field label={t("vn.emailF")}><input className={inputCls} value={editing.email} onChange={(e) => setEditing({ ...editing, email: e.target.value })} placeholder="hello@…" /></Field>
              <Field label={t("vn.phone")}><input className={inputCls} value={editing.phone} onChange={(e) => setEditing({ ...editing, phone: e.target.value })} placeholder="+1 …" /></Field>
              <Field label={t("vn.statusF")}>
                <select className={`${selectCls} w-full`} value={editing.status} onChange={(e) => setEditing({ ...editing, status: e.target.value as VendorStatus })}>
                  {STATUSES.map((s) => <option key={s} value={s}>{statusName(s)}</option>)}
                </select>
              </Field>
              <div className="flex items-end pb-1">
                <button onClick={() => setEditing({ ...editing, contract: !editing.contract })}
                  className={`inline-flex items-center gap-2 rounded-full border px-4 py-2.5 text-[0.8rem] font-medium transition cursor-pointer ${editing.contract ? "border-sage/60 bg-sage-soft text-sage-deep" : "border-ink/15 text-ink-2"}`}>
                  <FileText size={13} /> {editing.contract ? t("vn.signed") : t("vn.markSigned")}
                </button>
              </div>
              <div className="sm:col-span-2">
                <Field label={t("vn.budgetCat")}>
                  <select className={`${selectCls} w-full`} value={editing.budgetId ?? ""} onChange={(e) => setEditing({ ...editing, budgetId: e.target.value || null })}>
                    <option value="">{t("vn.untracked")}</option>
                    {db.budget.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
                  </select>
                </Field>
                {editing.status === "Booked" && !editing.budgetId && (
                  <p className="mt-2 text-[0.72rem] font-medium text-gold-deep">{t("vn.noCat")}</p>
                )}
              </div>

              {/* payment schedule — drives the paid figure in Budget */}
              <div className="sm:col-span-2">
                <div className="flex items-center justify-between">
                  <span className="mb-1.5 block text-[0.85rem] font-medium text-ink-2">{t("vn.schedule")}</span>
                  <button
                    onClick={() => setEditing({ ...editing, payments: [...editing.payments, { label: editing.payments.length === 0 ? t("vn.deposit") : t("vn.paymentN", { n: editing.payments.length + 1 }), amount: 0, due: toDayKey(new Date().toISOString()), paid: false }] })}
                    className="mb-1.5 inline-flex items-center gap-1.5 rounded-full border border-ink/15 min-h-10 px-3.5 text-[13px] font-medium md:min-h-8 text-ink-2 transition hover:border-gold hover:text-gold-deep cursor-pointer"
                  >
                    <Plus size={11} /> {t("vn.addPayment")}
                  </button>
                </div>
                {editing.payments.length === 0 ? (
                  <p className="rounded-xl border border-dashed border-ink/15 px-4 py-4 text-center text-[0.78rem] font-medium text-ink-mute">
                    {t("vn.noSchedule")}
                  </p>
                ) : (
                  <div className="space-y-2">
                    {editing.payments.map((p, i) => {
                      const set = (patchP: Partial<typeof p>) =>
                        setEditing({ ...editing, payments: editing.payments.map((x, xi) => (xi === i ? { ...x, ...patchP } : x)) });
                      return (
                        <div key={i} className="flex flex-wrap items-center gap-2 rounded-xl border border-ink/10 bg-lit/70 p-2.5">
                          <button
                            onClick={() => set({ paid: !p.paid })}
                            aria-pressed={p.paid}
                            aria-label={t(p.paid ? "vn.markUnpaid" : "vn.markPaid", { name: p.label })}
                            title={p.paid ? t("vn.paidUndo") : t("vn.markPaidShort")}
                            className={`flex h-10 w-10 shrink-0 items-center md:h-7 md:w-7 justify-center rounded-full border-2 transition cursor-pointer ${p.paid ? "border-sage-deep bg-sage-deep text-cream" : "border-ink/25 bg-lit text-transparent hover:border-gold"}`}
                          >
                            <Check size={13} strokeWidth={3.5} />
                          </button>
                          <input className={`${inputCls} !w-32 !py-1.5 text-[0.8rem]`} value={p.label} onChange={(e) => set({ label: e.target.value })} aria-label={t("vn.payLabel")} placeholder={t("vn.deposit")} />
                          <input type="number" min={0} className={`${inputCls} !w-24 !py-1.5 text-[0.8rem]`} value={p.amount || ""} onChange={(e) => set({ amount: Math.max(0, Number(e.target.value) || 0) })} aria-label={t("vn.payAmount")} placeholder="0" />
                          <input type="date" className={`${inputCls} !w-36 !py-1.5 text-[0.8rem]`} value={p.due} onChange={(e) => set({ due: e.target.value })} aria-label={t("vn.payDue")} />
                          <button
                            onClick={() => setEditing({ ...editing, payments: editing.payments.filter((_, xi) => xi !== i) })}
                            aria-label={t("vn.payDelete", { name: p.label })}
                            className="ml-auto flex h-10 w-10 items-center justify-center rounded-full text-ink-mute md:h-7 md:w-7 transition hover:bg-blush-soft hover:text-blush-deep cursor-pointer"
                          >
                            <X size={13} />
                          </button>
                        </div>
                      );
                    })}
                    <p className="text-[0.7rem] font-medium text-ink-mute">
                      {t("vn.scheduled", { paid: fmtMoney(editing.payments.filter((p) => p.paid).reduce((s, p) => s + p.amount, 0)), total: fmtMoney(editing.payments.reduce((s, p) => s + p.amount, 0)) })}
                      {editing.payments.reduce((s, p) => s + p.amount, 0) !== editing.price && editing.payments.length > 0 && (
                        <span className="text-gold-deep"> · {t("vn.priceIs", { price: fmtMoney(editing.price) })}</span>
                      )}
                    </p>
                  </div>
                )}
              </div>

              <div className="sm:col-span-2">
                <Field label={t("vn.notes")}><textarea className={`${inputCls} min-h-[80px]`} value={editing.notes} onChange={(e) => setEditing({ ...editing, notes: e.target.value })} placeholder={t("vn.notes.ph")} /></Field>
              </div>
            </div>
            <div className="mt-7 flex justify-between">
              {!isNew ? (
                <button onClick={() => {
                  const before = db.vendors;
                  const id = editing.id;
                  setDb((d) => ({ ...d, vendors: d.vendors.filter((x) => x.id !== id) }));
                  toast(t("vn.removed", { name: editing.company }), undefined, "info", {
                    label: t("se.undo"), run: () => setDb((d) => ({ ...d, vendors: putBack(d.vendors, before, new Set([id])) })),
                  });
                  setEditing(null);
                }} className="inline-flex items-center gap-1.5 rounded-full px-3 py-2 text-[0.8rem] font-medium text-blush-deep transition hover:bg-blush-soft cursor-pointer">
                  <X size={13} /> {t("vn.remove")}
                </button>
              ) : <span />}
              <div className="flex gap-3">
                <button onClick={() => setEditing(null)} className={btn.ghost}>{t("pl.cancel")}</button>
                <button onClick={save} className={btn.ink}>{isNew ? t("vn.addBtn") : t("vn.save")}</button>
              </div>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
}

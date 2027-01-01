/** Every booked vendor's payments in one list, the next one due first. A tap marks one paid. */
import { useState } from "react";
import { allPayments, fmtDate, fmtMoney, toDayKey } from "../../lib/data";
import { useApp } from "../../lib/store";
import { useT } from "../../lib/i18n";

const FEW = 5;

export function Payments() {
  const { db, setDb, toast } = useApp();
  const { t } = useT();
  const [all, setAll] = useState(false);
  const [paidToo, setPaidToo] = useState(false);
  const list = allPayments(db.vendors);
  const due = list.filter((x) => !x.payment.paid);
  const paid = list.filter((x) => x.payment.paid);
  const today = toDayKey(new Date().toISOString());
  const shown = [...(all ? due : due.slice(0, FEW)), ...(paidToo ? paid : [])];

  const set = (vendorId: string, index: number, to: boolean) =>
    setDb((d) => ({ ...d, vendors: d.vendors.map((v) => (v.id === vendorId ? { ...v, payments: v.payments.map((p, i) => (i === index ? { ...p, paid: to } : p)) } : v)) }));
  const more = "min-h-11 text-[14px] text-bronze underline underline-offset-4 cursor-pointer";

  return (
    <section className="pl-card" aria-labelledby="pay-h">
      <div className="pl-card-h"><h2 id="pay-h">{t("py.title")}</h2><small>{due.length ? t("py.left", { amount: fmtMoney(due.reduce((s, x) => s + x.payment.amount, 0)) }) : null}</small></div>
      {list.length === 0 ? <p className="px-6 py-6 text-[15px] text-[var(--pl-ink-2)]">{t("py.empty")}</p> : (
        <>
          {due.length === 0 && <p className="px-6 pb-2 pt-5 text-[15px] text-[var(--pl-ink-2)]">{t("py.allPaid")}</p>}
          <ul>
            {shown.map(({ vendor, index, payment: p }) => {
              const late = !p.paid && !!p.due && p.due < today;
              const day = p.due ? fmtDate(p.due, { day: "numeric", month: "short", year: "numeric" }) : t("py.noDate");
              return (
                <li key={`${vendor.id}:${index}`} className="pl-row flex items-center gap-2 py-2 pl-3 pr-5 sm:gap-3 sm:pl-5 sm:pr-6">
                  <button
                    aria-pressed={p.paid} aria-label={t(p.paid ? "vn.markUnpaid" : "vn.markPaid", { name: `${vendor.company}, ${p.label}` })}
                    onClick={() => {
                      set(vendor.id, index, !p.paid);
                      if (!p.paid) toast(t("py.paid", { amount: fmtMoney(p.amount) }), `${vendor.company} · ${p.label}`, "success", { label: t("se.undo"), run: () => set(vendor.id, index, false) });
                    }}
                    className="flex h-11 w-11 shrink-0 items-center justify-center cursor-pointer"
                  ><span className={`pl-ring${p.paid ? " is-done" : ""}`} aria-hidden="true" /></button>
                  <span className={`min-w-0 flex-1 ${p.paid ? "text-[var(--pl-ink-2)]" : ""}`}>
                    <span className="block truncate text-[15.5px]">{vendor.company}</span>
                    <span className="block truncate text-[13px] text-[var(--pl-ink-2)]">{p.label}</span>
                  </span>
                  <span className="shrink-0 text-right">
                    <span className={`block text-[15.5px] tabular-nums ${p.paid ? "text-[var(--pl-ink-2)]" : ""}`}>{fmtMoney(p.amount)}</span>
                    <span className={`block text-[13px] ${late ? "text-no" : "text-[var(--pl-ink-2)]"}`}>{late ? t("py.late", { date: day }) : day}</span>
                  </span>
                </li>
              );
            })}
          </ul>
          {(due.length > FEW || paid.length > 0) && (
            <div className="flex flex-wrap gap-x-6 border-t border-[var(--pl-line)] px-6 py-1.5">
              {due.length > FEW && <button onClick={() => setAll(!all)} className={more}>{all ? t("py.fewer") : t("py.more", { n: due.length - FEW })}</button>}
              {paid.length > 0 && <button onClick={() => setPaidToo(!paidToo)} aria-expanded={paidToo} className={more}>{paidToo ? t("py.hidePaid") : t("py.showPaid", { n: paid.length })}</button>}
            </div>
          )}
        </>
      )}
    </section>
  );
}

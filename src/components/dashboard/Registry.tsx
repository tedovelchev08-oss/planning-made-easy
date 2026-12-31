import { useState } from "react";
import { Link } from "react-router-dom";
import { ExternalLink, Plus, X } from "lucide-react";
import { RegistryItem, fmtMoney } from "../../lib/data";
import { useApp } from "../../lib/store";
import { Field, Modal, inputCls } from "../ui";
import { Lining } from "./Panel";
import { useT } from "../../lib/i18n";
import { putBack } from "../../lib/storeData";

/** only real web links open; anything else is just a note on the gift */
const isWeb = (url: string) => /^https?:\/\//i.test(url);

export default function Registry() {
  const { db, setDb, toast } = useApp();
  const { t } = useT();
  const [formOpen, setOpen] = useState(false);
  /** the gift being changed; null while adding a new one */
  const [editing, setEditing] = useState<string | null>(null);
  const [form, setForm] = useState({ name: "", store: "", price: "", url: "" });
  const openForm = (r?: RegistryItem) => {
    setEditing(r?.id ?? null);
    setForm(r ? { name: r.name, store: r.store, price: r.price ? String(r.price) : "", url: r.url } : { name: "", store: "", price: "", url: "" });
    setOpen(true);
  };

  const given = db.registry.filter((r) => r.purchased).length;
  const open = db.invitation.live;

  const toggle = (id: string) => {
    const item = db.registry.find((r) => r.id === id);
    setDb((d) => ({ ...d, registry: d.registry.map((r) => (r.id === id ? { ...r, purchased: !r.purchased } : r)) }));
    if (item && !item.purchased) toast(t("rg.marked"), item.name);
  };

  const remove = (r: RegistryItem) => {
    const before = db.registry;
    setDb((d) => ({ ...d, registry: d.registry.filter((x) => x.id !== r.id) }));
    toast(t("rg.removed"), r.name, "info", { label: t("se.undo"), run: () => setDb((d) => ({ ...d, registry: putBack(d.registry, before, new Set([r.id])) })) });
  };

  const save = () => {
    if (!form.name.trim()) { toast(t("rg.need"), undefined, "warn"); return; }
    const url = form.url.trim();
    const gift = { name: form.name.trim(), store: form.store.trim(), price: Math.max(0, Number(form.price) || 0), url: url && !isWeb(url) ? `https://${url}` : url };
    setDb((d) => ({
      ...d,
      registry: editing
        ? d.registry.map((r) => (r.id === editing ? { ...r, ...gift } : r))
        : [...d.registry, { id: `r-${Date.now()}`, ...gift, purchased: false }],
    }));
    toast(t(editing ? "rg.updated" : "rg.added"), gift.name);
    setOpen(false);
  };

  return (
    <div className="space-y-6">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="font-display text-[40px] leading-none sm:text-[46px]">{t("rg.title")}</h1>
          <p className="mt-2 text-[15px] text-[var(--pl-ink-2)]">
            {db.registry.length === 0
              ? t("rg.empty.sub")
              : <>{t("rg.given.sub", { given, n: db.registry.length })} {open ? t("rg.seen") : t("rg.seenLater")}</>}
          </p>
        </div>
        <button onClick={() => openForm()} className="pl-act"><Plus size={15} strokeWidth={1.8} /> {t("rg.add")}</button>
      </header>

      {db.registry.length === 0 ? (
        <div className="rounded-[3px] border border-dashed border-[rgb(28_26_23/.2)] px-8 py-14 text-center">
          <p className="font-display text-[24px]">{t("rg.none")}</p>
          <p className="mx-auto mt-2 max-w-sm text-[15px] text-[var(--pl-ink-2)]">{t("rg.none.body")}</p>
          <button onClick={() => openForm()} className="pl-quiet mt-6"><Plus size={14} strokeWidth={1.8} /> {t("rg.addFirst")}</button>
        </div>
      ) : (
        <section className="pl-card" aria-label={t("rg.list")}>
          <ul>
            {db.registry.map((r) => (
              <li key={r.id} className="pl-row flex items-center gap-3 px-4 py-3.5 sm:gap-4 sm:px-6">
                <button
                  onClick={() => toggle(r.id)}
                  aria-pressed={r.purchased}
                  aria-label={r.purchased ? t("rg.unmark", { name: r.name }) : t("rg.markGiven", { name: r.name })}
                  className="-m-2 flex h-11 w-11 shrink-0 items-center justify-center rounded-full transition hover:bg-[rgb(28_26_23/.05)] cursor-pointer"
                >
                  <span className={`pl-ring${r.purchased ? " is-done" : ""}`} aria-hidden="true" />
                </button>
                <button onClick={() => openForm(r)} aria-label={t("rg.edit", { name: r.name })} className="min-w-0 flex-1 text-left cursor-pointer">
                  <span className={`line-clamp-2 font-display text-[21px] leading-tight sm:text-[22px] ${r.purchased ? "text-[var(--pl-ink-2)]" : ""}`}><Lining text={r.name} /></span>
                  <span className="mt-0.5 block truncate text-[13px] text-[var(--pl-ink-2)]">
                    <span className="tabular-nums">{[r.store, r.price > 0 ? fmtMoney(r.price) : ""].filter(Boolean).join(" · ")}</span>
                    {r.purchased && <span className="pl-who ml-2 !text-[15px]">{t("rg.given")}</span>}
                  </span>
                </button>
                {isWeb(r.url) && (
                  <a href={r.url} target="_blank" rel="noreferrer" aria-label={t("rg.open", { name: r.name, store: r.store })}
                    className="inline-flex h-10 shrink-0 items-center gap-1.5 rounded-full px-3 text-[13px] text-[var(--pl-bronze)] transition hover:bg-[rgb(28_26_23/.05)] hover:text-[var(--pl-ink)]">
                    <ExternalLink size={14} strokeWidth={1.6} /><span className="hidden sm:inline">{t("rg.shop")}</span>
                  </a>
                )}
                <button
                  onClick={() => remove(r)}
                  aria-label={t("rg.remove", { name: r.name })}
                  className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full text-[var(--pl-ink-2)] transition hover:bg-[rgb(28_26_23/.05)] hover:text-[#a53d28] cursor-pointer"
                >
                  <X size={15} strokeWidth={1.6} />
                </button>
              </li>
            ))}
          </ul>
          <p className="border-t border-[var(--pl-line)] px-4 py-3.5 text-[13px] text-[var(--pl-ink-2)] sm:px-6">
            {t("rg.foot")} <Link to="/planner/invitation" className="pl-link !text-[13px]">{t("rg.seeInvite")}</Link>
          </p>
        </section>
      )}

      <Modal open={formOpen} onClose={() => setOpen(false)} onEnter={save} label={editing ? t("rg.edit", { name: form.name }) : t("rg.add")}>
        <div className="p-7 sm:p-8">
          <h2 className="font-display text-[28px] leading-none">{t("rg.modal")}</h2>
          <div className="mt-6 grid gap-4 sm:grid-cols-2">
            <div className="sm:col-span-2"><Field label={t("rg.gift")}><input className={inputCls} value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder={t("rg.gift.ph")} autoFocus /></Field></div>
            <Field label={t("rg.store")}><input className={inputCls} value={form.store} onChange={(e) => setForm({ ...form, store: e.target.value })} placeholder="Etsy" /></Field>
            <Field label={t("rg.price")}><input type="number" min={0} inputMode="decimal" className={inputCls} value={form.price} onChange={(e) => setForm({ ...form, price: e.target.value })} placeholder="120" /></Field>
            <div className="sm:col-span-2"><Field label={t("rg.link")}><input type="url" inputMode="url" className={inputCls} value={form.url} onChange={(e) => setForm({ ...form, url: e.target.value })} placeholder="https://…" /></Field></div>
          </div>
          <div className="mt-7 flex items-center justify-end gap-5">
            <button onClick={() => setOpen(false)} className="pl-link">{t("pl.cancel")}</button>
            <button onClick={save} className="pl-act">{editing ? t("gu.save") : <><Plus size={14} strokeWidth={1.8} /> {t("rg.addGift")}</>}</button>
          </div>
        </div>
      </Modal>
    </div>
  );
}
